"""Unit tests for the deterministic parts and for the guardrails around model output.

The guardrail tests use a fake model so they run without an API key: they check that a model
answer which invents a restaurant, or quotes text that is not on the page, is rejected and the
next tier runs.
"""
from __future__ import annotations

import sys
from datetime import date, datetime
from pathlib import Path

import pytest
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import hours  # noqa: E402
from app.agents.planner import holiday_name, keyword_notes  # noqa: E402
from app.contracts import PlanRequest  # noqa: E402
from app.llm import Router  # noqa: E402
from app.pipeline import run  # noqa: E402
from app.tools.web import Web  # noqa: E402


# ---------- hours -----------------------------------------------------------------------------
@pytest.mark.parametrize("raw,when,want", [
    ("Mo-Sa 12:00-21:00; Su off", datetime(2026, 12, 13, 13), False),          # Sunday off
    ("Mo-Sa 12:00-21:00; Su off", datetime(2026, 12, 12, 13), True),
    ("Su-Th 06:30-00:00; Fr-Sa 06:30-03:00", datetime(2026, 12, 12, 2, 30), True),  # Fri night spill
    ("Mo-Su,PH 00:00+", datetime(2026, 12, 25, 4), True),
    ("Mo, Th-Su 14:00-20:00", datetime(2026, 12, 14, 15), True),               # "Mo, Th-Su" list
    ("Mo, Th-Su 14:00-20:00", datetime(2026, 12, 15, 15), False),              # OSM: uncovered day = closed
    ("Mo,Su off", datetime(2026, 12, 15, 19), None),                           # only "off" rules: unknown
    ("Su-We 11:00-24:00, Th-Sa 11:00-02:00", datetime(2026, 12, 12, 1, 30), True),
    ("Mo-Su 09:00-19:00; Th Off", datetime(2026, 12, 10, 12), False),          # later rule wins
    ("by appointment", datetime(2026, 12, 10, 12), None),                      # unknown, not closed
])
def test_is_open(raw, when, want):
    assert hours.is_open(raw, when) is want


def test_holidays():
    assert holiday_name(date(2026, 12, 25)) == "Christmas Day"
    assert holiday_name(date(2026, 11, 26)) == "Thanksgiving Day" or "Thanksgiving" in holiday_name(date(2026, 11, 26))
    assert holiday_name(date(2026, 12, 15)) is None


def test_notes_keywords():
    d, a = keyword_notes("my sister is celiac and dad has a shellfish allergy")
    assert d == ["gluten_free"] and a == ["shellfish"]
    assert keyword_notes("no allergies, just hungry") == ([], [])


def test_unknown_neighborhood_rejected():
    with pytest.raises(ValidationError):
        PlanRequest(neighborhood="Atlantis", party_size=2, date="2026-12-12", time="19:00")


# ---------- guardrails on model output ----------------------------------------------------------
class FakeRouter(Router):
    """Pretends a key is set and returns scripted answers per step."""

    def __init__(self, script):
        super().__init__(breakers={})
        self.script = script
        self.seen = []

    @property
    def enabled(self):
        return True

    @staticmethod
    def has_key(model):
        return True

    def _invoke(self, step, model, system, user, schema, fault):
        self.seen.append((step, model))
        out = self.script.get((step, model)) or self.script.get(step)
        if out is None:
            raise ConnectionError("not scripted")
        return out, {"in": 100, "out": 50}


REQ = dict(neighborhood="Haight-Ashbury", party_size=4, dietary=["halal"], date="2026-12-12", time="19:00")


def test_writer_hallucinated_name_falls_back():
    fake = FakeRouter({
        ("write", "claude-sonnet-5-5"): {"message": "Go to Zuni Cafe, it is amazing!"},  # invented + hype
        ("write", "claude-haiku-5-5"): {"message": "Not a real answer"},                  # misses picks
    })
    res = run(PlanRequest(**REQ), web=Web(mode="replay"), router=fake, today="2026-12-09")
    assert res.message_source == "template"
    errs = [s.get("error", "") for s in res.trace if s["name"] == "llm.write"]
    assert any("failed validation" in e for e in errs)


