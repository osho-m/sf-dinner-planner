"""Writer: turns the structured result into the message the group reads.

It only sees the structured picks (names, statuses, details), never raw web text, so it
has nothing to invent from. Its output is checked in code; a failing draft falls to the
next model and finally to the template, which follows the same voice rules.
"""
from __future__ import annotations

import json
import re

from app import kb
from app.agents.checker import label
from app.contracts import PlanResult
from app.llm import LLMUnavailable, Router
from app.trace import Trace
from app.voice import VOICE_PROMPT, says_unsure, voice_problems

SCHEMA = {"type": "object", "properties": {"message": {"type": "string"}}, "required": ["message"],
          "additionalProperties": False}
FIELD_WORDS = {"hours": "hours that day", "group_size": "a table for the group"}


def field_words(f: str) -> str:
    if f.startswith("diet:"):
        return label(f[5:]) + " options"
    if f.startswith("allergy:"):
        return f"{f[8:].replace('_', ' ')} allergy handling"
    return FIELD_WORDS.get(f, f)


def brief(res: PlanResult) -> dict:
    picks = []
    for p in res.picks:
        c = p.candidate
        latest = {}
        for e in c.evidence:
            latest[e.field] = e
        picks.append({
            "name": c.name, "neighborhood": c.neighborhood, "cuisines": c.cuisines, "phone": c.phone,
            "website": c.website, "why": p.why,
            "checks": {f: {"status": e.status, "detail": e.detail} for f, e in latest.items()},
            "not_confirmed": [field_words(f) for f, e in latest.items() if e.status not in ("confirmed_kb", "confirmed_web")],
        })
    r = res.request
    return {
        "group": {"size": r.party_size, "neighborhood": r.neighborhood, "date": str(r.date), "time": r.time,
                  "holiday": res.constraints.when_is_holiday if res.constraints else None,
                  "diets": res.constraints.hard_diets if res.constraints else r.dietary,
                  "allergies": res.constraints.allergies if res.constraints else r.allergies,
                  "budget": r.budget},
        "picks": picks,
        "nothing_fits": res.declined_reason,
        "widened_area": res.widened_area,
        "widen_reason": res.widen_reason,
        "budget_note": "Prices are not in the data; budget was not used to rank." if r.budget != "any" else None,
    }


def check_message(text: str, res: PlanResult) -> str | None:
    probs = voice_problems(text, names=tuple(p.candidate.name for p in res.picks))
    if probs:
        return ", ".join(probs)
    low = text.lower()
    for p in res.picks:
        if p.candidate.name.lower() not in low:
            return f"pick {p.candidate.name!r} not named"
        if p.caveats and p.candidate.phone[-4:] not in text:
            return f"unconfirmed items for {p.candidate.name} but no phone number"
    if any(p.caveats for p in res.picks) and not says_unsure(text):
        return "unconfirmed items but no plain 'could not confirm' statement"
    pick_names = {p.candidate.name.lower() for p in res.picks}
    for n in kb.all_names():  # no restaurant from the KB that is not a pick
        nl = n.lower()
        if len(nl) > 4 and nl not in pick_names and not any(nl in pn for pn in pick_names) \
                and re.search(rf"\b{re.escape(nl)}\b", low):
            return f"mentions non-pick restaurant {n!r}"
    if res.declined_reason and not says_unsure(text) and "no place" not in low and "nothing" not in low:
        return "nothing fits but the message does not say so"
    return None


def nice_when(res: PlanResult) -> str:
    r = res.request
    h, m = map(int, r.time.split(":"))
    t = f"{(h % 12) or 12}:{m:02d} {'PM' if h >= 12 else 'AM'}"
    hol = res.constraints.when_is_holiday if res.constraints else None
    return f"{r.date:%a %b %-d} at {t}" + (f" ({hol})" if hol else "")


def template(res: PlanResult) -> str:
    b = brief(res)
    g = b["group"]
    when = nice_when(res)
    diets = " and ".join(label(d) for d in g["diets"])
    lines = []
    if not b["picks"]:
        lines.append(f"I don't know a place in or near {g['neighborhood']} that fits everyone for {when}.")
        if b["nothing_fits"]:
            lines.append(b["nothing_fits"])
        lines.append("Try a nearby neighborhood or loosen one preference, and I'll look again.")
        return " ".join(lines)
    first = b["picks"][0]
    diet_gap = [x for x in first["not_confirmed"] if x.endswith(" options")]
    if diets and diet_gap:
        lines.append(f"Straight answer: I couldn't confirm a place near {g['neighborhood']} that serves {diets} "
                     f"for {g['size']} on {when}. These are the closest options worth a call.")
        lines.append(f"Start with {first['name']} ({first['neighborhood']}): {'; '.join(first['why'][:3])}.")
    else:
        lines.append(f"For {g['size']} in {g['neighborhood']} on {when}, my first choice is {first['name']} "
                     f"({first['neighborhood']}): {'; '.join(first['why'][:3])}.")
    for p in b["picks"][1:]:
        lines.append(f"Backup: {p['name']} ({p['neighborhood']}): {'; '.join(p['why'][:2])}.")
    if b["widened_area"]:
        lines.append(f"I looked beyond {g['neighborhood']} because {b.get('widen_reason') or 'my data is thin there'}.")
    groups: dict[tuple, list[dict]] = {}
    for p in b["picks"]:
        if p["not_confirmed"]:
            groups.setdefault(tuple(p["not_confirmed"]), []).append(p)
    for gaps, ps in groups.items():
        if len(ps) == 1:
            lines.append(f"For {ps[0]['name']} I couldn't confirm {', '.join(gaps)}. Call {ps[0]['phone']} before you go.")
        else:
            calls = "; ".join(f"{p['name']} {p['phone']}" for p in ps)
            lines.append(f"I couldn't confirm {', '.join(gaps)} for {'these' if len(ps) > 2 else 'either'}, so call ahead: {calls}.")
    if b["budget_note"]:
        lines.append(b["budget_note"])
    return "\n".join(lines)


def write(res: PlanResult, router: Router, trace: Trace) -> tuple[str, str]:
    with trace.span("writer", "agent", input=brief(res)) as sp:
        try:
            data, model = router.call(
                "write", VOICE_PROMPT,
                "Write the message for this group from this JSON. Use the phone numbers exactly as given.\n"
                + json.dumps(brief(res), indent=1),
                SCHEMA, trace, check=lambda d: check_message(d["message"], res))
            msg, src = data["message"], model
        except LLMUnavailable as e:
            msg, src = template(res), "template"
            sp["fallback_reason"] = str(e)[:300]
            problem = check_message(msg, res)
            if problem:  # the template must pass its own rules too; surface it loudly in the trace
                sp["status"] = "error"
                sp["error"] = f"template failed voice check: {problem}"
        sp["output"] = {"source": src, "message": msg}
        return msg, src
