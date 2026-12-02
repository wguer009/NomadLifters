# OSM tags for gyms: leisure=fitness_centre, opening_hours, website

## leisure=fitness_centre (de facto)
Gym / health club / fitness club: exercise machines and/or fitness or dance classes. Mapped as a node or an area (way) — so query with `nwr`.
Useful companion tags: `name`, `brand`, `operator`, `website`, `phone`, `email`, `opening_hours`, `sport` (fitness, yoga, pilates…), `sauna`, `swimming_pool`, `personal_trainer`, `charge` (price), `payment:*`, `wheelchair`.
Related/confusables:
- `leisure=fitness_station` = outdoor, usually free unstaffed equipment → **exclude** (no day pass).
- `leisure=sports_centre` (+ `sport=fitness`) may also be a gym; `leisure=sports_hall` is a multi-sport hall.
- `sport=gymnastics` is a different sport; gyms use `sport=fitness`.
- `amenity=gym` / `sport=gym` are listed as possible tagging mistakes — you may still see them in the wild.

## opening_hours syntax (parse defensively; keep raw string)
- Days `Mo Tu We Th Fr Sa Su`, ranges `Mo-Fr`; times 24h `HH:MM-HH:MM` with leading zero; past midnight `20:00-26:00`; open end `12:00+`.
- `,` adds intervals/days within a rule (`06:00-12:00,14:00-22:00`, `Mo,We`); `; ` starts a new rule overriding earlier days; `||` fallback rule.
- `24/7`; `PH` public holiday (treated like a weekday), `SH` school holidays; `off` = closed (`PH off`).
- Examples: `Mo-Fr 05:00-23:00; Sa,Su 07:00-20:00`, `Mo-Fr 08:00-12:00,13:00-17:30; Sa 08:00-12:00; PH off`.
- Tools: opening_hours.js (reference implementation, JS — usable in the frontend), opening-hours-py (Python bindings of opening-hours-rs). `pyopening_hours` is reported unmaintained/broken (2024). Validator: openingh.openstreetmap.de.

## website / contact:website
- `website=*` = full official URL **with scheme** (`https://…`); not for general links. `url=*` is for other links.
- `contact:website=*` is a parallel scheme; both exist side by side and the wiki prefers neither ("Many applications are able to use both"). **Read both** (`website` first, then `contact:website`), same for `phone`/`contact:phone`. (Checking both is our inference.)
- Normalize: add `https://` if scheme missing, strip tracking params (`utm_*`, `fbclid`, `gclid`), skip social-only links (`contact:facebook`, etc.) for scraping.

## Sources
- https://wiki.openstreetmap.org/wiki/Tag:leisure=fitness_centre
- https://wiki.openstreetmap.org/wiki/Key:opening_hours
- https://wiki.openstreetmap.org/wiki/Key:website
- https://wiki.openstreetmap.org/wiki/Key:contact
