# Polite scraping of gym websites: robots.txt, User-Agent, delays

## urllib.robotparser.RobotFileParser
```python
from urllib import robotparser
rp = robotparser.RobotFileParser()
rp.set_url("https://examplegym.com/robots.txt")
rp.read()
rp.can_fetch(UA_TOKEN, url)      # True/False
rp.crawl_delay(UA_TOKEN)         # seconds or None (3.6+)
rp.request_rate(UA_TOKEN)        # RequestRate(requests, seconds) or None (3.6+)
rp.site_maps()                   # list or None (3.8+)
rp.mtime(); rp.modified()        # last-fetched time bookkeeping
```
Also `parse(lines)` to feed text you fetched yourself (lets you set your own UA/timeout for the robots.txt request).

## RFC 9309 rules to follow
- Group matching by product token, **case-insensitive**; fall back to `*` group. Most specific (longest) rule wins; tie → allow. `/robots.txt` itself is always allowed.
- robots.txt **4xx → may crawl**; **5xx / network error → assume full disallow**. Follow ≥5 redirects.
- Don't trust a cached robots.txt for more than **24 h**. Parse at least 500 KiB.
- `Crawl-delay` is **not** in the standard — but honour it if present (robotparser exposes it).
- robots.txt is a request, not access control — still be polite.
- Caveat (checked in the local CPython source of `RobotFileParser.read`): it calls `urlopen` with the default UA and **no timeout**; 401/403 → disallow all, other 4xx → allow all, 5xx → disallow all; network errors raise. Fetching robots.txt yourself (with UA + timeout) and calling `parse()` gives more control.

## Requests: identify yourself, time out, back off
```python
import urllib.request, urllib.error, time
UA = "NomadLiftersBot/0.1 (+<project repo URL>)"
req = urllib.request.Request(url, headers={"User-Agent": UA})
try:
    with urllib.request.urlopen(req, timeout=15) as r:
        html = r.read().decode(r.headers.get_content_charset() or "utf-8", "replace")
except urllib.error.HTTPError as e:   # catch before URLError (subclass)
    ...
except urllib.error.URLError as e:
    ...
except TimeoutError:
    ...
```
- urllib adds a default `Python-urllib/x.y` UA — override it with an honest, identifying one.
- `timeout` applies to blocking ops (connect etc.); slow reads may raise `TimeoutError` directly.

## House rules (project policy)
- Max ~1 request per site every 5–10 s (or `crawl_delay` if larger); 1–3 pages per gym (home, pricing/day-pass, amenities). Sequential, no parallel hits on the same host.
- Cache raw HTML to disk once; the Netlify build reads the **committed snapshot**, never the live web.
- Skip a gym if robots disallows, the site errors (5xx), or it requires login.
- Store source URL + fetch date with each text record.

## Sources
- https://docs.python.org/3/library/urllib.robotparser.html
- https://www.rfc-editor.org/rfc/rfc9309.html
- https://docs.python.org/3/library/urllib.request.html
- https://wiki.openstreetmap.org/wiki/Overpass_API
