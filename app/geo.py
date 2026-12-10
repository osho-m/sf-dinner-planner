"""San Francisco neighborhoods used for retrieval.

Approximate centroids, hand-entered. The DataSF "Analysis Neighborhoods" polygons are
the better source (point-in-polygon instead of nearest centroid); the build sandbox
could not reach data.sfgov.org, so this is a documented approximation.
"""
from __future__ import annotations

import math

NEIGHBORHOODS: dict[str, tuple[float, float]] = {
    "Marina": (37.8015, -122.4368),
    "Cow Hollow": (37.7975, -122.4365),
    "Pacific Heights": (37.7925, -122.4350),
    "Presidio": (37.7980, -122.4660),
    "Russian Hill": (37.8010, -122.4190),
    "Polk Gulch": (37.7900, -122.4205),
    "Fisherman's Wharf": (37.8080, -122.4177),
    "North Beach": (37.8000, -122.4085),
    "Chinatown": (37.7941, -122.4078),
    "Financial District": (37.7946, -122.3999),
    "Nob Hill": (37.7930, -122.4161),
    "Union Square": (37.7880, -122.4075),
    "Tenderloin": (37.7840, -122.4140),
    "Civic Center": (37.7793, -122.4176),
    "SoMa": (37.7785, -122.4056),
    "Mission Bay": (37.7740, -122.3920),
    "Hayes Valley": (37.7765, -122.4240),
    "Japantown": (37.7854, -122.4294),
    "NoPa": (37.7790, -122.4380),
    "Lower Haight": (37.7720, -122.4310),
    "Haight-Ashbury": (37.7692, -122.4481),
    "Cole Valley": (37.7655, -122.4500),
    "Castro": (37.7609, -122.4350),
    "Mission": (37.7599, -122.4148),
    "Potrero Hill": (37.7605, -122.4010),
    "Dogpatch": (37.7580, -122.3880),
    "Noe Valley": (37.7502, -122.4337),
    "Bernal Heights": (37.7390, -122.4156),
    "Glen Park": (37.7340, -122.4330),
    "Excelsior": (37.7230, -122.4290),
    "Ingleside": (37.7230, -122.4550),
    "Bayview": (37.7300, -122.3900),
    "Inner Richmond": (37.7800, -122.4640),
    "Outer Richmond": (37.7780, -122.4900),
    "Inner Sunset": (37.7640, -122.4660),
    "Outer Sunset": (37.7550, -122.4950),
    "Parkside": (37.7420, -122.4950),
    "West Portal": (37.7400, -122.4660),
    "Forest Hill": (37.7480, -122.4620),
    "Lakeshore": (37.7180, -122.4750),
}

ADJACENT_KM = 1.6  # neighbors = centroids within this distance


def haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def nearest_neighborhood(lat: float, lon: float) -> tuple[str, float]:
    best = min(NEIGHBORHOODS.items(), key=lambda kv: haversine_km((lat, lon), kv[1]))
    return best[0], haversine_km((lat, lon), best[1])


def adjacent(name: str) -> list[str]:
    c = NEIGHBORHOODS[name]
    out = [(n, haversine_km(c, p)) for n, p in NEIGHBORHOODS.items() if n != name]
    return [n for n, d in sorted(out, key=lambda x: x[1]) if d <= ADJACENT_KM]
