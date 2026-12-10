"""Checker: labels every hard constraint on every candidate, and decides when to go to the web.

Status per constraint:
  confirmed_kb   the KB says yes and the fact is within its freshness window
  confirmed_web  a fetched page says yes, with a verbatim quote and URL
  stale_kb       the KB says yes, but the fact is older than its TTL or undated
  unknown        nobody says
  contradicted   the KB or a page says no -> the candidate is dropped

THE FALLBACK RULE (code, not prompt). Go to the live web for a candidate when any of:
  1. a required diet is unknown or stale in the KB
  2. the date is a holiday and the KB hours have no holiday (PH) rule
  3. hours are missing, unparseable or stale
Retrieval alone is enough only when every hard constraint is confirmed_kb.
Allergen handling and tables for big groups are never "confirmed" by a web page; they go
straight to a call script, because a menu page saying "nut-free" is not the kitchen saying it.
"""
from __future__ import annotations

import re
from datetime import date

from app import kb
from app.contracts import Candidate, Constraints, Evidence, PlanRequest
from app.hours import has_ph_rule, is_open, parse, HoursParseError, combine
from app.llm import LLMUnavailable, Router
from app.tools.web import Web
from app.trace import Trace

BIG_GROUP = 7
DIET_LABEL = {"gluten_free": "gluten-free", "dairy_free": "dairy-free"}


def label(d: str) -> str:
    return DIET_LABEL.get(d, d)


def kb_evidence(r: dict, req: PlanRequest, c: Constraints, today: date) -> list[Evidence]:
    ev: list[Evidence] = []
    as_of = r.get("check_date")
    src = "openstreetmap"
    for d in c.hard_diets:
        v = r["diet"].get(d)
        if v in ("yes", "only"):
            fresh = kb.is_fresh("diet", as_of, today)
            ev.append(Evidence(field=f"diet:{d}", status="confirmed_kb" if fresh else "stale_kb",
                               detail=f"listed as {label(d)}" + ("" if fresh else f" (last checked {as_of or 'date unknown'})"),
                               source=src, as_of=as_of))
        elif v == "no":
            ev.append(Evidence(field=f"diet:{d}", status="contradicted", detail=f"listed as not {label(d)}",
                               source=src, as_of=as_of))
        else:
            ev.append(Evidence(field=f"diet:{d}", status="unknown",
                               detail=f"no {label(d)} information" + (" (listed as limited)" if v == "limited" else "")))
    for a in c.allergies:
        ev.append(Evidence(field=f"allergy:{a}", status="unknown",
                           detail=f"{a.replace('_', ' ')} allergy handling is not in any listing; needs a call"))
    if c.party_size >= BIG_GROUP:
        ev.append(Evidence(field="group_size", status="unknown",
                           detail=f"table for {c.party_size} not confirmable from listings; needs a call or booking"))
    ev.append(hours_evidence(r, req, c, today))
    return ev


def hours_evidence(r: dict, req: PlanRequest, c: Constraints, today: date) -> Evidence:
    raw = r.get("opening_hours")
    when = combine(req.date, req.time)
    if not raw:
        return Evidence(field="hours", status="unknown", detail="no hours listed")
    open_ = is_open(raw, when)
    if open_ is None:
        return Evidence(field="hours", status="unknown", detail=f"listed hours '{raw}' do not cover that day")
    try:
        ph = has_ph_rule(parse(raw))
    except HoursParseError:
        ph = False
    as_of = r.get("check_date")
    fresh = kb.is_fresh("hours", as_of, today)
    when_s = when.strftime("%a %b %-d, %-I:%M %p")
    if not open_:
        return Evidence(field="hours", status="contradicted", detail=f"listed hours '{raw}' say closed {when_s}",
                        source="openstreetmap", as_of=as_of)
    if c.when_is_holiday and not ph:
        return Evidence(field="hours", status="unknown",
                        detail=f"regular hours say open, but {c.when_is_holiday} hours are not listed",
                        source="openstreetmap", as_of=as_of)
    return Evidence(field="hours", status="confirmed_kb" if fresh else "stale_kb",
                    detail=f"open {when_s} per listed hours '{raw}'" + ("" if fresh else f" (last checked {as_of or 'date unknown'})"),
                    source="openstreetmap", as_of=as_of)


