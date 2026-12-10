"""One trace per request: every agent step, tool call and model call is a span."""
from __future__ import annotations

import json
import threading
import time
import uuid
from contextlib import contextmanager
from typing import Any


def _safe(x: Any, limit: int = 4000) -> Any:
    try:
        s = json.dumps(x, default=str)
    except Exception:
        return str(x)[:limit]
    if len(s) > limit:
        return s[:limit] + f"... [{len(s) - limit} more chars]"
    return json.loads(s)


class Trace:
    def __init__(self) -> None:
        self.id = uuid.uuid4().hex[:12]
        self.spans: list[dict] = []
        self._local = threading.local()
        self._t0 = time.perf_counter()

    @property
    def _stack(self) -> list[str]:
        # one stack per thread, so spans opened in a worker nest under the span that started it
        if not hasattr(self._local, "stack"):
            self._local.stack = []
        return self._local.stack

    def current(self) -> str | None:
        return self._stack[-1] if self._stack else None

    @contextmanager
    def adopt(self, parent: str | None):
        """Run a worker thread's spans under `parent` (a span opened on another thread)."""
        saved = getattr(self._local, "stack", None)  # restore it after: this may run on the caller's thread
        self._local.stack = [parent] if parent else []
        try:
            yield
        finally:
            self._local.stack = saved if saved is not None else []

    @contextmanager
    def span(self, name: str, kind: str, input: Any = None, **attrs: Any):
        sid = uuid.uuid4().hex[:8]
        rec = {
            "id": sid,
            "parent": self._stack[-1] if self._stack else None,
            "name": name,
            "kind": kind,  # agent | tool | model | step
            "start_ms": round((time.perf_counter() - self._t0) * 1000, 1),
            "input": _safe(input),
            "status": "ok",
            **attrs,
        }
        self.spans.append(rec)
        self._stack.append(sid)
        t = time.perf_counter()
        try:
            yield rec
        except Exception as e:
            rec["status"] = "error"
            rec["error"] = f"{type(e).__name__}: {e}"
            raise
        finally:
            rec["latency_ms"] = round((time.perf_counter() - t) * 1000, 1)
            if "output" in rec:
                rec["output"] = _safe(rec["output"])
            self._stack.pop()

    def event(self, name: str, **attrs: Any) -> None:
        self.spans.append({"id": uuid.uuid4().hex[:8], "parent": self._stack[-1] if self._stack else None,
                           "name": name, "kind": "step", "status": "ok", "latency_ms": 0,
                           "start_ms": round((time.perf_counter() - self._t0) * 1000, 1), **attrs})
