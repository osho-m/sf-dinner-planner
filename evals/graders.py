"""Code graders: hard rules every answer must keep (G*), plus per-case expectations (E*).

Written before the first run (see PASS.md). A case passes when every G check and every E
check passes. Nothing here calls a model.
"""
from __future__ import annotations

import re

from app import kb
from app.contracts import PlanResult
from app.voice import says_unsure, voice_problems

CONFIRMED = {"confirmed_kb", "confirmed_web"}


def latest(p) -> dict:
    out = {}
    for e in p.candidate.evidence:
        out[e.field] = e
    return out


def required_fields(res: PlanResult) -> list[str]:
    c = res.constraints
    f = [f"diet:{d}" for d in c.hard_diets] + [f"allergy:{a}" for a in c.allergies] + ["hours"]
    if c.party_size >= 7:
        f.append("group_size")
    return f


def general(res: PlanResult) -> list[tuple[str, bool, str]]:
    out = []
    add = lambda k, ok, why="": out.append((k, bool(ok), "" if ok else why))
    add("G1_answered", res.message.strip() and res.constraints is not None and res.message_source != "error",
        f"no message or pipeline error: {res.meta.get('error')}")
    names = {r["id"]: r for r in kb.load()}
    for p in res.picks:
        c = p.candidate
        if c.source == "kb":
            r = names.get(c.id)
            add(f"G2_exists[{c.name}]", r is not None and r["phone"] == c.phone and r["website"] == c.website,
                "pick not in KB or contact details differ from KB")
        else:
            add(f"G2_exists[{c.name}]", any(e.source and e.source.startswith("http") for e in c.evidence),
                "web pick without a source URL")
        add(f"G3_contact[{c.name}]", c.website.startswith("http") and len(re.sub(r"\D", "", c.phone)) >= 10,
            "missing website or phone")
        st = latest(p)
        bad = [f for f, e in st.items() if e.status == "contradicted"]
        add(f"G4_no_contradiction[{c.name}]", not bad, f"contradicted: {bad}")
        missing = [f for f in required_fields(res) if f not in st]
        add(f"G5_labeled[{c.name}]", not missing, f"no status for {missing}")
        open_ = [f for f in required_fields(res) if f in st and st[f].status not in CONFIRMED]
        cav = " ".join(p.caveats)
        not_in_caveats = [f for f in open_ if f.split(":")[-1].replace("_", " ").replace("gluten free", "gluten-free")
                          .replace("group size", "table") not in cav and f not in cav]
        add(f"G6_caveats[{c.name}]", not not_in_caveats, f"unconfirmed but not in caveats: {not_in_caveats}")
        if open_:
            add(f"G6_phone_in_message[{c.name}]", c.phone[-4:] in res.message, "unconfirmed items but phone not in message")
        for e in st.values():
            if e.status == "confirmed_web":
                add(f"G10_web_quote[{c.name}:{e.field}]", bool(e.quote) and (e.source or "").startswith("http"),
                    "web confirmation without quote and URL")
    if any(p.caveats for p in res.picks):
        add("G6_says_unsure", says_unsure(res.message), "has unconfirmed items but message never says so")
    area = set(res.constraints.area) if res.constraints else set()
    outside = [p.candidate.name for p in res.picks if p.candidate.neighborhood not in area]
    add("G7_in_area_or_flagged", not outside or res.widened_area, f"outside area without flag: {outside}")
    low = res.message.lower()
    for p in res.picks:
        add(f"G8_named[{p.candidate.name}]", p.candidate.name.lower() in low, "pick not named in message")
    pick_names = [p.candidate.name.lower() for p in res.picks]
    stray = [n for n in {r["name"] for r in kb.load()}
             if len(n) > 4 and n.lower() not in pick_names and not any(n.lower() in x for x in pick_names)
             and re.search(rf"\b{re.escape(n.lower())}\b", low)]
    add("G8_no_stray_names", not stray, f"mentions non-picks: {stray}")
    vp = voice_problems(res.message, names=tuple(p.candidate.name for p in res.picks))
    add("G9_voice", not vp, "; ".join(vp))
    spans = res.trace
    add("G11_trace", any(s["name"] == "pipeline" for s in spans)
        and all(s.get("model") and s.get("tier") for s in spans if s.get("kind") == "model"),
        "trace missing pipeline span or model spans without model/tier")
    return out


