---
name: osm-overpass-gyms
description: Query OpenStreetMap gyms with Overpass.
---

# osm-overpass-gyms

Use `nwr["leisure"="fitness_centre"](around:R,lat,lon); nwr["amenity"="gym"](around:R,lat,lon); out center tags;`. Retry 502/429/timeouts with backoff, one city at a time. Useful tags: name, brand, addr:*, opening_hours, phone, website/contact:website. Filter private gyms (access=private, hotel/apartment/school). Attribute © OpenStreetMap contributors (ODbL).

**Used by:** `gym-data-curator`, `build-pipeline-engineer`
