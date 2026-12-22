"""Refresh kb/raw/osm_rows.jsonl straight from the Overpass API.

This is the refresh path (run nightly, or before a demo). It writes the same row layout
that build_kb.py reads, so: python -m kb.ingest_overpass && python -m kb.build_kb

OSM data is (c) OpenStreetMap contributors, ODbL. Bulk use of Overpass is allowed within
its usage policy (one query, not per-request).
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

import httpx

QUERY = """[out:json][timeout:60];
area(3600111968)->.a;
nwr["amenity"="restaurant"]["phone"]["website"](area.a);
out tags center;"""
ROOT = Path(__file__).resolve().parent.parent


def to_row(e: dict) -> list:
    t = e.get("tags", {})
    lat = e.get("lat") or (e.get("center") or {}).get("lat")
    lon = e.get("lon") or (e.get("center") or {}).get("lon")
    diet = ",".join(f"{k[5:]}={v}" for k, v in t.items() if k.startswith("diet:"))
    extras = []
    if t.get("reservation"):
        extras.append("res=" + t["reservation"])
    if t.get("outdoor_seating") == "yes":
        extras.append("out")
    if t.get("wheelchair"):
        extras.append("wc=" + t["wheelchair"])
    if t.get("website:menu"):
        extras.append("menu=" + t["website:menu"])
    if t.get("check_date"):
        extras.append("cd=" + t["check_date"])
    return [e["type"][0] + str(e["id"]), round(lat * 1e5), round(lon * 1e5), t.get("name", ""), t.get("website", ""),
            t.get("phone", ""), t.get("cuisine", ""), t.get("opening_hours", ""), diet,
            f'{t.get("addr:housenumber", "")} {t.get("addr:street", "")}', t.get("addr:postcode", ""), "|".join(extras)]


MIRRORS = ["https://overpass-api.de/api/interpreter",
           "https://overpass.kumi.systems/api/interpreter",
           "https://overpass.private.coffee/api/interpreter"]
HEADERS = {"User-Agent": "sf-dinner-planner-kb-refresh/1.0 (weekly, one query)"}
WAITS = (0, 30, 60, 120, 240)  # seconds before each round; a full Overpass server asks for exponential backoff


def ask(url: str, not_before: str) -> dict:
    """One query to one mirror. An overloaded or broken server can still answer 200: with a 'remark'
    instead of (or next to) partial data, with an HTML error page, or from a database that stopped
    updating months ago. All of these count as failures."""
    r = httpx.post(url, data={"data": QUERY}, headers=HEADERS, timeout=120)
    r.raise_for_status()
    if "json" not in r.headers.get("content-type", ""):
        raise ValueError(f"not JSON: {' '.join(re.sub('<[^>]*>', ' ', r.text).split())[-160:]}")
    data = r.json()
    if data.get("remark") or not data.get("elements"):
        raise ValueError(data.get("remark") or "no elements in answer")
    stamp = data.get("osm3s", {}).get("timestamp_osm_base", "")
    if stamp < not_before:
        raise ValueError(f"its data is from {stamp or 'an unknown date'}, older than the KB's {not_before}")
    print(f"{url} answered with data from {stamp}")
    return data


def fetch() -> dict:
    """Try each public Overpass mirror, then wait longer before every new round."""
    current = json.loads((ROOT / "kb/raw/meta.json").read_text())["timestamp_osm_base"]
    errors: list[str] = []
    for wait in WAITS:
        if wait:
            print(f"every Overpass mirror failed, next round in {wait} s", flush=True)
            time.sleep(wait)
        errors = []
        for url in MIRRORS:
            try:
                return ask(url, current)
            except (httpx.HTTPError, ValueError) as exc:
                errors.append(f"{url}: {exc}")
    raise SystemExit(f"every Overpass mirror failed in {len(WAITS)} rounds, last errors:\n" + "\n".join(errors))


def main() -> None:
    data = fetch()
    rows = [to_row(e) for e in data["elements"] if e.get("tags", {}).get("name")]
    if len(rows) < 100:  # Overpass sometimes returns a partial answer under load; keep the old snapshot
        raise SystemExit(f"only {len(rows)} rows came back; refusing to overwrite the KB")
    (ROOT / "kb/raw/osm_rows.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in rows) + "\n")
    (ROOT / "kb/raw/meta.json").write_text(json.dumps({"timestamp_osm_base": data.get("osm3s", {}).get("timestamp_osm_base", ""),
                                                         "rows": len(rows)}, indent=1))
    print(f"wrote {len(rows)} rows")


if __name__ == "__main__":
    main()
