"""HTTP backend: the screen posts the form, gets picks + message + trace back."""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from collections import Counter, deque
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import ValidationError

from app import kb
from app.contracts import ALLERGIES, DIETS, STYLES, PlanRequest
from app.geo import NEIGHBORHOODS
from app.llm import ROUTES
from app.pipeline import run
from app.tools.web import CACHE

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="SF dinner planner")
RUNS = ROOT / "runs"  # every live request's trace, for error analysis and mining new eval cases
log = logging.getLogger("planner")
logging.basicConfig(level=logging.INFO, format="%(message)s")

# --- rate limit: each plan can cost several model and web calls, so cap requests per client
RATE_PER_MIN = int(os.environ.get("RATE_LIMIT_PER_MIN", "6"))
_hits: dict[str, deque] = {}
_lock = threading.Lock()


def allowed(client: str) -> bool:
    now = time.time()
    with _lock:
        q = _hits.setdefault(client, deque())
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= RATE_PER_MIN:
            return False
        q.append(now)
        return True


# --- metrics since the process started (kept in memory; a real deploy would export these)
STATS = {"started": time.time(), "requests": 0, "errors": 0, "rate_limited": 0,
         "latency_ms": deque(maxlen=500), "sources": Counter(), "fallbacks": Counter(), "declined": 0}


def pct(xs, p):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(p / 100 * len(xs)))], 1) if xs else None


class PlanIn(PlanRequest):
    faults: dict[str, str] = {}  # demo/eval only: e.g. {"write:claude-sonnet-5-5": "timeout", "web": "down"}


@app.get("/")
def index():
    return FileResponse(ROOT / "web" / "index.html")


@app.get("/api/options")
def options():
    stats = json.loads((ROOT / "kb" / "stats.json").read_text())
    return {"neighborhoods": sorted(NEIGHBORHOODS), "diets": DIETS, "allergies": ALLERGIES, "styles": STYLES,
            "coverage": stats["by_neighborhood"], "kb_size": stats["restaurants"],
            "routes": {step: models for step, models in ROUTES.items()}}


@app.post("/api/plan")
def plan(body: dict, request: Request):
    client = request.headers.get("x-forwarded-for", request.client.host if request.client else "?").split(",")[0].strip()
    if not allowed(client):
        STATS["rate_limited"] += 1
        raise HTTPException(429, f"Too many plans from this address. The limit is {RATE_PER_MIN} a minute.")
    try:
        req = PlanIn(**body)
    except ValidationError as e:
        raise HTTPException(422, json.loads(e.json())) from None
    # failure-demo switches are for reviewers; off unless the deploy turns them on
    faults = req.faults if os.environ.get("ALLOW_FAULTS", "0") == "1" else {}
    res = run(PlanRequest(**req.model_dump(exclude={"faults"})), faults=faults)
    m = res.meta
    STATS["requests"] += 1
    STATS["errors"] += bool(m.get("error"))
    STATS["declined"] += not res.picks
    STATS["latency_ms"].append(m.get("latency_ms", 0))
    STATS["sources"][res.message_source] += 1
    STATS["fallbacks"].update(m.get("fallbacks", []))
    log.info(json.dumps({"event": "plan", "trace_id": m.get("trace_id"), "latency_ms": m.get("latency_ms"),
                         "hood": req.neighborhood, "party": req.party_size, "diets": req.dietary,
                         "picks": len(res.picks), "writer": res.message_source, "models": m.get("models_used"),
                         "fallbacks": m.get("fallbacks"), "web_calls": m.get("web_calls"), "error": m.get("error")}))
    out = res.model_dump(mode="json")
    try:
        RUNS.mkdir(exist_ok=True)
        (RUNS / f"{res.meta['trace_id']}.json").write_text(json.dumps(out))
    except OSError:
        pass
    return JSONResponse(out)


@app.get("/api/kb/sample")
def kb_sample():
    return json.loads((ROOT / "kb" / "sample.json").read_text())


@app.get("/api/metrics")
def metrics():
    lat = list(STATS["latency_ms"])
    return {"uptime_s": round(time.time() - STATS["started"]), "requests": STATS["requests"], "errors": STATS["errors"],
            "rate_limited": STATS["rate_limited"], "declined": STATS["declined"],
            "latency_ms": {"p50": pct(lat, 50), "p95": pct(lat, 95), "n": len(lat)},
            "writer_source": dict(STATS["sources"]), "fallbacks": dict(STATS["fallbacks"]),
            "web_cache": {"hits": CACHE.hits, "misses": CACHE.misses, "size": len(CACHE.data)}}


@app.get("/api/health")
def health():
    return {"ok": True, "kb": len(kb.load()), "llm": {"anthropic": bool(os.environ.get("ANTHROPIC_API_KEY")), "gemini": bool(os.environ.get("GEMINI_API_KEY"))},
            "web_mode": os.environ.get("WEB_MODE", "live"), "faults_allowed": os.environ.get("ALLOW_FAULTS", "0") == "1"}
