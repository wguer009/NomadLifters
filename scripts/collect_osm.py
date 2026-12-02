#!/usr/bin/env python3
"""Collect gym listings from OpenStreetMap via the Overpass API.

For each city we query `leisure=fitness_centre` and `amenity=gym` (nodes, ways,
relations) within a radius of the city centre, save the raw Overpass JSON to
data/raw/osm_<city-slug>.json, then filter to named, plausibly public gyms and
write data/raw/osm_kept.json (consumed by scripts/collect_pages.py).

Data (c) OpenStreetMap contributors, available under the ODbL.

Usage:
    .venv/bin/python scripts/collect_osm.py            # query Overpass (skips cities already cached)
    .venv/bin/python scripts/collect_osm.py --refresh  # force re-query
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"

ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
USER_AGENT = "NomadLiftersBot/1.0 (student NLP project)"

CITIES = [
    {"name": "Miami", "slug": "miami", "lat": 25.7743, "lon": -80.1937, "radius_m": 15000},
    {"name": "Orlando", "slug": "orlando", "lat": 28.5384, "lon": -81.3789, "radius_m": 18000},
    {"name": "Daytona Beach", "slug": "daytona-beach", "lat": 29.2108, "lon": -81.0228, "radius_m": 18000},
]

# Names suggesting a gym not open to the public (residential, hotel, school, etc.)
NON_PUBLIC_RE = re.compile(
    r"\b(apartments?|apts?|residences?|residential|condos?|condominium|tower[s]?|"
    r"hotel|resort|inn|suites|marriott|hilton|hyatt|sheraton|westin|"
    r"school|elementary|middle school|high school|academy charter|university|college|"
    r"campus|fire|police|sheriff|military|army|navy|air force|national guard|"
    r"clubhouse|leasing|hospital|employee|staff only|residents|gymnasium|saint|alfond|nails|physical therapy|weight management|weight loss)\b",
    re.I,
)
NON_PUBLIC_ACCESS = {"private", "no", "customers_only_residents", "residents", "permit"}


def build_query(c: dict, radius_m: int, timeout: int) -> str:
    around = f"around:{radius_m},{c['lat']},{c['lon']}"
    return (
        f"[out:json][timeout:{timeout}];\n"
        "(\n"
        f'  nwr["leisure"="fitness_centre"]({around});\n'
        f'  nwr["amenity"="gym"]({around});\n'
        ");\n"
        "out center tags;"
    )


def overpass(query: str, max_tries: int = 5, timeout: int = 180) -> dict:
    last_err = None
    for attempt in range(max_tries):
        url = ENDPOINTS[attempt % len(ENDPOINTS)]
        try:
            r = requests.post(url, data={"data": query}, timeout=timeout,
                              headers={"User-Agent": USER_AGENT})
            if r.status_code == 200:
                return r.json()
            last_err = f"HTTP {r.status_code} from {url}"
        except (requests.RequestException, ValueError) as e:
            last_err = f"{type(e).__name__} from {url}: {e}"
        wait = min(5 * (2 ** attempt), 40)
        print(f"  attempt {attempt + 1} failed ({last_err}); retrying in {wait}s", file=sys.stderr)
        time.sleep(wait)
    raise RuntimeError(f"Overpass failed after {max_tries} tries: {last_err}")


def slugify(s: str) -> str:
    s = s.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def drop_reason(tags: dict) -> str | None:
    name = tags.get("name", "")
    if not name.strip():
        return "unnamed"
    if tags.get("access", "").lower() in NON_PUBLIC_ACCESS:
        return "access=" + tags["access"]
    if NON_PUBLIC_RE.search(name):
        return "non-public name"
    site = tags.get("website") or tags.get("contact:website") or ""
    if re.search(r"\.edu(/|$)", site, re.I):
        return "university/school website"
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="re-query Overpass even if cached")
    ap.add_argument("--timeout", type=int, default=180, help="HTTP/Overpass timeout in seconds")
    args = ap.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)

    kept_all, stats = [], {}
    for i, c in enumerate(CITIES):
        path = RAW / f"osm_{c['slug']}.json"
        if path.exists() and not args.refresh:
            print(f"{c['name']}: using cached {path.relative_to(ROOT)}")
            data = json.loads(path.read_text())
        else:
            if i > 0:
                time.sleep(5)  # be gentle with the public Overpass servers
            print(f"{c['name']}: querying Overpass ...")
            data = None
            # Fall back to smaller radii if the full-radius query keeps failing.
            for radius in (c["radius_m"], int(c["radius_m"] * 0.7)):
                try:
                    data = overpass(build_query(c, radius, args.timeout), timeout=args.timeout)
                    data["nomadlifters_radius_m"] = radius
                    break
                except RuntimeError as e:
                    print(f"  radius {radius} m failed: {e}", file=sys.stderr)
            if data is None:
                print(f"  giving up on {c['name']} for now", file=sys.stderr)
                continue
            path.write_text(json.dumps(data, indent=1, ensure_ascii=False))

        elements = data.get("elements", [])
        dropped: dict[str, int] = {}
        kept = []
        seen = set()
        for el in elements:
            tags = el.get("tags", {})
            reason = drop_reason(tags)
            if reason:
                dropped[reason] = dropped.get(reason, 0) + 1
                continue
            key = (el["type"], el["id"])
            if key in seen:
                continue
            seen.add(key)
            lat = el.get("lat", el.get("center", {}).get("lat"))
            lon = el.get("lon", el.get("center", {}).get("lon"))
            kept.append({"osm_type": el["type"], "osm_id": el["id"], "city": c["name"],
                         "lat": lat, "lon": lon, "tags": tags})
        stats[c["name"]] = {"osm_found": len(elements), "kept": len(kept), "dropped": dropped}
        print(f"  found {len(elements)}, kept {len(kept)}, dropped {dropped}")
        kept_all.extend(kept)

    (RAW / "osm_kept.json").write_text(json.dumps(
        {"stats": stats, "gyms": kept_all}, indent=1, ensure_ascii=False))
    print(f"wrote {len(kept_all)} kept gyms to data/raw/osm_kept.json")


if __name__ == "__main__":
    main()
