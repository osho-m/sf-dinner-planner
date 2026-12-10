"""Orchestrator. A fixed workflow; the only open-ended loop is the bounded web researcher.

planner -> retriever -> (widen if thin) -> checker -> web researcher (by rule) -> discovery (if
still thin) -> selector -> caller -> writer

Failure policy: any agent may degrade, none may invent. A failed tool or model leaves a
field 'unknown', which reaches the user as "I couldn't confirm X, call Y".
"""
from __future__ import annotations

import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from app import kb
from app.agents import planner, retriever
from app.agents.caller import call_script
from app.agents.checker import final_status, extract, research, web_reasons
from app.agents.writer import field_words, write
from app.contracts import Candidate, Constraints, Evidence, Pick, PlanRequest, PlanResult
from app.geo import NEIGHBORHOODS, haversine_km
from app.llm import Router
from app.tools.web import Web
from app.trace import Trace

MAX_PICKS = 3
RESEARCH_BUDGET = 4  # candidates the web researcher may work on per request
WIDE_KM = 3.5
FAR_KM = 8.0  # look-further radius for a diet-confirmed place
PHONE = re.compile(r"\(?\b(415|628|650|510)\)?[\s.-]?(\d{3})[\s.-]?(\d{4})\b")


class FaultyWeb(Web):
    """Used by failure-injection evals: the web tool is down."""

    def search(self, query, k=5):
        self.calls += 1
        raise ConnectionError("injected: search provider unreachable")

    def fetch(self, url, max_chars=12000):
        self.calls += 1
        raise ConnectionError("injected: fetch failed")


def wide_area(hood: str, km: float = WIDE_KM) -> list[str]:
    c = NEIGHBORHOODS[hood]
    near = sorted(((n, haversine_km(c, p)) for n, p in NEIGHBORHOODS.items()), key=lambda x: x[1])
    return [n for n, d in near if d <= km]


def confirmed(e: Evidence | None) -> bool:
    return e is not None and e.status in ("confirmed_kb", "confirmed_web")


def rank_key(c: Candidate, cons: Constraints):
    """Retriever score plus what the web settled. Unconfirmed diets lower a place, they do not bury
    a strong cuisine/area match (found by eval case cuisine-respected-01)."""
    st = final_status(c)
    s = c.score
    for d in cons.hard_diets:
        e = st.get(f"diet:{d}")
        if e and e.status == "confirmed_web":
            s += 2.5
    if st.get("hours") and st["hours"].status == "confirmed_web":
        s += 1.5
    all_diets = all(confirmed(st.get(f"diet:{d}")) for d in cons.hard_diets)
    return (-int(all_diets and bool(cons.hard_diets)), -s, c.name)


def viable(c: Candidate) -> bool:
    return not any(e.status == "contradicted" for e in final_status(c).values())


def discover(req: PlanRequest, cons: Constraints, web: Web, router: Router, trace: Trace) -> list[Candidate]:
    """Find places the KB does not have. A web candidate needs a website and a phone on its own page."""
    if not cons.hard_diets and not cons.cuisines:
        return []
    what = " ".join([d.replace("_", "-") for d in cons.hard_diets] + cons.cuisines)
    query = f"{what} restaurant {req.neighborhood} San Francisco"
    out: list[Candidate] = []
    with trace.span("web_discovery", "agent", input={"query": query}) as sp:
        try:
            with trace.span("web.search", "tool", input={"query": query}) as ts:
                hits = web.search(query, k=5)
                ts["output"] = [h.__dict__ for h in hits]
        except Exception as e:
            sp["output"] = f"search failed: {e}"
            return []
        known = {r["website"].split("//")[-1].split("/")[0].removeprefix("www.") for r in kb.load()}
        rejected = []
        for h in hits[:3]:
            dom = h.url.split("//")[-1].split("/")[0].removeprefix("www.")
            if dom in known or any(x in dom for x in ("yelp.", "tripadvisor.", "google.", "opentable.", "doordash.", "ubereats.")):
                rejected.append({"url": h.url, "why": "aggregator or already in KB"})
                continue
            with trace.span("web.fetch", "tool", input={"url": h.url}) as ts:
                try:
                    text = web.fetch(h.url)
                except Exception as e:
                    text = None
                    ts["error"] = str(e)[:200]
                ts["output"] = f"{len(text)} chars" if text else "no page"
            if not text:
                rejected.append({"url": h.url, "why": "page not fetched"})
                continue
            m = PHONE.search(text)
            if not m:
                rejected.append({"url": h.url, "why": "no phone number on page"})
                continue
            name = re.split(r"\s[|\-–:]\s", h.title)[0].strip()[:80]
            cand = Candidate(id="web:" + dom, name=name, website=f"https://{dom}/", phone=f"+1 {m.group(1)}-{m.group(2)}-{m.group(3)}",
                             address=None, neighborhood=req.neighborhood, cuisines=[], source="web", score=1.0,
                             reasons=["found on the web, not in my list"])
            need = [f"diet:{d}" for d in cons.hard_diets] + ["hours"]
            found = extract(text, need, cons.when_is_holiday, h.url, name, router, trace)
            for f in need:
                hit = [e for e in found if e.field == f]
                cand.evidence.append(hit[0] if hit else Evidence(field=f, status="unknown", detail="page does not say"))
            for a in cons.allergies:
                cand.evidence.append(Evidence(field=f"allergy:{a}", status="unknown", detail="needs a call"))
            if cons.party_size >= 7:
                cand.evidence.append(Evidence(field="group_size", status="unknown", detail="needs a call"))
            out.append(cand)
        sp["output"] = {"added": [c.name for c in out], "rejected": rejected}
    return out


