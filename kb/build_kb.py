"""Build kb/restaurants.json from raw OpenStreetMap rows.

Input rows (kb/raw/osm_rows.jsonl) come from Overpass via `ingest_overpass.py`
(or, for the snapshot in this repo, the same query run through a data provider):
    area 3600111968 (San Francisco) nwr[amenity=restaurant][website][phone]

Row layout: [osm_ref, lat*1e5, lon*1e5, name, website, phone, cuisine, opening_hours,
             diet "k=v,...", street address, postcode, extras "res=..|out|wc=..|menu=..|cd=.."]

Every field keeps its provenance so the agents can say where a fact came from and how old it is.
Run: python -m kb.build_kb
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.geo import nearest_neighborhood  # noqa: E402
from app.hours import parse_ok  # noqa: E402

_META = ROOT / "kb/raw/meta.json"  # written by ingest_overpass.py: when OSM data was current
SNAPSHOT_DATE = (json.loads(_META.read_text())["timestamp_osm_base"][:10] if _META.exists()
                 else "2026-12-09")  # first snapshot: Overpass timestamp_osm_base 2026-12-09T18:08:44Z
DIET_KEYS = {"halal", "kosher", "vegetarian", "vegan", "gluten_free", "dairy_free", "pescetarian"}
CASUAL = {"sandwich", "pizza", "burger", "tacos", "diner", "breakfast", "noodle", "pho", "salad", "coffee",
          "ice_cream", "pancake", "dumpling", "chicken", "poke", "donburi", "curry", "ramen"}


def norm_url(u: str) -> str:
    u = u.strip()
    return u if u.startswith("http") else "https://" + u


def norm_phone(p: str) -> str:
    digits = re.sub(r"\D", "", p)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return p.strip()
    return f"+1 {digits[0:3]}-{digits[3:6]}-{digits[6:]}"


def build_row(r: list) -> dict:
    ref, lat, lon, name, website, phone, cuisine, hours, diet, street, postcode, extras = r
    lat, lon = lat / 1e5, lon / 1e5
    osm_type = {"n": "node", "w": "way", "r": "relation"}[ref[0]]
    osm_url = f"https://www.openstreetmap.org/{osm_type}/{ref[1:]}"
    ex = {}
    for e in [x for x in extras.split("|") if x]:
        k, _, v = e.partition("=")
        ex[k] = v or "yes"
    check_date = ex.get("cd")
    diets = {}
    for kv in [x for x in diet.split(",") if x]:
        k, _, v = kv.partition("=")
        k = k.replace("-", "_")
        if k in DIET_KEYS:
            diets[k] = v  # yes / no / only / limited
    hood, dist = nearest_neighborhood(lat, lon)
    cuisines = [c.strip().lower() for c in cuisine.split(";") if c.strip()]
    style = []
    if any(c in CASUAL for c in cuisines):
        style.append("casual")
    if ex.get("out") == "yes":
        style.append("outdoor")
    if ex.get("res") == "yes":
        style.append("takes_reservations")
    src = {"source": "openstreetmap", "url": osm_url, "as_of": check_date or None, "snapshot": SNAPSHOT_DATE}
    return {
        "id": ref,
        "name": name.strip(),
        "website": norm_url(website),
        "phone": norm_phone(phone),
        "phone_raw": phone,
        "address": street.strip() or None,
        "postcode": postcode or None,
        "lat": lat,
        "lon": lon,
        "neighborhood": hood,
        "neighborhood_confidence": "high" if dist < 0.8 else "low",
        "cuisines": cuisines,
        "opening_hours": hours or None,
        "opening_hours_parseable": bool(hours) and parse_ok(hours),
        "diet": diets,
        "reservations": ex.get("res"),
        "outdoor_seating": ex.get("out") == "yes",
        "wheelchair": ex.get("wc"),
        "menu_url": norm_url(ex["menu"]) if ex.get("menu") else None,
        "style": style,
        "price_tier": None,  # not in OSM; see NOTES.md
        "provenance": {
            "identity": src,  # name, website, phone, address
            "hours": src if hours else None,
            "diet": src if diets else None,
            "style": {"source": "derived from OSM cuisine/outdoor_seating/reservation tags", "as_of": check_date},
        },
        "check_date": check_date,
    }


def main() -> None:
    rows = [json.loads(line) for line in (ROOT / "kb/raw/osm_rows.jsonl").read_text().splitlines() if line.strip()]
    kb = [build_row(r) for r in rows]
    ids = [k["id"] for k in kb]
    assert len(ids) == len(set(ids)), "duplicate ids"
    assert all(k["website"] and k["phone"] for k in kb), "website and phone are required"
    (ROOT / "kb/restaurants.json").write_text(json.dumps(kb, indent=1, ensure_ascii=False))
    sample = [k for k in kb if k["diet"]][:12] + [k for k in kb if not k["diet"]][:8]
    (ROOT / "kb/sample.json").write_text(json.dumps(sample, indent=1, ensure_ascii=False))
    by_hood: dict[str, int] = {}
    for k in kb:
        by_hood[k["neighborhood"]] = by_hood.get(k["neighborhood"], 0) + 1
    stats = {
        "restaurants": len(kb),
        "with_hours": sum(1 for k in kb if k["opening_hours"]),
        "hours_parseable": sum(1 for k in kb if k["opening_hours_parseable"]),
        "with_any_diet_tag": sum(1 for k in kb if k["diet"]),
        "halal_yes": sum(1 for k in kb if k["diet"].get("halal") in ("yes", "only")),
        "gluten_free_yes": sum(1 for k in kb if k["diet"].get("gluten_free") in ("yes", "only")),
        "with_check_date": sum(1 for k in kb if k["check_date"]),
        "by_neighborhood": dict(sorted(by_hood.items(), key=lambda x: -x[1])),
    }
    (ROOT / "kb/stats.json").write_text(json.dumps(stats, indent=1))
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
