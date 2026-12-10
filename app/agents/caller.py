"""Caller: prepares what to ask the restaurant, for every fact nobody could confirm.

It does not place calls. Phoning businesses automatically needs consent, a voice stack
and a policy on who is calling; out of scope here. The script is the hand-off to a human
(or, later, to a voice agent).
"""
from __future__ import annotations

from app.agents.writer import field_words
from app.contracts import Candidate, PlanRequest

QUESTIONS = {
    "hours": "Are you open {when}, and is the kitchen serving then?",
    "group_size": "Can you seat {n} people together at {time}, and do you take a reservation for that?",
}


def call_script(c: Candidate, req: PlanRequest, open_fields: list[str], holiday: str | None) -> str | None:
    if not open_fields:
        return None
    when = f"on {req.date:%A, %B %-d}" + (f" ({holiday})" if holiday else "") + f" around {req.time}"
    qs = []
    for f in open_fields:
        if f in QUESTIONS:
            qs.append(QUESTIONS[f].format(when=when, n=req.party_size, time=req.time))
        elif f.startswith("diet:"):
            qs.append(f"Do you have {field_words(f)} for one of us? What on the menu works?")
        elif f.startswith("allergy:"):
            qs.append(f"One of us has a {f[8:].replace('_', ' ')} allergy. Can the kitchen prepare dishes "
                      "without it and avoid cross-contact?")
    return f"Call {c.name} at {c.phone}: " + " ".join(qs)
