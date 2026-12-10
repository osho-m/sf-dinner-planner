"""Model routing.

Each step names a route: an ordered list of models. The router tries them in order, with a
per-step timeout, a JSON-schema check on every answer, and a circuit breaker per model.
If every model fails (or no API key is set) the caller's deterministic fallback runs, so the
product always answers. The idea is lifted from my self-healing-llm-gateway repo, shrunk to
what this app needs.

"Wrong" answers are handled by validators: a model output that fails the schema or the
caller's check counts as a failure and the next model is tried.
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable

import httpx
import jsonschema

from app.trace import Trace

GEMINI = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")
ROUTES: dict[str, list[str]] = {
    # step: models in order. Deterministic code is always the last tier (in the caller).
    # A model whose provider has no API key is skipped, so the same routes work with Anthropic,
    # with only a free Gemini key, or with neither.
    "planner": ["claude-haiku-5-5", GEMINI],  # reads free-text notes into constraints: small, cheap, structured
    "extract": ["claude-haiku-5-5", "claude-sonnet-5-5", GEMINI],  # quotes evidence from fetched pages
    "write": ["claude-sonnet-5-5", "claude-haiku-5-5", GEMINI],  # the user-facing answer: voice matters most
    "judge": ["claude-opus-5-5", GEMINI],  # eval judge: a different model family from the writer where possible
}
TIMEOUT_S = {"planner": 8, "extract": 12, "write": 25, "judge": 60}
EFFORT = {"planner": "low", "extract": "low", "write": "low", "judge": "medium"}
PRICE_PER_MTOK = {  # input, output (USD), for the cost column in traces
    "claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.0, 10.0), "claude-opus-5-5": (4.0, 20.0),
}


class LLMUnavailable(Exception):
    pass


@dataclass
class Breaker:
    failures: int = 0
    opened_at: float = 0.0
    threshold: int = 3
    cooldown_s: float = 60.0

    def allow(self) -> bool:
        if self.failures < self.threshold:
            return True
        return time.time() - self.opened_at > self.cooldown_s  # half-open: let one through

    def ok(self) -> None:
        self.failures = 0

    def fail(self) -> None:
        self.failures += 1
        if self.failures >= self.threshold:
            self.opened_at = time.time()


# Breakers outlive a request: a provider that failed 3 times should be skipped by the next
# requests too, not only by the rest of the one that saw the failures.
SHARED_BREAKERS: dict[str, Breaker] = {}


@dataclass
class Router:
    faults: dict[str, str] = field(default_factory=dict)  # "write:claude-sonnet-5-5" -> "timeout|error|bad_json"
    breakers: dict[str, Breaker] = field(default_factory=lambda: SHARED_BREAKERS)
    max_calls: int = field(default_factory=lambda: int(os.environ.get("MAX_LLM_CALLS", "12")))
    calls: int = 0  # paid model calls made for this request
    _client: Any = None

    @property
    def enabled(self) -> bool:
        return any(self.has_key(m) for m in ("claude", "gemini")) and os.environ.get("PLANNER_LLM", "on") != "off"

    @staticmethod
    def has_key(model: str) -> bool:
        if model.startswith("gemini"):
            return bool(os.environ.get("GEMINI_API_KEY"))
        return bool(os.environ.get("ANTHROPIC_API_KEY"))

    def client(self):
        if self._client is None:
            import anthropic
            self._client = anthropic.Anthropic(max_retries=0)
        return self._client

    def call(self, step: str, system: str, user: str, schema: dict, trace: Trace,
             check: Callable[[dict], str | None] | None = None) -> tuple[dict, str]:
        """Return (parsed_json, model). Raises LLMUnavailable when every tier failed."""
        errors = []
        for tier, model in enumerate(ROUTES[step], start=1):
            key = f"{step}:{model}"
            br = self.breakers.setdefault(model, Breaker())
            with trace.span(f"llm.{step}", "model", input={"user": user[:1500]}, model=model, tier=tier) as sp:
                if not self.enabled:
                    sp["status"] = "skipped"
                    sp["output"] = "no model API key (or PLANNER_LLM=off): deterministic fallback"
                    errors.append(f"{model}: disabled")
                    break
                if not self.has_key(model):
                    sp["status"] = "skipped"
                    sp["output"] = "no API key for this provider"
                    errors.append(f"{model}: no key")
                    continue
                if self.calls >= self.max_calls:
                    sp["status"] = "skipped"
                    sp["output"] = f"request budget of {self.max_calls} model calls used up"
                    errors.append(f"{model}: budget")
                    break
                if not br.allow():
                    sp["status"] = "skipped"
                    sp["output"] = "circuit open"
                    errors.append(f"{model}: circuit open")
                    continue
                self.calls += 1
                try:
                    data, usage = self._invoke(step, model, system, user, schema, self.faults.get(key))
                    problem = check(data) if check else None
                    if problem:
                        raise ValueError(f"failed validation: {problem}")
                    br.ok()
                    sp["output"] = data
                    sp["tokens"] = usage
                    pin, pout = PRICE_PER_MTOK.get(model, (0, 0))
                    sp["cost_usd"] = round((usage["in"] * pin + usage["out"] * pout) / 1e6, 6)
                    return data, model
                except Exception as e:  # timeout, API error, refusal, bad JSON, failed check
                    br.fail()
                    sp["status"] = "error"
                    sp["error"] = f"{type(e).__name__}: {e}"[:500]
                    errors.append(f"{model}: {type(e).__name__}: {str(e)[:200]}")
        raise LLMUnavailable("; ".join(errors))

    def _invoke(self, step: str, model: str, system: str, user: str, schema: dict, fault: str | None):
        if fault == "timeout":
            raise TimeoutError(f"injected timeout after {TIMEOUT_S[step]}s")
        if fault == "error":
            raise ConnectionError("injected 529 overloaded")
        if fault == "bad_json":
            raise json.JSONDecodeError("injected malformed output", "{", 1)
        if model.startswith("gemini"):
            data, usage = self._gemini(step, model, system, user, schema)
            jsonschema.validate(data, schema)  # Gemini's schema support is a subset: check it ourselves
            return data, usage
        resp = self.client().with_options(timeout=TIMEOUT_S[step]).messages.create(
            model=model,
            max_tokens=4000,
            system=system,
            messages=[{"role": "user", "content": user}],
            output_config={"effort": EFFORT[step], "format": {"type": "json_schema", "schema": schema}},
        )
        if resp.stop_reason == "refusal":
            raise RuntimeError("model refused")
        if resp.stop_reason == "max_tokens":
            raise RuntimeError("hit max_tokens")
        text = next(b.text for b in resp.content if b.type == "text")
        return json.loads(text), {"in": resp.usage.input_tokens, "out": resp.usage.output_tokens}

    def _gemini(self, step: str, model: str, system: str, user: str, schema: dict):
        """Gemini REST generateContent in JSON mode. The schema also goes in the prompt and is
        validated locally, so a field-name change on Google's side degrades to a validation failure."""
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user + "\n\nReply with JSON only, matching this JSON Schema:\n"
                                                      + json.dumps(schema)}]}],
            "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 4000},
        }
        r = _gemini_post(model, body, TIMEOUT_S[step])
        j = r.json()
        cand = (j.get("candidates") or [{}])[0]
        if cand.get("finishReason") not in (None, "STOP"):
            raise RuntimeError(f"finishReason {cand.get('finishReason')}")
        text = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []))
        text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        u = j.get("usageMetadata", {})
        return json.loads(text), {"in": u.get("promptTokenCount", 0), "out": u.get("candidatesTokenCount", 0)}