def test_writer_good_answer_accepted():
    res0 = run(PlanRequest(**REQ), web=Web(mode="replay"), today="2026-12-09")
    names = [p.candidate for p in res0.picks]
    msg = (f"{names[0].name} is the pick: halal is listed and it is open then. "
           + " ".join(f"For {c.name} I couldn't confirm halal, call {c.phone}." for c in names[1:]))
    fake = FakeRouter({("write", "claude-sonnet-5-5"): {"message": msg}})
    res = run(PlanRequest(**REQ), web=Web(mode="replay"), router=fake, today="2026-12-09")
    assert res.message_source == "claude-sonnet-5-5", [s.get("error") for s in res.trace if s["name"] == "llm.write"]


def test_extractor_invented_quote_rejected():
    fake = FakeRouter({"extract": {"findings": [{"field": "diet:halal", "verdict": "supports",
                                                 "quote": "Certified halal by the SF Halal Board"}]}})
    req = PlanRequest(neighborhood="Union Square", party_size=5, dietary=["halal"], date="2026-12-11", time="19:00")
    res = run(req, web=Web(mode="replay"), router=fake, today="2026-12-09")
    ex = [s for s in res.trace if s["name"] == "extract_evidence"]
    assert ex and all(s["extractor"] == "regex" for s in ex)  # both LLM tiers rejected, regex took over
    pak = [p for p in res.picks if p.candidate.id == "n818060761"]
    assert pak and pak[0].candidate.ev("diet:halal").quote.startswith("All the meat we serve is halal")


def test_planner_model_cannot_drop_keyword_constraint():
    fake = FakeRouter({"planner": {"extra_diets": [], "extra_allergies": [], "reading": "nothing"}})
    req = PlanRequest(neighborhood="SoMa", party_size=3, date="2026-12-11", time="19:00", notes="my sister is celiac")
    res = run(req, web=Web(mode="replay"), router=fake, today="2026-12-09")
    assert "gluten_free" in res.constraints.hard_diets


def test_circuit_breaker_opens():
    fake = FakeRouter({})
    for _ in range(3):
        run(PlanRequest(**REQ), web=Web(mode="off"), router=fake, today="2026-12-09")
    res = run(PlanRequest(**REQ), web=Web(mode="off"), router=fake, today="2026-12-09")
    w = [s for s in res.trace if s["name"] == "llm.write"]
    assert any(s.get("output") == "circuit open" for s in w)


