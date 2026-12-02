# Haversine distance (gym ↔ user)

a = sin²(Δφ/2) + cos φ1 · cos φ2 · sin²(Δλ/2)
c = 2 · atan2(√a, √(1−a))
d = R · c        φ = latitude, λ = longitude, **in radians**; R = 6371 km (mean Earth radius)

```js
const R_KM = 6371, toRad = (deg) => deg * Math.PI / 180;
export function haversineKm(lat1, lon1, lat2, lon2) {
  const dPhi = toRad(lat2 - lat1), dLam = toRad(lon2 - lon1);
  const a = Math.sin(dPhi / 2) ** 2 +
            Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLam / 2) ** 2;
  return 2 * R_KM * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}
const toMiles = (km) => km * 0.621371;
```
(Adapted from Chris Veness's MIT-licensed implementation; degrees→radians via ·π/180.)

- Spherical model error typically ≤ 0.3% (up to ~0.55% crossing the equator) — irrelevant for "nearest gym". Vincenty is ~1 mm accurate if ever needed.
- US travelers expect **miles**; show "2.4 mi" with one decimal, and label it straight-line distance, not driving distance.
- Gym coordinates come from OSM: `lat/lon` for nodes, `center` for ways — the build should flatten both to `lat`,`lon`.
- Sanity test: Miami (25.7617,-80.1918) ↔ Orlando (28.5384,-81.3789) ≈ 330.3 km with the code above (computed locally; city-centre coords are approximate, so use a loose bound like 320–340 km).

## Sources
- https://www.movable-type.co.uk/scripts/latlong.html
