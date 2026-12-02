# Geolocation for the "near me" sort

```js
navigator.geolocation.getCurrentPosition(success, error?, options?)
// options: { enableHighAccuracy: false (default), timeout: Infinity (default, ms), maximumAge: 0 (default, ms) }
```
- `success(pos)`: `pos.coords.latitude`, `.longitude`, `.accuracy` (metres).
- `error(err)`: `err.code` / `err.message`. Codes (from the Geolocation spec, per MDN's linked GeolocationPositionError): 1 PERMISSION_DENIED, 2 POSITION_UNAVAILABLE, 3 TIMEOUT.
- **Secure context only (HTTPS)** — Netlify is HTTPS; `localhost` also counts as secure for dev. Opening `index.html` via `file://` won't work reliably → use a local server.
- **User must grant permission**; the prompt appears when the method is called (unless already granted/denied). Lifetime of a grant is browser-specific.
- Check state without prompting: `(await navigator.permissions.query({name: "geolocation"})).state` → `"granted" | "denied" | "prompt"`.
- Blocked in cross-origin iframes unless `Permissions-Policy` + `allow="geolocation"`; default allowlist is `self`.
- Baseline widely available since 2015.

## Pattern for Nomad Lifters
```js
nearBtn.addEventListener("click", () => {          // ask only on a user gesture (good practice)
  if (!("geolocation" in navigator)) return showCityPicker("Location not supported");
  status.textContent = "Finding gyms near you…";
  navigator.geolocation.getCurrentPosition(
    ({ coords }) => sortByDistance(coords.latitude, coords.longitude),
    (err) => showCityPicker(err.code === 1 ? "Location permission denied — pick a city instead." : "Couldn't get your location."),
    { enableHighAccuracy: false, timeout: 10000, maximumAge: 300000 }
  );
});
```
- Low accuracy is fine for "which gym is closer"; set a finite `timeout` (default waits forever) and accept a cached fix (`maximumAge`).
- Always keep the city picker as a fallback; never block the page on location. Don't send coordinates anywhere — compute distances client-side.

## Sources
- https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/getCurrentPosition
- https://developer.mozilla.org/en-US/docs/Web/API/Geolocation_API