def test_api_roundtrip(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import app
    monkeypatch.setenv("ALLOW_FAULTS", "1")  # "web down" keeps the test off the network
    c = TestClient(app)
    r = c.post("/api/plan", json={**REQ, "faults": {"web": "down"}})
    assert r.status_code == 200
    j = r.json()
    assert j["picks"] and j["trace"] and j["meta"]["trace_id"]
    assert c.post("/api/plan", json={**REQ, "neighborhood": "Atlantis"}).status_code == 422


def test_gemini_tier_used_when_only_gemini_key(monkeypatch):
    """With only GEMINI_API_KEY set, Claude tiers are skipped and the Gemini call is parsed and validated."""
    import httpx
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    calls = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append(url)
        if "generateContent" not in url:
            raise AssertionError(url)
        if "free-text note" in json["systemInstruction"]["parts"][0]["text"]:
            payload = {"extra_diets": [], "extra_allergies": [], "reading": "none"}
        else:
            payload = {"message": "not valid for the writer check"}
        return httpx.Response(200, request=httpx.Request("POST", url), json={
            "candidates": [{"content": {"parts": [{"text": __import__("json").dumps(payload)}]}, "finishReason": "STOP"}],
            "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 5}})

    monkeypatch.setattr("app.llm.httpx.post", fake_post)
    res = run(PlanRequest(**REQ), web=Web(mode="off"), router=Router(breakers={}), today="2026-12-09")
    w = [s for s in res.trace if s["name"] == "llm.write"]
    assert [s["status"] for s in w] == ["skipped", "skipped", "error"]  # claude x2 no key, gemini fails writer check
    assert res.message_source == "template" and calls


def test_search_breaker_fails_fast_after_first_error(monkeypatch):
    from app.tools.web import Web
    w = Web(mode="live")
    n = {"calls": 0}

    def boom(q, k):
        n["calls"] += 1
        raise TimeoutError("ddg timed out")
    monkeypatch.setattr(w, "_ddg", boom)
    monkeypatch.delenv("BRAVE_API_KEY", raising=False)
    for _ in range(3):
        with pytest.raises((TimeoutError, RuntimeError)):
            w.search("halal bayview")
    assert n["calls"] == 1  # later searches skip the engine instead of waiting out the timeout


def test_rate_limit_and_metrics(monkeypatch):
    from fastapi.testclient import TestClient
    import app.main as m
    monkeypatch.setenv("ALLOW_FAULTS", "1")
    monkeypatch.setattr(m, "RATE_PER_MIN", 2)
    m._hits.clear()
    c = TestClient(m.app)
    body = {**REQ, "faults": {"web": "down"}}
    codes = [c.post("/api/plan", json=body).status_code for _ in range(3)]
    assert codes == [200, 200, 429]
    j = c.get("/api/metrics").json()
    assert j["requests"] >= 2 and j["rate_limited"] >= 1 and j["latency_ms"]["p50"] is not None
    m._hits.clear()


def test_faults_ignored_unless_allowed(monkeypatch):
    from fastapi.testclient import TestClient
    import app.main as m
    monkeypatch.delenv("ALLOW_FAULTS", raising=False)
    monkeypatch.setenv("WEB_MODE", "off")
    m._hits.clear()
    r = TestClient(m.app).post("/api/plan", json={**REQ, "faults": {"write:claude-sonnet-5-5": "timeout"}})
    assert r.status_code == 200
    assert not any(s.get("error", "").startswith("TimeoutError: injected") for s in r.json()["trace"])


def test_private_urls_never_fetched():
    from app.tools.web import public_url
    for u in ["http://127.0.0.1/admin", "http://169.254.169.254/latest/meta-data", "http://10.0.0.5/", "file:///etc/passwd", "ftp://x.com/"]:
        assert not public_url(u), u


def test_parallel_research_spans_nest_under_pipeline():
    res = run(PlanRequest(**{**REQ, "neighborhood": "Bayview", "party_size": 8, "dietary": ["halal", "gluten_free"],
                             "date": "2026-12-25"}), web=Web(mode="replay"), router=Router(breakers={}), today="2026-12-09")
    ids = {s["id"]: s for s in res.trace}
    researchers = [s for s in res.trace if s["name"] == "web_researcher"]
    assert len(researchers) >= 2
    for s in researchers:
        assert ids[s["parent"]]["name"] == "pipeline"
    for s in res.trace:
        if s["name"] in ("web.fetch", "extract_evidence") and s.get("parent") in ids:
            assert ids[s["parent"]]["name"] in ("web_researcher", "web_discovery"), s["name"]


def test_llm_call_budget(monkeypatch):
    fake = FakeRouter({})
    fake.max_calls = 0
    res = run(PlanRequest(**REQ), web=Web(mode="off"), router=fake, today="2026-12-09")
    assert res.message_source == "template"
    assert any("budget" in str(s.get("output", "")) for s in res.trace if s["kind"] == "model")


def test_adopt_on_the_callers_thread_keeps_its_stack():
    # found by the 700-row KB refresh: one candidate to research ran adopt() on the main
    # thread, wiped its span stack, and the pipeline span crashed on exit
    from app.trace import Trace
    t = Trace()
    with t.span("outer", "agent") as outer:
        with t.adopt(outer["id"]):
            with t.span("inner", "tool"):
                pass
        assert t.current() == outer["id"]
    assert t.current() is None


def test_voice_check_ignores_restaurant_names():
    from app.voice import voice_problems
    text = "Try Chapeau! for French. Book ahead!"
    assert voice_problems(text) == ["more than one exclamation mark"]
    assert voice_problems(text, names=("Chapeau!",)) == []


def test_missing_cuisine_widens_and_says_why():
    from app.agents.retriever import cuisine_match
    res = run(PlanRequest(**{**REQ, "neighborhood": "Excelsior", "dietary": [], "cuisines": ["french"]}),
              web=Web(mode="replay"), router=Router(breakers={}), today="2026-12-09")
    assert res.widened_area and "French" in res.widen_reason
    assert cuisine_match(["french"], res.picks[0].candidate.cuisines)
    assert "nothing there serves French" in res.message


def test_gemini_429_waits_and_retries_only_when_allowed(monkeypatch):
    import httpx

    from app import llm
    calls = []

    def fake_post(url, **kw):
        calls.append(url)
        if len(calls) == 1:
            return httpx.Response(429, json={"error": {"details": [{"retryDelay": "0s"}]}}, request=httpx.Request("POST", url))
        return httpx.Response(200, json={"candidates": []}, request=httpx.Request("POST", url))
    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setattr(httpx, "post", fake_post)
    monkeypatch.setenv("GEMINI_RETRY_WAIT_S", "5")
    assert llm._gemini_post("m", {}, 1).status_code == 200 and len(calls) == 2
    calls.clear()
    monkeypatch.setenv("GEMINI_RETRY_WAIT_S", "0")  # the web app: no waiting, fail with the status in the message
    with pytest.raises(RuntimeError, match="HTTP 429"):
        llm._gemini_post("m", {}, 1)


# ---------- weekly refresh ----------------------------------------------------------------------
def _overpass(monkeypatch, answers):
    """Serve `answers` in order to every httpx.post call and record the waits between rounds."""
    import httpx

    from kb import ingest_overpass
    waits, queue = [], iter(answers)

    def fake_post(url, **kw):
        status, body = next(queue)
        extra = {"json": body} if isinstance(body, dict) else {"html": body}
        return httpx.Response(status, request=httpx.Request("POST", url), **extra)
    monkeypatch.setattr(httpx, "post", fake_post)
    monkeypatch.setattr(ingest_overpass.time, "sleep", waits.append)
    return ingest_overpass, waits


def test_overpass_refresh_waits_longer_and_tries_again(monkeypatch):
    full, broken = (502, "at capacity"), (200, "<p>Error: runtime error: open64</p>")
    timed_out = (200, {"elements": [{"id": 1}], "remark": "runtime error: Query timed out"})
    good = (200, {"elements": [{"id": 1}], "osm3s": {"timestamp_osm_base": "2099-01-01T00:00:00Z"}})
    mod, waits = _overpass(monkeypatch, [full, broken, broken, full, timed_out, good])
    assert mod.fetch() == good[1]
    assert waits == [30]


def test_overpass_refresh_skips_a_mirror_with_older_data_than_the_kb(monkeypatch):
    """On 2026-12-22 a mirror answered with July data, and the "refresh" dropped 29 restaurants."""
    stale = (200, {"elements": [{"id": 1}], "osm3s": {"timestamp_osm_base": "2026-07-24T11:04:51Z"}})
    undated = (200, {"elements": [{"id": 2}]})
    good = (200, {"elements": [{"id": 3}], "osm3s": {"timestamp_osm_base": "2099-01-01T00:00:00Z"}})
    mod, waits = _overpass(monkeypatch, [stale, undated, good])
    assert mod.fetch() == good[1]
    assert waits == []


def test_overpass_refresh_gives_up_with_the_last_errors(monkeypatch):
    mod, waits = _overpass(monkeypatch, [(200, "<p>Error: runtime error: open64</p>")] * 15)
    with pytest.raises(SystemExit, match="runtime error: open64"):
        mod.fetch()
    assert waits == [30, 60, 120, 240]
