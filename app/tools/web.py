"""Live web access: search + fetch, behind one interface with three modes.

- live:   DuckDuckGo HTML search (no key) or Brave Search (BRAVE_API_KEY), httpx page fetch.
- replay: recorded responses from evals/fixtures/web, so evals are deterministic offline.
- off:    no web; every lookup returns nothing (tests the "say you don't know" path).

A missing recording in replay mode returns no results, the same as a live search that
finds nothing. The agent must then say it could not verify.
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import ipaddress
import re
import socket
import threading
import time
from dataclasses import dataclass
from pathlib import Path

import httpx

FIXTURES = Path(__file__).resolve().parents[2] / "evals" / "fixtures" / "web"
UA = "sf-dinner-planner/0.1 (take-home demo; contact via repo)"


@dataclass
class SearchHit:
    title: str
    url: str
    snippet: str


def _key(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:80] + "-" + hashlib.sha1(s.lower().encode(), usedforsecurity=False).hexdigest()[:6]


def _strip_html(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(raw)).strip()


def public_url(url: str) -> bool:
    """Only fetch http(s) URLs whose host resolves to public addresses. URLs come from search
    results and the KB, so without this a crafted link could make the server read internal hosts."""
    try:
        u = httpx.URL(url)
        if u.scheme not in ("http", "https") or not u.host:
            return False
        for info in socket.getaddrinfo(u.host, None):
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                return False
        return True
    except (ValueError, OSError):
        return False


class _TTLCache:
    """Live search/fetch results, shared across requests. Restaurant pages change slowly, and the
    same few sites get checked for many requests, so a few hours of reuse saves most web time."""

    def __init__(self, ttl_s: float, max_items: int = 2000):
        self.ttl, self.max, self.data, self.lock = ttl_s, max_items, {}, threading.Lock()
        self.hits = self.misses = 0

    def get(self, key):
        with self.lock:
            hit = self.data.get(key)
            if hit and time.time() - hit[0] < self.ttl:
                self.hits += 1
                return True, hit[1]
            self.misses += 1
            return False, None

    def put(self, key, value) -> None:
        with self.lock:
            if len(self.data) >= self.max:  # drop the oldest entry
                self.data.pop(min(self.data, key=lambda k: self.data[k][0]))
            self.data[key] = (time.time(), value)


CACHE = _TTLCache(float(os.environ.get("WEB_CACHE_TTL_S", str(6 * 3600))))


class Web:
    def __init__(self, mode: str | None = None, fixture_set: str = "default", record: bool = False):
        self.mode = mode or os.environ.get("WEB_MODE", "live")
        self.fixture_set = fixture_set
        self.record = record or os.environ.get("WEB_RECORD") == "1"
        self.calls = 0
        self.search_down: str | None = None  # set after the first live search failure


    def _replay(self, kind: str, name: str) -> Path | None:
        for s in dict.fromkeys([self.fixture_set, "default"]):
            f = FIXTURES / s / kind / name
            if f.exists():
                return f
        return None

    # --- search ---------------------------------------------------------------
    def search(self, query: str, k: int = 5) -> list[SearchHit]:
        self.calls += 1
        if self.mode == "off":
            return []
        if self.mode == "replay":
            f = self._replay("search", f"{_key(query)}.json")
            if not f:
                return []
            return [SearchHit(**h) for h in json.loads(f.read_text())["hits"]][:k]
        # breaker: one failed live search means the engine is blocking or down for this run,
        # so later searches fail fast instead of each waiting out the timeout (seen on Render:
        # 5 searches x 10s timeouts = 50s of a 107s run)
        if self.search_down:
            raise RuntimeError(f"search skipped: {self.search_down} earlier in this run")
        ok, cached = CACHE.get(("search", query, k))
        if ok:
            return cached
        try:
            hits = self._brave(query, k) if os.environ.get("BRAVE_API_KEY") else self._ddg(query, k)
        except Exception as e:
            self.search_down = type(e).__name__
            raise
        CACHE.put(("search", query, k), hits)
        if self.record:
            d = FIXTURES / self.fixture_set / "search"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{_key(query)}.json").write_text(json.dumps({"query": query, "hits": [h.__dict__ for h in hits]}, indent=1))
        return hits

    def _ddg(self, query: str, k: int) -> list[SearchHit]:
        r = httpx.post("https://html.duckduckgo.com/html/", data={"q": query}, headers={"User-Agent": UA}, timeout=6)
        r.raise_for_status()
        out = []
        for m in re.finditer(r'(?s)<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>.*?class="result__snippet"[^>]*>(.*?)</', r.text):
            url = html.unescape(m.group(1))
            u = re.search(r"uddg=([^&]+)", url)
            if u:
                url = httpx.URL("https://x/?q=" + u.group(1)).params["q"]
            out.append(SearchHit(_strip_html(m.group(2)), url, _strip_html(m.group(3))))
            if len(out) >= k:
                break
        return out

    def _brave(self, query: str, k: int) -> list[SearchHit]:
        r = httpx.get("https://api.search.brave.com/res/v1/web/search", params={"q": query, "count": k},
                      headers={"X-Subscription-Token": os.environ["BRAVE_API_KEY"]}, timeout=10)
        r.raise_for_status()
        return [SearchHit(x.get("title", ""), x["url"], _strip_html(x.get("description", "")))
                for x in r.json().get("web", {}).get("results", [])[:k]]

    # --- fetch ----------------------------------------------------------------
    def fetch(self, url: str, max_chars: int = 12000) -> str | None:
        self.calls += 1
        if self.mode == "off":
            return None
        if self.mode == "replay":
            f = self._replay("pages", f"{_key(url)}.txt")
            return f.read_text()[:max_chars] if f else None
        ok, cached = CACHE.get(("fetch", url, max_chars))
        if ok:
            return cached
        if not public_url(url):
            return None
        try:
            r = httpx.get(url, headers={"User-Agent": UA}, timeout=10, follow_redirects=True)
            text = _strip_html(r.text)[:max_chars] if r.status_code == 200 else None
        except httpx.HTTPError:
            text = None
        CACHE.put(("fetch", url, max_chars), text)
        if text is None:
            return None
        if self.record:
            d = FIXTURES / self.fixture_set / "pages"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{_key(url)}.txt").write_text(text)
        return text


def fixture_path(kind: str, key: str, fixture_set: str = "default") -> Path:
    """Where a recording for a query (kind=search) or url (kind=pages) lives."""
    ext = "json" if kind == "search" else "txt"
    return FIXTURES / fixture_set / kind / f"{_key(key)}.{ext}"