def web_reasons(cand: Candidate) -> list[str]:
    out = []
    for e in cand.evidence:
        if (e.field.startswith("diet:") or e.field == "hours") and e.status in ("unknown", "stale_kb"):
            out.append(f"{e.field}: {e.status} ({e.detail})")
    return out


# ---------------------------------------------------------------------------------------------
# Evidence extraction from fetched pages
# ---------------------------------------------------------------------------------------------
PATTERNS = {
    "halal": (r"\bhalal\b", r"\b(not|no|non)[- ]halal\b"),
    "kosher": (r"\bkosher\b", r"\b(not|no|non)[- ]kosher\b"),
    "gluten_free": (r"gluten[- ]free|\bceliac\b|\bGF\b", r"(no|not|cannot accommodate|can't accommodate)[^.]{0,20}(gluten|celiac)"),
    "vegetarian": (r"\bvegetarian\b|\bveggie\b", r"no vegetarian"),
    "vegan": (r"\bvegan\b|plant[- ]based", r"no vegan"),
    "dairy_free": (r"dairy[- ]free", r"no dairy[- ]free"),
    "pescetarian": (r"pesc[ae]tarian|seafood", r"$^"),
}
HOLIDAY_WORDS = {
    "Christmas Day": r"christmas|dec(ember)?\.? 25",
    "Christmas Eve": r"christmas eve|dec(ember)?\.? 24",
    "New Year's Day": r"new year'?s day|jan(uary)?\.? 1\b",
    "New Year's Eve": r"new year'?s eve|dec(ember)?\.? 31",
    "Thanksgiving": r"thanksgiving",
}


def _sentence(text: str, i: int, j: int) -> str:
    a = max(text.rfind(".", 0, i), text.rfind("\n", 0, i)) + 1
    b = min([x for x in (text.find(".", j), text.find("\n", j)) if x != -1] or [len(text)])
    return text[a:b + 1].strip()[:300]


def regex_extract(text: str, fields: list[str], holiday: str | None, url: str) -> list[Evidence]:
    out = []
    for f in fields:
        if f.startswith("diet:"):
            d = f[5:]
            pos, neg = PATTERNS[d]
            m = re.search(neg, text, re.I)
            if m:
                out.append(Evidence(field=f, status="contradicted", detail=f"page says not {label(d)}", source=url,
                                    quote=_sentence(text, m.start(), m.end())))
                continue
            m = re.search(pos, text, re.I)
            if m:
                out.append(Evidence(field=f, status="confirmed_web", detail=f"page mentions {label(d)}", source=url,
                                    quote=_sentence(text, m.start(), m.end())))
        elif f == "hours" and holiday:
            hw = HOLIDAY_WORDS.get(holiday, re.escape(holiday))
            m = re.search(rf"closed[^.]{{0,40}}({hw})|({hw})[^.]{{0,40}}closed", text, re.I)
            if m:
                out.append(Evidence(field=f, status="contradicted", detail=f"page says closed on {holiday}", source=url,
                                    quote=_sentence(text, m.start(), m.end())))
                continue
            m = re.search(rf"open[^.]{{0,40}}({hw})|({hw})[^.]{{0,60}}\bopen\b", text, re.I)
            if m:
                out.append(Evidence(field=f, status="confirmed_web", detail=f"page says open on {holiday}", source=url,
                                    quote=_sentence(text, m.start(), m.end())))
    return out


EXTRACT_SCHEMA = {
    "type": "object",
    "properties": {"findings": {"type": "array", "items": {
        "type": "object",
        "properties": {
            "field": {"type": "string"},
            "verdict": {"type": "string", "enum": ["supports", "contradicts", "not_mentioned"]},
            "quote": {"type": "string"},
        },
        "required": ["field", "verdict", "quote"], "additionalProperties": False}}},
    "required": ["findings"], "additionalProperties": False,
}


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def llm_extract(text: str, fields: list[str], holiday: str | None, url: str, name: str,
                router: Router, trace: Trace) -> list[Evidence]:
    asks = []
    for f in fields:
        if f.startswith("diet:"):
            asks.append(f"{f}: does the restaurant serve {label(f[5:])} food?")
        elif f == "hours":
            asks.append(f"hours: is it open on {holiday}?" if holiday else "hours: what are the opening hours?")
    page = _norm(text)

    def check(data: dict) -> str | None:  # a quote that is not on the page is an invented fact
        for x in data["findings"]:
            if x["verdict"] != "not_mentioned" and _norm(x["quote"]) not in page:
                return f"quote not found on page: {x['quote'][:80]!r}"
            if x["field"] not in fields:
                return f"unexpected field {x['field']}"
        return None

    data, model = router.call(
        "extract",
        "You read one restaurant web page and answer narrow questions. Answer only from the page. "
        "For supports/contradicts you must copy an exact quote from the page. If the page does not say, "
        "use not_mentioned with an empty quote. Never infer from cuisine type (a Middle Eastern menu is not proof of halal).",
        f"Restaurant: {name}\nURL: {url}\nQuestions (use the part before ':' as field):\n- " + "\n- ".join(asks)
        + f"\n\nPAGE TEXT:\n{text[:10000]}",
        EXTRACT_SCHEMA, trace, check=check)
    out = []
    for x in data["findings"]:
        if x["verdict"] == "not_mentioned":
            continue
        status = "confirmed_web" if x["verdict"] == "supports" else "contradicted"
        out.append(Evidence(field=x["field"], status=status, source=url, quote=x["quote"][:300],
                            detail=f"page {'confirms' if status == 'confirmed_web' else 'contradicts'} ({model})"))
    return out


