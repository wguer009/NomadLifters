#!/usr/bin/env python3
"""Politely fetch text from each kept gym's own website and write the manifest.

Inputs:
  data/raw/osm_kept.json            (from scripts/collect_osm.py)
  data/raw/website_search.json      (optional, hand-curated: OSM id -> official URL
                                     found by web search for gyms with no website tag)
Outputs:
  data/raw/pages/<gym-id>.txt       combined visible text, `=== URL ===` separators
  data/raw/gyms.json                manifest

Politeness: robots.txt is checked (urllib.robotparser) for our user agent before
every fetch; disallowed URLs are skipped; >= 2 s between requests to the same
host; 20 s timeout; homepage + at most 2 same-site relevant links per gym.

Usage:
    .venv/bin/python scripts/collect_pages.py             # skips gyms already fetched
    .venv/bin/python scripts/collect_pages.py --refresh   # re-fetch everything
"""
from __future__ import annotations

import argparse
import json
import re
import time
import urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlparse, urldefrag

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PAGES = RAW / "pages"
USER_AGENT = "NomadLiftersBot/1.0 (student NLP project)"
TIMEOUT = 20
HOST_DELAY = 2.0
MAX_CHARS = 20_000
MAX_EXTRA_LINKS = 2
LINK_RE = re.compile(
    r"day[\s_-]?pass|daypass|guest[\s_-]?pass|drop[\s_-]?in|pricing|prices|rates|"
    r"membership|visit|amenities|hours",
    re.I,
)
SKIP_EXT = re.compile(r"\.(pdf|jpe?g|png|gif|svg|webp|mp4|zip|docx?|xlsx?)$", re.I)

session = requests.Session()
session.headers.update({"User-Agent": USER_AGENT,
                        "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.5",
                        "Accept-Language": "en-US,en;q=0.8"})
_robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}
_last_hit: dict[str, float] = {}


def slugify(s: str) -> str:
    s = s.lower().replace("&", " and ").replace("'", "")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def normalize_url(u: str) -> str | None:
    u = (u or "").strip().split(";")[0].strip()
    if not u:
        return None
    if not re.match(r"^https?://", u, re.I):
        u = "https://" + u
    return u


def polite_wait(host: str) -> None:
    last = _last_hit.get(host)
    if last is not None:
        delta = time.time() - last
        if delta < HOST_DELAY:
            time.sleep(HOST_DELAY - delta)
    _last_hit[host] = time.time()


def robots_allows(url: str) -> bool:
    p = urlparse(url)
    base = f"{p.scheme}://{p.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            polite_wait(p.netloc)
            r = session.get(base + "/robots.txt", timeout=TIMEOUT)
            if r.status_code in (401, 403):
                rp.disallow_all = True
            elif r.status_code >= 400:
                rp.allow_all = True
            else:
                rp.parse(r.text.splitlines())
        except requests.RequestException:
            rp.allow_all = True  # unreachable robots.txt: treat as no restrictions (standard behaviour)
        _robots[base] = rp
    return _robots[base].can_fetch(USER_AGENT, url)


def visible_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "noscript", "svg", "iframe", "template"]):
        tag.decompose()
    text = soup.get_text(" ")
    return re.sub(r"\s+", " ", text).strip()[:MAX_CHARS]


def fetch(url: str) -> tuple[dict, str | None, str | None]:
    """Return (page_record, html, final_url)."""
    if not robots_allows(url):
        return {"url": url, "status": "robots_disallowed", "chars": 0}, None, None
    polite_wait(urlparse(url).netloc)
    try:
        r = session.get(url, timeout=TIMEOUT, allow_redirects=True)
    except requests.RequestException as e:
        return {"url": url, "status": f"error:{type(e).__name__}", "chars": 0}, None, None
    ctype = r.headers.get("Content-Type", "")
    if r.status_code != 200 or "html" not in ctype.lower():
        return {"url": url, "status": r.status_code if r.status_code != 200 else f"non_html:{ctype[:40]}",
                "chars": 0}, None, None
    # A redirect to another host must also be allowed by that host's robots.txt.
    if urlparse(r.url).netloc != urlparse(url).netloc and not robots_allows(r.url):
        return {"url": url, "status": "robots_disallowed_after_redirect", "chars": 0}, None, None
    return {"url": r.url, "status": 200, "chars": 0}, r.text, r.url


def same_site(a: str, b: str) -> bool:
    ha = urlparse(a).netloc.lower().removeprefix("www.")
    hb = urlparse(b).netloc.lower().removeprefix("www.")
    return ha == hb