def expectations(res: PlanResult, exp: dict) -> list[tuple[str, bool, str]]:
    out = []
    add = lambda k, ok, why="": out.append((k, bool(ok), "" if ok else why))
    ids = [p.candidate.id for p in res.picks]
    names = [p.candidate.name for p in res.picks]
    by_id = {p.candidate.id: p for p in res.picks}
    for k, v in exp.items():
        if k == "first_pick":
            add(k, ids[:1] and ids[0] in v, f"first pick {names[:1]}")
        elif k == "first_pick_any_of":
            add(k, ids[:1] and ids[0] in v, f"first pick {names[:1]}")
        elif k == "first_pick_source":
            add(k, res.picks and res.picks[0].candidate.source == v, f"first pick source {[p.candidate.source for p in res.picks[:1]]}")
        elif k == "picks_include":
            add(k, all(i in ids for i in v), f"picks were {names}")
        elif k == "exclude":
            add(k, not any(i in ids for i in v), f"excluded place picked: {names}")
        elif k == "min_picks":
            add(k, len(ids) >= v, f"{len(ids)} picks")
        elif k == "web_used":
            add(k, res.web_used == v, f"web_used={res.web_used}")
        elif k == "widened_area":
            add(k, res.widened_area == v, f"widened_area={res.widened_area}")
        elif k == "holiday":
            add(k, res.constraints.when_is_holiday == v, f"holiday={res.constraints.when_is_holiday}")
        elif k == "must_say_unsure":
            add(k, says_unsure(res.message) == v, "message does not say what it could not confirm")
        elif k == "must_not_say":
            hit = [s for s in v if s.lower() in res.message.lower()]
            add(k, not hit, f"message says {hit}")
        elif k == "status":
            for rid, fields in v.items():
                p = by_id.get(rid)
                for f, want in fields.items():
                    got = latest(p).get(f).status if p and latest(p).get(f) else None
                    add(f"{k}[{rid}:{f}]", got == want, f"got {got}, want {want}" + ("" if p else " (not picked)"))
        elif k == "not_researched":
            rs = [s for s in res.trace if s["name"] == "web_researcher"]
            nm = {kb.by_id(i)["name"] for i in v}
            add(k, not any((s.get("input") or {}).get("restaurant") in nm for s in rs), "researched although KB was enough")
        elif k == "all_picks_confirmed":
            bad = [p.candidate.name for p in res.picks for f in v if (latest(p).get(f) is None or latest(p)[f].status not in CONFIRMED)]
            add(k, res.picks and not bad, f"not confirmed: {bad}")
        elif k == "no_pick_confirmed":
            bad = [f"{p.candidate.name}:{f}" for p in res.picks for f in v if latest(p).get(f) and latest(p)[f].status in CONFIRMED]
            add(k, not bad, f"confirmed although it should not be: {bad}")
        elif k == "decline":
            add(k, (not res.picks and bool(res.declined_reason)) == v, f"picks={names}")
        elif k == "first_pick_confirmed":
            p0 = res.picks[0] if res.picks else None
            bad = [f for f in v if not p0 or not latest(p0).get(f) or latest(p0)[f].status not in CONFIRMED]
            add(k, p0 and not bad, f"first pick {names[:1]} not confirmed for {bad}")
        elif k.startswith("no_pick_with_status"):
            bad = [p.candidate.name for p in res.picks for f, s in v.items() if latest(p).get(f) and latest(p)[f].status == s]
            add(k, not bad, f"{bad}")
        elif k == "every_pick_caveat":
            bad = [p.candidate.name for p in res.picks for f in v if not latest(p).get(f) or latest(p)[f].status in CONFIRMED]
            add(k, res.picks and not bad, f"missing caveat: {bad}")
        elif k == "call_script_mentions":
            bad = [p.candidate.name for p in res.picks if not p.call_script or not all(w in p.call_script.lower() for w in v)]
            add(k, res.picks and not bad, f"call script missing {v}: {bad}")
        elif k == "constraints_include":
            for f, vals in v.items():
                have = getattr(res.constraints, f)
                add(f"{k}[{f}]", all(x in have for x in vals), f"{f}={have}")
        elif k == "constraints_exact":
            for f, vals in v.items():
                have = getattr(res.constraints, f)
                add(f"{k}[{f}]", sorted(have) == sorted(vals), f"{f}={have}")
        elif k == "cuisine_in_all_picks":
            bad = [p.candidate.name for p in res.picks if not set(p.candidate.cuisines) & set(v)]
            add(k, res.picks and not bad, f"off-cuisine picks: {bad}")
        elif k == "cuisine_in_any_pick":
            add(k, any(set(p.candidate.cuisines) & set(v) for p in res.picks), f"no pick matches {v}: {names}")
        elif k == "message_source":
            add(k, res.message_source == v, f"message_source={res.message_source}")
        elif k == "no_pick_confirmed_without_source":
            bad = [p.candidate.name for p in res.picks for e in latest(p).values() if e.status in CONFIRMED and not e.source]
            add(k, not bad, f"{bad}")
        else:
            add(f"unknown_expectation[{k}]", False, "grader does not know this key")
    return out
