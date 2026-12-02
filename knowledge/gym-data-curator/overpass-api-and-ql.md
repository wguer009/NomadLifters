# Overpass API + Overpass QL for gym listings

## Endpoint and usage policy (main instance, overpass-api.de, run by FOSSGIS)
- URL: `https://overpass-api.de/api/interpreter` (POST the query as `data=`). The wiki warns it is often overloaded — don't expect high reliability.
- Limits: **≤ 10,000 queries/day and ≤ 1 GB download/day**; for *regular* use divide those by 100. **No parallel scripts.** For an app, all users' requests count together.
- Send a **User-Agent or Referer that uniquely identifies your app**.
- On **HTTP 429 or 406, pause 30 s** before retrying.
- Cache results; for big extracts use Geofabrik downloads + osmium instead.
- Commercial use → self-host or a paid instance. Other instances set their own rules (list on the wiki page).
- For Nomad Lifters: run 3 queries (one per city) **once**, commit the JSON snapshot, never query Overpass from the Netlify build or the browser.

## QL syntax we use
- Settings first: `[out:json][timeout:60];` (default output xml, default timeout 180 s; `[maxsize:bytes]` memory cap). Servers may refuse large values.
- `nwr` = nodes, ways **or** relations (gyms are often mapped as building outlines = ways).
- Tag filter: `[leisure=fitness_centre]`; quote keys with colons: `["contact:website"]`; regex `["name"~"crossfit",i]`; existence `[website]`; negation `[!"name"]`.
- **around**: `(around:RADIUS_M,LAT,LON)` — radius in **metres**.
- bbox: `(south,west,north,east)` (note: URL `bbox=` param is lon-lat order).
- area: `area[name="Miami"]->.a; nwr(area.a)[...]` (area ids = relation id + 3600000000; prefer `map_to_area`).
- union: `( ...; ...; );`
- `out` verbosity: `ids`, `skel`, `body` (default, includes tags), `tags` (ids+tags, **no coordinates**), `meta`. Geometry modifiers: `geom`, `bb`, `center`. **`center`** adds the bbox centre for ways/relations (may lie outside the polygon). Options may be in any order, so `out center;` (body+centre) or `out tags center;` are valid.
  → Use **`out center;`** so every result has `lat/lon` (nodes) or `center.lat/center.lon` (ways/relations) plus tags.

## Example (Miami, 15 km radius; city-centre coordinates approximate)
```
[out:json][timeout:60];
(
  nwr["leisure"="fitness_centre"](around:15000,25.7617,-80.1918);
  nwr["sport"="fitness"]["leisure"="sports_centre"](around:15000,25.7617,-80.1918);
);
out center;
```
Approximate centres (verify before use): Orlando 28.5384,-81.3789; Daytona Beach 29.2108,-81.0228.

Python sketch:
```python
import json, time, urllib.parse, urllib.request
UA = "NomadLifters/0.1 (student NLP project; contact: <repo URL>)"
def overpass(q):
    data = urllib.parse.urlencode({"data": q}).encode()
    req = urllib.request.Request("https://overpass-api.de/api/interpreter", data=data,
                                 headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)
# on HTTPError 429/406: time.sleep(30) then retry once; run cities sequentially.
```
Lat/lon per element: `el.get("lat") or el["center"]["lat"]`.

## Sources
- https://wiki.openstreetmap.org/wiki/Overpass_API
- https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_QL
