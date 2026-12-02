# Loading the build's JSON with fetch()

```js
async function loadCity(city) {
  const res = await fetch(`data/${city}.json`);   // relative → resolved against the page URL
  if (!res.ok) throw new Error(`HTTP ${res.status} loading ${city}`);
  return res.json();                                // async; throws if body isn't valid JSON
}
try { render(await loadCity("miami")); }
catch (e) { showError("Couldn't load gyms. Try again."); console.error(e); }
```
- **fetch does not reject on 404/500** — check `response.ok` (status 200–299) yourself. It rejects only on network failure.
- `response.json()` rejects on invalid JSON (e.g. a stray `NaN` from Python — build must use `allow_nan=False`).
- A body can be read once; `response.clone()` to read twice.
- Relative URLs resolve against the document URL; be careful with pages in subfolders (`/resources/`) — use `/data/miami.json` (root-relative) if pages are nested.
- `file://` pages: MDN's fetch guide doesn't cover it; in practice browsers block fetch from file URLs → test with `python -m http.server --directory site 8000`.
- Cache data per city in a `Map` so switching cities doesn't refetch.

## Sources
- https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch
- https://docs.python.org/3/library/http.server.html
