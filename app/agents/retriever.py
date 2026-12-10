"""Retriever: filters and ranks the KB. No model.

At 175 rows (700 city-wide) structured filters beat embeddings: the questions are about
neighborhood, diet tags, hours and cuisine, which are fields, not prose.
"""
from __future__ import annotations

from datetime import date

from app import kb
from app.geo import NEIGHBORHOODS, haversine_km
from app.agents.checker import kb_evidence
from app.contracts import Candidate, Constraints, PlanRequest
from app.trace import Trace

CUISINE_ALIASES = {
    "middle eastern": ["middle_eastern", "lebanese", "arab", "mediterranean", "egyptian", "moroccan", "greek"],
    "indian": ["indian", "pakistani", "nepalese"],
    "japanese": ["japanese", "sushi", "ramen", "donburi"],
    "chinese": ["chinese", "dim_sum", "dumpling"],
    "mexican": ["mexican", "tacos"],
    "american": ["american", "burger", "diner", "barbecue", "southern", "breakfast"],
    "southeast asian": ["thai", "vietnamese", "burmese", "lao", "filipino", "pho"],
    "italian": ["italian", "pizza", "pasta", "pinsa"],
}


def cuisine_match(wanted: list[str], have: list[str]) -> bool:
    for w in wanted:
        opts = CUISINE_ALIASES.get(w, [w.replace(" ", "_")])
        if any(o in have for o in opts):
            return True
    return False


def retrieve(req: PlanRequest, c: Constraints, trace: Trace, area: list[str] | None = None, k: int = 8) -> list[Candidate]:
    area = area or c.area
    with trace.span("retriever", "agent", input={"area": area, "diets": c.hard_diets, "cuisines": c.cuisines}) as sp:
        today = date.fromisoformat(trace_today())
        pool, excluded = [], []
        for r in kb.load():
            if r["neighborhood"] not in area:
                continue
            cand = Candidate(id=r["id"], name=r["name"], website=r["website"], phone=r["phone"], address=r["address"],
                             neighborhood=r["neighborhood"], cuisines=r["cuisines"])
            cand.evidence = kb_evidence(r, req, c, today)
            bad = [e for e in cand.evidence if e.status == "contradicted"]
            if bad:
                excluded.append({"name": r["name"], "why": [e.detail for e in bad]})
                continue
            s, why = 0.0, []
            if r["neighborhood"] == area[0]:
                s += 2
                why.append(f"in {area[0]}")
            else:
                s += 1
                km = haversine_km(NEIGHBORHOODS[req.neighborhood], NEIGHBORHOODS[r["neighborhood"]]) if r["neighborhood"] in NEIGHBORHOODS and req.neighborhood in NEIGHBORHOODS else 0
                why.append(f"nearby in {r['neighborhood']}" if km <= 3.5 else f"further out in {r['neighborhood']} (about {km:.0f} km away)")
            if c.cuisines and cuisine_match(c.cuisines, r["cuisines"]):
                s += 3
                why.append("matches cuisine")
            for e in cand.evidence:
                # a listed diet outweighs being one neighborhood over: hard constraints beat distance
                if e.field.startswith("diet:") and e.status == "confirmed_kb":
                    s += 4
                    why.append(f"{e.field[5:].replace('_', '-')} listed")
                elif e.field.startswith("diet:") and e.status == "stale_kb":
                    # listed but old: still the most promising lead (eval diet-halal-union-sq-web-confirms)
                    s += 3
                    why.append(f"{e.field[5:].replace('_', '-')} listed (needs re-check)")
                if e.field == "hours" and e.status == "confirmed_kb":
                    s += 1.5
                    why.append("open at that time per listed hours")
            if c.party_size >= 6 and r.get("reservations") == "yes":
                s += 1
                why.append("takes reservations")
            for st in c.style:
                if st in r["style"]:
                    s += 1
                    why.append(st.replace("_", " "))
            cand.score, cand.reasons = s, why
            pool.append(cand)
        pool.sort(key=lambda x: (-x.score, x.name))
        sp["output"] = {"considered": len(pool) + len(excluded), "excluded": excluded[:15],
                        "top": [(p.name, p.score) for p in pool[:k]]}
        return pool[:k]


_TODAY = {"v": None}


def trace_today() -> str:
    """'Today' for freshness checks. Pinned in evals so results do not drift with the calendar."""
    import os
    return _TODAY["v"] or os.environ.get("PLANNER_TODAY") or date.today().isoformat()
