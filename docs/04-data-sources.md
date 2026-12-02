# 04 — Data sources

| Source | What we take | Licence / rules |
|---|---|---|
| **OpenStreetMap** via the Overpass API (`leisure=fitness_centre`, `amenity=gym`) around Miami, Orlando and Daytona Beach | Name, brand, coordinates, address, `opening_hours`, phone, website | ODbL — free to use with attribution "© OpenStreetMap contributors" (shown in the app footer and Resources page). Overpass is a shared free service: one query per city, with retries and pauses. |
| **Each gym's own public website** (homepage + up to 2 pages about pricing / day pass / amenities / hours) | Visible page text only | We check `robots.txt` for our user agent and skip disallowed pages, wait 2 s between requests to a host, and store only text for analysis (no images, no personal data). |
| User input in the live box | Whatever the user pastes (a gym page, a review) | Processed only in the user's browser; nothing is sent anywhere. |

**Not used (on purpose):** Google Maps / Yelp reviews — their terms forbid scraping and their APIs need paid keys. Instead, the live box lets a traveler paste any review they are reading and get NLTK's analysis on the spot.

**Why a committed snapshot instead of live scraping:** Netlify runs no server, browsers can't fetch other sites' pages (CORS), and scraping on every visit would be impolite. So `scripts/collect_*.py` is run by the data curator, the snapshot is committed to `data/raw/`, and the NLP runs over it during every Netlify build. Re-running the scripts refreshes it.

Sources: https://wiki.openstreetmap.org/wiki/Overpass_API · https://wiki.openstreetmap.org/wiki/Tag:leisure%3Dfitness_centre · https://www.openstreetmap.org/copyright · https://docs.python.org/3/library/urllib.robotparser.html