def extract(text: str, fields: list[str], holiday: str | None, url: str, name: str,
            router: Router, trace: Trace) -> list[Evidence]:
    with trace.span("extract_evidence", "step", input={"url": url, "fields": fields}) as sp:
        try:
            ev = llm_extract(text, fields, holiday, url, name, router, trace)
            sp["extractor"] = "llm"
        except LLMUnavailable:
            ev = regex_extract(text, fields, holiday, url)
            sp["extractor"] = "regex"
        sp["output"] = [e.model_dump() for e in ev]
        return ev


# ---------------------------------------------------------------------------------------------
# Web researcher: the one bounded agent loop
# ---------------------------------------------------------------------------------------------
def research(cand: Candidate, c: Constraints, web: Web, router: Router, trace: Trace, max_fetches: int = 3) -> None:
    """Try to settle the candidate's open fields from its own site, then a search. Mutates cand.evidence."""
    need = sorted({e.field for e in cand.evidence
                   if (e.field.startswith("diet:") or e.field == "hours") and e.status in ("unknown", "stale_kb")})
    if not need:
        return
    with trace.span("web_researcher", "agent", input={"restaurant": cand.name, "need": need}) as sp:
        r = kb.by_id(cand.id) or {}
        urls = [cand.website] + ([r["menu_url"]] if r.get("menu_url") else [])
        topics = " ".join([label(f[5:]) for f in need if f.startswith("diet:")]
                          + ([f"{c.when_is_holiday} hours"] if "hours" in need and c.when_is_holiday else
                             ["hours"] if "hours" in need else []))
        query = f'"{cand.name}" San Francisco {topics}'
        try:
            with trace.span("web.search", "tool", input={"query": query}) as ts:
                hits = web.search(query, k=3)
                ts["output"] = [h.__dict__ for h in hits]
            urls += [h.url for h in hits if h.url not in urls]
        except Exception as e:  # web down: carry on with what we have
            trace.event("web.search failed", error=str(e)[:200])
        found: list[Evidence] = []
        fetched = 0
        for u in urls:
            if fetched >= max_fetches:
                break
            remaining = [f for f in need if f not in {e.field for e in found}]
            if not remaining:
                break
            with trace.span("web.fetch", "tool", input={"url": u}) as ts:
                try:
                    text = web.fetch(u)
                except Exception as e:
                    text = None
                    ts["status"] = "error"
                    ts["error"] = str(e)[:200]
                ts["output"] = f"{len(text)} chars" if text else "no page"
            fetched += 1
            if text:
                found += extract(text, remaining, c.when_is_holiday, u, cand.name, router, trace)
        for f in need:
            hit = [e for e in found if e.field == f]
            if hit:
                cand.evidence.append(hit[0])
            else:
                old = cand.ev(f)
                cand.evidence.append(Evidence(field=f, status=old.status if old else "unknown",
                                              detail=(old.detail if old else "no information") + "; web check found nothing",
                                              source=old.source if old else None, as_of=old.as_of if old else None))
        sp["output"] = {"settled": [e.model_dump() for e in found], "fetches": fetched}


def final_status(cand: Candidate) -> dict[str, Evidence]:
    """Latest evidence per field."""
    out: dict[str, Evidence] = {}
    for e in cand.evidence:
        out[e.field] = e
    return out
