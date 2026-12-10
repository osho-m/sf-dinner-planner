"""Typed messages passed between agents. Every hand-off is one of these, never free text."""
from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.geo import NEIGHBORHOODS

DIETS = ["halal", "kosher", "vegetarian", "vegan", "gluten_free", "dairy_free", "pescetarian"]
ALLERGIES = ["peanut", "tree_nut", "shellfish", "fish", "sesame", "soy", "egg", "dairy", "wheat"]
STYLES = ["casual", "date_night", "group_friendly", "outdoor", "quick", "takes_reservations"]
Status = Literal["confirmed_kb", "confirmed_web", "stale_kb", "unknown", "contradicted"]


class PlanRequest(BaseModel):
    """What the preset question screen sends."""
    neighborhood: str
    party_size: int = Field(ge=1, le=40)
    cuisines: list[str] = []
    dietary: list[str] = []  # each must hold for at least one diner, so the venue must serve it
    allergies: list[str] = []
    budget: Literal["$", "$$", "$$$", "$$$$", "any"] = "any"
    style: list[str] = []
    date: date
    time: str = Field(pattern=r"^\d{2}:\d{2}$")
    notes: str = ""

    @field_validator("neighborhood")
    @classmethod
    def known_hood(cls, v: str) -> str:
        if v not in NEIGHBORHOODS:
            raise ValueError(f"unknown neighborhood {v!r}")
        return v

    @field_validator("dietary")
    @classmethod
    def known_diet(cls, v: list[str]) -> list[str]:
        bad = [d for d in v if d not in DIETS]
        if bad:
            raise ValueError(f"unknown dietary values {bad}")
        return sorted(set(v))

    @field_validator("allergies")
    @classmethod
    def known_allergy(cls, v: list[str]) -> list[str]:
        bad = [a for a in v if a not in ALLERGIES]
        if bad:
            raise ValueError(f"unknown allergy values {bad}")
        return sorted(set(v))


class Constraints(BaseModel):
    """Planner output: what is a hard rule and what is a preference."""
    hard_diets: list[str]
    allergies: list[str]
    party_size: int
    when_is_holiday: str | None  # holiday name, if any
    cuisines: list[str]
    style: list[str]
    budget: str
    area: list[str]  # requested neighborhood first, then adjacent ones
    notes_derived: list[str] = []  # constraints the planner read out of free-text notes


class Evidence(BaseModel):
    field: str  # e.g. "diet:halal", "allergy:peanut", "hours", "group_size"
    status: Status
    detail: str
    source: str | None = None  # "openstreetmap" | url
    quote: str | None = None  # verbatim text from the source, for web evidence
    as_of: str | None = None


class Candidate(BaseModel):
    id: str
    name: str
    website: str
    phone: str
    address: str | None
    neighborhood: str
    cuisines: list[str]
    source: Literal["kb", "web"] = "kb"
    score: float = 0
    reasons: list[str] = []
    evidence: list[Evidence] = []

    def ev(self, field: str) -> Evidence | None:
        found = [e for e in self.evidence if e.field == field]
        return found[-1] if found else None


class Pick(BaseModel):
    candidate: Candidate
    why: list[str]
    caveats: list[str]  # every hard constraint that is not confirmed lands here
    call_script: str | None = None


class PlanResult(BaseModel):
    request: PlanRequest
    constraints: Constraints | None = None
    picks: list[Pick] = []
    declined_reason: str | None = None  # set when nothing fits and we say so
    widened_area: bool = False
    widen_reason: str = ""  # said to the user, e.g. "nothing in Excelsior serves french"
    message: str = ""
    message_source: str = ""  # which model (or template) wrote the message
    web_used: bool = False
    web_reasons: list[str] = []
    trace: list[dict] = []
    meta: dict = {}
