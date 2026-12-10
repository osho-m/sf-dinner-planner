"""Write the recorded web responses used by replay-mode evals.

IMPORTANT: these pages are SYNTHETIC test doubles, written by hand to exercise one behavior
each (a page that confirms halal, a page that says closed on Christmas, a page for a place
the KB does not have). They are not claims about the real restaurants. Every page starts
with a banner saying so, and fictional places use .test domains and 555 phone numbers.

A live run can replace them: WEB_MODE=live WEB_RECORD=1 records real responses into
evals/fixtures/web/<set>/.  Run: python -m evals.fixtures.make_fixtures
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from app.tools.web import FIXTURES, fixture_path  # noqa: E402

BANNER = "[SYNTHETIC TEST FIXTURE - not real restaurant content] "

PAGES = {
    # set "default": used by every case unless it names another set
    "default": {
        "https://pakwanrestaurant.com/oferrell/":
            "Pakwan O'Farrell. Pakistani and Indian food. All the meat we serve is halal (zabiha). "
            "Vegetarian curries every day. Open daily 11am to 11pm.",
        "https://www.burmalove.co/":
            "Burma Love, Mint Plaza. Many dishes are gluten-free; ask your server for the gluten-free menu. "
            "Vegan options marked on the menu.",
    },
    # set "xmas_closed": the web contradicts the KB for a holiday
    "xmas_closed": {
        "https://www.abusalimsf.com/home":
            "Abu Salim Middle Eastern Grill. Halal Middle Eastern grill on Haight Street. "
            "Holiday notice: we are closed on Christmas Day (December 25) and reopen December 26.",
    },
    # set "bayview_discovery": a place the KB does not have, found by web search
    "bayview_discovery": {
        "https://fixture-halal-kitchen.test/":
            "Fixture Halal Kitchen, Third Street, Bayview, San Francisco. Call (415) 555-0142. "
            "All meat is halal. A separate gluten-free menu is available and the fryer is dedicated. "
            "Holiday hours: open Christmas Day 12pm to 9pm. Large groups welcome with a reservation.",
    },
}

SEARCHES = {
    "bayview_discovery": {
        "gluten-free halal restaurant Bayview San Francisco": [
            {"title": "Fixture Halal Kitchen | Bayview", "url": "https://fixture-halal-kitchen.test/",
             "snippet": "Halal kitchen on Third Street with a gluten-free menu."},
            {"title": "Best halal in SF - Yelp", "url": "https://www.yelp.com/search?find_desc=halal",
             "snippet": "Aggregator page."},
        ],
    },
}


def main() -> None:
    for s in set(PAGES) | set(SEARCHES):
        shutil.rmtree(FIXTURES / s, ignore_errors=True)
    n = 0
    for s, pages in PAGES.items():
        for url, text in pages.items():
            p = fixture_path("pages", url, s)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(BANNER + text)
            n += 1
    for s, searches in SEARCHES.items():
        for q, hits in searches.items():
            p = fixture_path("search", q, s)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps({"query": q, "hits": hits, "synthetic": True}, indent=1))
            n += 1
    print(f"wrote {n} fixtures under {FIXTURES}")


if __name__ == "__main__":
    main()
