"""Small parser for the subset of OSM `opening_hours` syntax seen in the KB.

Returns None (unknown) rather than guessing when a string is outside the subset.
Semantics follow OSM: rules apply left to right and a later rule for a day replaces
an earlier one; times past 24:00 spill into the next day.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta

DAYS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
_SPLIT = re.compile(r";|,\s*(?=(?:Mo|Tu|We|Th|Fr|Sa|Su|PH)\b)")
_DAYTOK = re.compile(r"^(Mo|Tu|We|Th|Fr|Sa|Su|PH)(?:-(Mo|Tu|We|Th|Fr|Sa|Su))?$")
_TIME = re.compile(r"^(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})$")


@dataclass
class Rule:
    days: set[int] | None  # None = every day
    ph: bool
    intervals: list[tuple[int, int]]  # minutes from midnight; empty = closed


class HoursParseError(ValueError):
    pass


def _parse_days(spec: str) -> tuple[set[int], bool]:
    days: set[int] = set()
    ph = False
    for tok in [t.strip() for t in spec.split(",") if t.strip()]:
        m = _DAYTOK.match(tok)
        if not m:
            raise HoursParseError(tok)
        a, b = m.group(1), m.group(2)
        if a == "PH":
            ph = True
            continue
        i = DAYS.index(a)
        if b is None:
            days.add(i)
        else:
            j = DAYS.index(b)
            k = i
            while True:
                days.add(k)
                if k == j:
                    break
                k = (k + 1) % 7
    return days, ph


def _parse_times(spec: str) -> list[tuple[int, int]]:
    spec = spec.strip()
    if spec.lower() in {"off", "closed"}:
        return []
    if spec == "00:00+" or spec == "24/7":
        return [(0, 24 * 60)]
    out = []
    for part in [p.strip() for p in spec.split(",") if p.strip()]:
        m = _TIME.match(part)
        if not m:
            raise HoursParseError(part)
        s = int(m.group(1)) * 60 + int(m.group(2))
        e = int(m.group(3)) * 60 + int(m.group(4))
        if e <= s:
            e += 24 * 60
        out.append((s, e))
    return out


def parse(raw: str) -> list[Rule]:
    raw = (raw or "").strip()
    if not raw:
        raise HoursParseError("empty")
    if raw == "24/7":
        return [Rule(None, True, [(0, 1440)])]
    parts = [p.strip() for p in _SPLIT.split(raw) if p and p.strip()]
    rules: list[Rule] = []
    pending: tuple[set[int], bool] | None = None
    for p in parts:
        m = re.match(r"^((?:(?:Mo|Tu|We|Th|Fr|Sa|Su|PH)(?:-(?:Mo|Tu|We|Th|Fr|Sa|Su))?\s*,?\s*)+)(.*)$", p)
        if m and m.group(1).strip():
            days, ph = _parse_days(m.group(1).replace(" ", ""))
            rest = m.group(2).strip()
            if pending:
                days |= pending[0]
                ph = ph or pending[1]
                pending = None
            if not rest:  # "Mo, Th-Su 14:00-20:00" split into "Mo" + "Th-Su ..."
                pending = (days, ph)
                continue
            rules.append(Rule(days, ph, _parse_times(rest)))
        else:
            if pending:
                raise HoursParseError(p)
            rules.append(Rule(None, False, _parse_times(p)))
    if pending:
        raise HoursParseError("dangling days")
    return rules


def _intervals_for(rules: list[Rule], weekday: int) -> list[tuple[int, int]] | None:
    found = None
    for r in rules:
        if r.days is None or weekday in r.days:
            found = r.intervals
    return found


def has_ph_rule(rules: list[Rule]) -> bool:
    return any(r.ph for r in rules)


def is_open(raw: str, when: datetime) -> bool | None:
    """True/False from regular weekly hours, or None if hours are missing or unparseable."""
    try:
        rules = parse(raw)
    except HoursParseError:
        return None
    m = when.hour * 60 + when.minute
    today = _intervals_for(rules, when.weekday())
    if today and any(s <= m < e for s, e in today):
        return True
    yday = _intervals_for(rules, (when.weekday() - 1) % 7)
    if yday and any(s <= m + 1440 < e for s, e in yday):
        return True
    if today is None and not any(r.intervals for r in rules):
        return None  # only "off" rules (e.g. "Mo,Su off"): the listing says nothing about open days
    return False  # OSM: a day no rule covers is closed


def parse_ok(raw: str) -> bool:
    try:
        parse(raw)
        return True
    except HoursParseError:
        return False


def combine(d: date, hhmm: str) -> datetime:
    h, mi = hhmm.split(":")
    return datetime(d.year, d.month, d.day) + timedelta(hours=int(h), minutes=int(mi))