def pick_links(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    out: list[str] = []
    seen = {urldefrag(base_url)[0].rstrip("/")}
    for a in soup.find_all("a", href=True):
        href = urldefrag(urljoin(base_url, a["href"]))[0]
        if not href.startswith("http") or SKIP_EXT.search(urlparse(href).path):
            continue
        if not same_site(href, base_url):
            continue
        key = href.rstrip("/")
        if key in seen:
            continue
        text = a.get_text(" ", strip=True)
        if LINK_RE.search(urlparse(href).path) or LINK_RE.search(text):
            seen.add(key)
            out.append(href)
            if len(out) >= MAX_EXTRA_LINKS:
                break
    return out


def collect_gym(gym: dict) -> dict:
    url = gym["website"]
    pages, chunks = [], []
    rec, html, final = fetch(url)
    if html is not None:
        txt = visible_text(html)
        rec["chars"] = len(txt)
        chunks.append((final, txt))
        for link in pick_links(html, final):
            r2, h2, f2 = fetch(link)
            if h2 is not None:
                t2 = visible_text(h2)
                r2["chars"] = len(t2)
                chunks.append((f2, t2))
            pages.append(r2)
    pages.insert(0, rec)
    gym["pages"] = pages
    combined = "\n\n".join(f"=== {u} ===\n{t}" for u, t in chunks if t)
    text_chars = sum(len(t) for _, t in chunks)
    if combined:
        path = PAGES / f"{gym['id']}.txt"
        path.write_text(combined + "\n", encoding="utf-8")
        gym["text_file"] = str(path.relative_to(ROOT))
    else:
        gym["text_file"] = None
    gym["text_chars"] = text_chars
    return gym


def build_address(tags: dict) -> str | None:
    street = " ".join(x for x in [tags.get("addr:housenumber"), tags.get("addr:street")] if x)
    unit = tags.get("addr:unit")
    if unit and street:
        street += f" #{unit}"
    parts = [street, tags.get("addr:city"), " ".join(x for x in [tags.get("addr:state"), tags.get("addr:postcode")] if x)]
    parts = [p for p in parts if p]
    return ", ".join(parts) or tags.get("addr:full") or None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--workers", type=int, default=8, help="parallel gyms (per-host delay still enforced)")
    args = ap.parse_args()
    PAGES.mkdir(parents=True, exist_ok=True)

    kept = json.loads((RAW / "osm_kept.json").read_text())["gyms"]
    search_path = RAW / "website_search.json"
    searched = json.loads(search_path.read_text()) if search_path.exists() else {}
    previous = {}
    if (RAW / "gyms.json").exists() and not args.refresh:
        previous = {(g["osm_type"], g["osm_id"]): g for g in json.loads((RAW / "gyms.json").read_text())}

    gyms, used_ids = [], set()
    for k in kept:
        t = k["tags"]
        base = slugify(f"{t['name']} {k['city']}")
        gid, n = base, 2
        while gid in used_ids:
            gid, n = f"{base}-{n}", n + 1
        used_ids.add(gid)
        site = normalize_url(t.get("website") or t.get("contact:website") or t.get("brand:website") or "")
        source = "osm" if site else None
        # A search-found URL fills a missing website, or replaces a dead OSM one (documented in the JSON).
        s = searched.get(f"{k['osm_type']}/{k['osm_id']}")
        if s:
            site, source = normalize_url(s), "search"
        gyms.append({
            "id": gid, "osm_type": k["osm_type"], "osm_id": k["osm_id"], "name": t["name"],
            "brand": t.get("brand"), "city": k["city"], "lat": k["lat"], "lon": k["lon"],
            "address": build_address(t), "osm_opening_hours": t.get("opening_hours"),
            "phone": t.get("phone") or t.get("contact:phone"), "website": site,
            "website_source": source, "pages": [], "text_file": None, "text_chars": 0,
        })

    todo = []
    for g in gyms:
        prev = previous.get((g["osm_type"], g["osm_id"]))
        if prev and prev.get("website") == g["website"] and prev.get("pages"):
            g.update(pages=prev["pages"], text_file=prev["text_file"], text_chars=prev["text_chars"])
        elif g["website"]:
            todo.append(g)

    # Group by host so one worker handles a host sequentially (keeps per-host delay honest).
    by_host: dict[str, list[dict]] = {}
    for g in todo:
        by_host.setdefault(urlparse(g["website"]).netloc.lower(), []).append(g)

    def run_host(items: list[dict]) -> None:
        for g in items:
            try:
                collect_gym(g)
            except Exception as e:  # never let one site kill the run
                g["pages"] = [{"url": g["website"], "status": f"error:{type(e).__name__}", "chars": 0}]
            print(f"  {g['id']}: {g['text_chars']} chars from {len(g['pages'])} page(s)", flush=True)

    print(f"fetching {len(todo)} gyms across {len(by_host)} hosts ...")
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        list(ex.map(run_host, by_host.values()))

    (RAW / "gyms.json").write_text(json.dumps(gyms, indent=1, ensure_ascii=False))
    for city in sorted({g["city"] for g in gyms}):
        cg = [g for g in gyms if g["city"] == city]
        print(f"{city}: kept {len(cg)}, with website {sum(1 for g in cg if g['website'])}, "
              f"usable text (>500 chars) {sum(1 for g in cg if g['text_chars'] > 500)}")


if __name__ == "__main__":
    main()
