"""Planner: turns the form into hard constraints and preferences.

Mostly deterministic. The one judgment call is reading the free-text notes field
("my sister is celiac", "someone has a peanut allergy"), which a model does better than
keywords. The keyword reader is the fallback and also the check on the model: the model
may add constraints, but may not drop one the form already set.
"""
from __future__ import annotations

import re
from datetime import date

import holidays

from app.contracts import ALLERGIES, DIETS, Constraints, PlanRequest
from app.geo import adjacent
from app.llm import LLMUnavailable, Router
from app.trace import Trace

KEYWORDS = {
    "gluten_free": [r"celiac", r"coeliac", r"gluten"],
    "halal": [r"halal"],
    "kosher": [r"kosher"],
    "vegan": [r"vegan", r"plant[- ]based"],
    "vegetarian": [r"vegetarian", r"veggie"],
    "dairy_free": [r"dairy[- ]free", r"lactose"],
    "peanut": [r"peanut"],
    "tree_nut": [r"tree[- ]nut", r"\bnut allerg", r"\bnuts\b"],
    "shellfish": [r"shellfish", r"shrimp", r"crab", r"prawn"],
    "sesame": [r"sesame"],
    "egg": [r"\begg"],
    "soy": [r"\bsoy"],
}

SCHEMA = {
    "type": "object",
    "properties": {
        "extra_diets": {"type": "array", "items": {"type": "string", "enum": DIETS}},
        "extra_allergies": {"type": "array", "items": {"type": "string", "enum": ALLERGIES}},
        "reading": {"type": "string"},
    },
    "required": ["extra_diets", "extra_allergies", "reading"],
    "additionalProperties": False,
}


def holiday_name(d: date) -> str | None:
    cal = holidays.country_holidays("US", subdiv="CA", years=d.year)
    name = cal.get(d)
    if name:
        return name
    if (d.month, d.day) in {(12, 24), (12, 31)}:  # not legal holidays, but many places change hours
        return "Christmas Eve" if d.day == 24 else "New Year's Eve"
    return None


def keyword_notes(notes: str) -> tuple[list[str], list[str]]:
    low = notes.lower()
    diets, allergies = [], []
    for k, pats in KEYWORDS.items():
        if any(re.search(p, low) for p in pats):
            (diets if k in DIETS else allergies).append(k)
    return diets, allergies


def plan(req: PlanRequest, router: Router, trace: Trace) -> Constraints:
    with trace.span("planner", "agent", input=req.model_dump(mode="json")) as sp:
        diets, allergies, derived = list(req.dietary), list(req.allergies), []
        if req.notes.strip():
            kd, ka = keyword_notes(req.notes)
            try:
                data, model = router.call(
                    "planner",
                    "Read a dinner group's free-text note. Return only dietary needs and allergies it states "
                    "for someone in the group. Do not guess. Empty lists if none.",
                    f"Note: {req.notes!r}",
                    SCHEMA,
                    trace,
                )
                md, ma = data["extra_diets"], data["extra_allergies"]
                sp["notes_reader"] = model
                # union with keywords: a model miss never drops a safety constraint
                kd, ka = sorted(set(kd) | set(md)), sorted(set(ka) | set(ma))
            except LLMUnavailable:
                sp["notes_reader"] = "keywords"
            for d in kd:
                if d not in diets:
                    diets.append(d)
                    derived.append(f"diet:{d} (from notes)")
            for a in ka:
                if a not in allergies:
                    allergies.append(a)
                    derived.append(f"allergy:{a} (from notes)")
        c = Constraints(
            hard_diets=sorted(diets),
            allergies=sorted(allergies),
            party_size=req.party_size,
            when_is_holiday=holiday_name(req.date),
            cuisines=[x.lower() for x in req.cuisines],
            style=req.style,
            budget=req.budget,
            area=[req.neighborhood] + adjacent(req.neighborhood),
            notes_derived=derived,
        )
        sp["output"] = c.model_dump()
        return c