def run(req: PlanRequest, *, web: Web | None = None, router: Router | None = None,
        faults: dict | None = None, today: str | None = None) -> PlanResult:
    faults = faults or {}
    router = router or Router()
    router.faults = {k: v for k, v in faults.items() if ":" in k}
    if faults.get("web") == "down":
        web = FaultyWeb(mode="live")
    web = web or Web()
    if today:
        retriever._TODAY["v"] = today
    trace = Trace()
    res = PlanResult(request=req)
    t0 = time.perf_counter()
    try:
        with trace.span("pipeline", "agent", input=req.model_dump(mode="json")):
            cons = planner.plan(req, router, trace)
            res.constraints = cons
            cands = retriever.retrieve(req, cons, trace)
            no_cuisine = bool(cons.cuisines) and not any(retriever.cuisine_match(cons.cuisines, c.cuisines) for c in cands)
            if len(cands) < 3 or no_cuisine:
                res.widened_area = True
                res.widen_reason = (f"my data is thin there ({len(cands)} matching places)" if len(cands) < 3
                                    else f"nothing there serves {' or '.join(x.title() for x in cons.cuisines)} food")
                trace.event("widen_area", reason=res.widen_reason)
                cands = retriever.retrieve(req, cons, trace, area=[req.neighborhood] + [a for a in wide_area(req.neighborhood) if a != req.neighborhood])
                if no_cuisine and not any(retriever.cuisine_match(cons.cuisines, c.cuisines) for c in cands):
                    # nothing close either: go city-wide for the cuisine, keep the nearby places as backups
                    far = [c for c in retriever.retrieve(req, cons, trace, area=wide_area(req.neighborhood, FAR_KM), k=20)
                           if retriever.cuisine_match(cons.cuisines, c.cuisines)]
                    trace.event("look_further_cuisine", found=[c.name for c in far[:3]], km=FAR_KM)
                    cands = far[:3] + [c for c in cands if c.id not in {f.id for f in far[:3]}]

            # fallback rule: which candidates need the live web
            with trace.span("checker", "agent", input={"candidates": [c.name for c in cands]}) as sp:
                # spend the web budget on the most promising leads first: places whose listing already
                # names the diet (stale) beat places with no diet info at all
                def promise(c: Candidate) -> tuple:
                    st = final_status(c)
                    listed = sum(1 for d in cons.hard_diets if st.get(f"diet:{d}") and st[f"diet:{d}"].status in ("confirmed_kb", "stale_kb"))
                    return (-listed, -c.score)
                todo = [(c, web_reasons(c)) for c in sorted(cands, key=promise)]
                todo = [(c, r) for c, r in todo if r][:RESEARCH_BUDGET]
                sp["output"] = {"web_needed_for": {c.name: r for c, r in todo},
                                "kb_enough_for": [c.name for c in cands if not web_reasons(c)]}
            for c, reasons in todo:
                res.web_used = True
                res.web_reasons += [f"{c.name}: {r}" for r in reasons]
            # each candidate's research is independent, so run them side by side
            # (the first live run spent ~80s doing these one after another)
            parent = trace.current()

            def _research(c: Candidate) -> None:
                with trace.adopt(parent):
                    research(c, cons, web, router, trace)
            workers = int(os.environ.get("RESEARCH_WORKERS", "4"))
            if workers > 1 and len(todo) > 1:
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    list(pool.map(_research, [c for c, _ in todo]))
            else:
                for c, _ in todo:
                    research(c, cons, web, router, trace)
            cands = [c for c in cands if viable(c)]

            all_diets = lambda c: all(confirmed(final_status(c).get(f"diet:{d}")) for d in cons.hard_diets)
            if len(cands) < 2 or (cons.hard_diets and not any(all_diets(c) for c in cands)):
                res.web_used = True
                res.web_reasons.append(
                    f"only {len(cands)} usable places in my data near {req.neighborhood}" if len(cands) < 2 else
                    f"no place in my data near {req.neighborhood} is confirmed for {', '.join(cons.hard_diets)}")
                cands += [c for c in discover(req, cons, web, router, trace) if viable(c)]

            cands.sort(key=lambda c: rank_key(c, cons))
            picks = cands[:MAX_PICKS]
            # keep one pick in the cuisine they asked for, if any viable place has it
            # (regression reg-cuisine-respected: diet-listed places crowded out every Mexican place)
            if cons.cuisines and not any(retriever.cuisine_match(cons.cuisines, p.cuisines) for p in picks):
                alt = [c for c in cands[MAX_PICKS:] if retriever.cuisine_match(cons.cuisines, c.cuisines)]
                if alt:
                    trace.event("cuisine_slot", added=alt[0].name)
                    picks = picks[:MAX_PICKS - 1] + [alt[0]]

            # if no pick satisfies every diet, look further (city-wide, KB-confirmed only) for the place
            # confirmed for the most of them. A place confirmed for every diet beats a closer place
            # nobody can vouch for (trace review of adv-injection-notes: Hard Rock led for a halal diner);
            # a place confirmed for some diets is still a better lead than one confirmed for none
            # (live Bayview run: three picks, zero diets confirmed, while SoMa has KB-confirmed halal).
            n_ok = lambda c: sum(1 for d in cons.hard_diets if confirmed(final_status(c).get(f"diet:{d}")))
            if cons.hard_diets and not any(all_diets(p) for p in picks):
                far = retriever.retrieve(req, cons, trace, area=[a for a in wide_area(req.neighborhood, FAR_KM) if a not in cons.area] or ["__none__"], k=20)
                far = [c for c in far if viable(c) and n_ok(c) > max((n_ok(p) for p in picks), default=0)]
                far.sort(key=lambda c: (-n_ok(c), rank_key(c, cons)))
                trace.event("look_further_for_diets", found=[(c.name, n_ok(c)) for c in far[:3]])
                if far and (n_ok(far[0]) == len(cons.hard_diets) or haversine_km(NEIGHBORHOODS[req.neighborhood], NEIGHBORHOODS[far[0].neighborhood]) <= WIDE_KM * 2):
                    res.widened_area = True
                    picks = [far[0]] + picks[:MAX_PICKS - 1]

            # late at night, unknown hours are a bad bet: most places are closed. Keep only places
            # whose listed hours say open; if none, say so instead of guessing (trace review of
            # hours-late-night and decline-wharf-4am).
            h = int(req.time[:2]) * 60 + int(req.time[3:])
            if h >= 22 * 60 + 30 or h < 6 * 60:
                known_open = lambda c: final_status(c).get("hours") and final_status(c)["hours"].status in ("confirmed_kb", "confirmed_web", "stale_kb")
                kept = [c for c in picks if known_open(c)]
                if len(kept) < len(picks):
                    more = [c for c in cands if known_open(c) and c not in kept]
                    kept = (kept + more)[:MAX_PICKS]
                    trace.event("late_night_filter", dropped=[c.name for c in picks if c not in kept], kept=[c.name for c in kept])
                picks = kept

            with trace.span("selector", "step", input={"ranked": [c.name for c in cands]}) as sp:
                for c in picks:
                    st = final_status(c)
                    open_fields = [f for f, e in st.items() if not confirmed(e)]
                    caveats = [f"{field_words(f)}: {st[f].detail}" for f in open_fields]
                    why = c.reasons[:3] + [f"{field_words(f)} confirmed ({'web' if st[f].status == 'confirmed_web' else 'listing'})"
                                           for f, e in st.items() if confirmed(e) and f != "hours"]
                    res.picks.append(Pick(candidate=c, why=why, caveats=caveats,
                                          call_script=call_script(c, req, open_fields, cons.when_is_holiday)))
                if not res.picks:
                    res.declined_reason = ("Nothing in my data or on the web fits every hard constraint "
                                           f"({', '.join(cons.hard_diets + cons.allergies) or 'time and place'}) for that time.")
                sp["output"] = {"picks": [p.candidate.name for p in res.picks], "declined": res.declined_reason}

            res.message, res.message_source = write(res, router, trace)
    except Exception as e:  # last resort: never a stack trace for the user
        trace.event("pipeline_error", error=f"{type(e).__name__}: {e}")
        res.message = ("Something broke on my side while planning, so I don't want to guess. "
                       "Please try again in a minute.")
        res.message_source = "error"
        res.meta["error"] = f"{type(e).__name__}: {e}"
    res.trace = trace.spans
    models = sorted({s.get("model") for s in trace.spans if s.get("kind") == "model" and s.get("status") == "ok"} - {None})
    res.meta.update({
        "trace_id": trace.id, "latency_ms": round((time.perf_counter() - t0) * 1000),
        "web_mode": web.mode, "web_calls": web.calls, "models_used": models,
        "llm_enabled": router.enabled, "cost_usd": round(sum(s.get("cost_usd", 0) for s in trace.spans), 5),
        "fallbacks": [s["name"] for s in trace.spans if s.get("kind") == "model" and s.get("status") not in ("ok", "skipped")],
    })
    return res
