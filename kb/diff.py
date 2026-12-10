"""Compare two KB snapshots and print a markdown report: added, removed, and changed restaurants.

    python -m kb.diff old_restaurants.json kb/restaurants.json
"""
from __future__ import annotations

import json
import sys

WATCH = ["name", "website", "phone", "opening_hours", "diet", "cuisines", "neighborhood"]


def main(old_path: str, new_path: str) -> None:
    old = {r["id"]: r for r in json.load(open(old_path))}
    new = {r["id"]: r for r in json.load(open(new_path))}
    added = [new[i] for i in new.keys() - old.keys()]
    removed = [old[i] for i in old.keys() - new.keys()]
    changed = []
    for i in new.keys() & old.keys():
        diffs = [f for f in WATCH if old[i].get(f) != new[i].get(f)]
        if diffs:
            changed.append((new[i], diffs))
    print(f"# KB refresh\n\n{len(old)} → {len(new)} restaurants: {len(added)} added, {len(removed)} removed, "
          f"{len(changed)} changed.\n")
    if changed:
        print("## Changed\n\n| Restaurant | Fields |\n|---|---|")
        for r, d in sorted(changed, key=lambda x: x[0]["name"])[:200]:
            print(f"| {r['name']} | {', '.join(d)} |")
    for title, rows in (("Added", added), ("Removed", removed)):
        if rows:
            print(f"\n## {title}\n")
            for r in sorted(rows, key=lambda x: x["name"])[:300]:
                print(f"- {r['name']} ({r['neighborhood']})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
