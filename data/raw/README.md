# Nomad Lifters gym data snapshot (`data/raw/`)

**Collected:** 2026-12-02 by the `gym-data-curator` agent, using `scripts/collect_osm.py` and `scripts/collect_pages.py`.
This folder is a committed, read-only snapshot. The Netlify build (NLTK and spaCy) reads these files and never goes to the network.

## Sources

1. **OpenStreetMap through the Overpass API.** The primary endpoint is `overpass-api.de`. If it fails, the script tries the mirrors `overpass.kumi.systems` and then `overpass.private.coffee`. The query is `nwr["leisure"="fitness_centre"]` plus `nwr["amenity"="gym"]` within a radius of each city centre, using `out center tags;`.

   | City | Centre | Radius |
   |---|---|---|
   | Miami | 25.7743, -80.1937 | 15 km |
   | Orlando | 28.5384, -81.3789 | 18 km |
   | Daytona Beach | 29.2108, -81.0228 | 18 km |

   Raw responses are saved as `osm_miami.json`, `osm_orlando.json` and `osm_daytona-beach.json`.

2. **Each gym's own website.** The URL comes from the OSM tags `website`, `contact:website` or `brand:website`. When a gym had no website tag, or the tagged URL was dead (404 or a DNS failure), its official site was found by web search. Those URLs are in `website_search.json` and marked `website_source: "search"` in the manifest. A URL was added only when the gym's name and address clearly matched. Gyms that searches showed as closed were skipped, as were chain locations where only a generic brand homepage turned up.

## Files

| File | Contents |
|---|---|
| `osm_<city>.json` | Raw Overpass responses, unmodified |
| `osm_kept.json` | Gyms kept after filtering (with their tags), plus the drop counts for each city |
| `website_search.json` | Hand-curated map of `<osm_type>/<osm_id>` to the official URL found by search |
| `gyms.json` | **The manifest.** One record per kept gym: `id`, `osm_type`, `osm_id`, `name`, `brand`, `city`, `lat`, `lon`, `address` (from `addr:*` tags), `osm_opening_hours`, `phone`, `website`, `website_source` (`osm`, `search` or `null`), `pages` (`[{url, status, chars}]`), `text_file`, `text_chars` |
| `pages/<gym-id>.txt` | Visible text from the homepage plus up to 2 relevant same-site pages. Each page starts with a `=== URL ===` line |

## Filtering (in `collect_osm.py`)

Only named places are kept. The script drops `access=private/no/residents/permit`. It also drops names that suggest a gym the public cannot use: apartments, condos, residences, hotels and resorts, schools, universities, colleges, fire and police stations, the military, hospitals, clubhouses, gymnasiums, church schools, and Rollins College's Alfond centre. Names that are clearly not gyms (nails, physical therapy, weight loss or weight management) and places whose website is a `.edu` site are dropped too.

## Counts

| City | OSM found | Kept | With website | (of which by search) | Usable text (>500 chars) | Dropped |
|---|---|---|---|---|---|---|
| Miami | 63 | 58 | 37 | 9 | 28 | unnamed 2, non-public name 2, .edu site 1 |
| Orlando | 64 | 46 | 25 | 12 | 22 | unnamed 12, non-public name 5, access=private 1 |
| Daytona Beach | 25 | 18 | 12 | 7 | 6 | unnamed 3, non-public name 3, .edu site 1 |
| **Total** | 152 | 122 | 74 | 28 | 56 | |

There are about 0.9 M characters of text across 61 text files, and the whole `data/` folder is about 1.2 MB.

**Known gaps (please read before using the data):**
- Daytona Beach has few OSM gyms, so only 6 have usable text.
- Many listings are chain gyms with no website tag in OSM.
- Planet Fitness's robots.txt blocks our user agent, so we have no text for any Planet Fitness location (10 gyms).
- Some sites render with JavaScript and return almost nothing. Examples are Gold's Gym Ormond Beach (56 chars) and ashtanga-orlando (23 chars). We record those small counts in `text_chars` and do not fill them in.
- Chain pages contain chain-wide text. LA Fitness pages include the brand's class-description page, and `crunch-fitness-orlando` (whose OSM website is crunch.com) and the two `amped-fitness-*` gyms use the brand homepage, not a location page.

## Politeness policy (robots.txt)

- The user agent is `NomadLiftersBot/1.0 (student NLP project)`.
- `robots.txt` is checked with `urllib.robotparser` before **every** URL, including redirect targets on a different host. Disallowed URLs are skipped and recorded as `status: "robots_disallowed"`. A robots.txt that returns 401 or 403 is treated as "disallow all". One that is missing or unreachable is treated as "allow".
- There are at least 2 seconds between requests to the same host. Gyms are grouped by host, and each host is handled by a single worker.
- The timeout is 20 s, and the scripts make no retries against gym sites.
- Each gym gets at most 3 pages: the homepage plus up to 2 same-site links whose URL or link text matches `day pass|guest pass|drop-in|pricing|prices|rates|membership|visit|amenities|hours`.
- Text extraction uses BeautifulSoup and removes `script/style/nav/footer/noscript/svg/iframe/template`. Whitespace is collapsed, and each page is capped at 20,000 chars.

## Re-running

```bash
.venv/bin/python scripts/collect_osm.py            # uses cached osm_*.json; add --refresh to re-query (and --timeout 60 if Overpass is overloaded)
.venv/bin/python scripts/collect_pages.py          # only fetches gyms not already in gyms.json; add --refresh to re-fetch everything
```
Websites change, so a re-run will give slightly different text. The committed snapshot is the reference for evaluation.

## License and attribution

The gym listings (names, locations, tags) are **© OpenStreetMap contributors** and available under the Open Database License (ODbL) 1.0, https://www.openstreetmap.org/copyright. Any derived database (for example `site/data/*.json`) must keep this attribution and is shared under the ODbL.
The website text in `pages/` is copyrighted by each gym. It is stored here only as input for a non-commercial student NLP analysis, and the app should show extracted facts with links back to the gym rather than republishing the text.
