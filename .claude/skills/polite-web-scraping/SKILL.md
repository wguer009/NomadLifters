---
name: polite-web-scraping
description: Fetch gym website text politely and legally.
---

# polite-web-scraping

User agent `NomadLiftersBot/1.0 (student NLP project)`. Check robots.txt with `urllib.robotparser` and skip disallowed URLs. 2 s between requests per host, 20 s timeout, homepage + at most 2 pricing/day-pass/amenities pages. Keep visible text only (BeautifulSoup, drop script/style/nav/footer). Never scrape review sites (Google, Yelp).

**Used by:** `gym-data-curator`