# Gemini's free tier allows only a few requests a minute. A batch job (the eval) can space its calls
# out (GEMINI_MIN_INTERVAL_S) and wait out a 429 (GEMINI_RETRY_WAIT_S). The web app leaves both at 0:
# a person is waiting, so a 429 just falls to the next tier.
_pace_lock = threading.Lock()
_last_call = [0.0]


def _gemini_post(model: str, body: dict, timeout: float) -> httpx.Response:
    gap = float(os.environ.get("GEMINI_MIN_INTERVAL_S", "0"))
    max_wait = float(os.environ.get("GEMINI_RETRY_WAIT_S", "0"))
    for attempt in range(3):
        with _pace_lock:
            wait = _last_call[0] + gap - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            _last_call[0] = time.monotonic()
        r = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                       headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, json=body, timeout=timeout)
        if r.status_code == 429 and attempt < 2 and max_wait > 0:
            m = re.search(r'"retryDelay":\s*"(\d+(?:\.\d+)?)s"', r.text)
            delay = float(r.headers.get("retry-after") or (m.group(1) if m else 20))
            if delay <= max_wait:
                time.sleep(delay)
                continue
        if r.status_code >= 400:
            # keep the status and Google's reason in the trace (a bare HTTPStatusError hid a 429 once)
            raise RuntimeError(f"Gemini HTTP {r.status_code}: {r.text[:300]}")
        return r
    raise RuntimeError("Gemini HTTP 429 after retries")
