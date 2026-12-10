"""Read access to the knowledge base, with freshness rules per field."""
from __future__ import annotations

import json
from datetime import date
from functools import lru_cache
from pathlib import Path

KB_PATH = Path(__file__).resolve().parent.parent / "kb" / "restaurants.json"

# How long a field is trusted after its last check before the agent must re-verify (days).
TTL_DAYS = {"hours": 180, "diet": 365}


@lru_cache(maxsize=1)
def load() -> tuple[dict, ...]:
    return tuple(json.loads(KB_PATH.read_text()))


def by_id(rid: str) -> dict | None:
    for r in load():
        if r["id"] == rid:
            return r
    return None


def all_names() -> list[str]:
    return [r["name"] for r in load()]


def age_days(as_of: str | None, today: date) -> int | None:
    if not as_of:
        return None
    try:
        return (today - date.fromisoformat(as_of)).days
    except ValueError:
        return None


def is_fresh(field: str, as_of: str | None, today: date) -> bool:
    """A field with no check date counts as stale: we cannot say how old it is."""
    a = age_days(as_of, today)
    return a is not None and a <= TTL_DAYS[field]
