# Custom headers on Netlify

Two ways (both global, cannot be scoped to deploy contexts by themselves):

**`_headers`** file in the publish directory (`site/_headers`):
```
/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
/data/*
  Cache-Control: public, max-age=0, must-revalidate
```
**netlify.toml**:
```toml
[[headers]]
  for = "/*"
  [headers.values]
    X-Frame-Options = "DENY"
```
- Paths: `*` wildcard anywhere in a segment; `:placeholder` at start of a segment; not both in one segment.
- Multi-value: repeat the header line (`_headers`) or a `'''` multiline string (toml); they collapse to one comma-joined header.
- Header names case-insensitive; `#` comments.
- Ignored/overridden by Netlify: `Content-Length`, `Content-Encoding`, `Date`, `Location`, `Server`, `Set-Cookie`, `Transfer-Encoding`, etc.
- Headers apply only to files from Netlify's store (not proxies/functions).
- Per-context workaround: copy a different `_headers` file in the context's build command.

## Relevant for Nomad Lifters (our judgement)
- Geolocation needs HTTPS (Netlify serves HTTPS) and is allowed by default for same-origin; **don't** send `Permissions-Policy: geolocation=()` or "near me" breaks.
- Pyodide loads WASM/packages from a CDN — if you add a `Content-Security-Policy`, allow that CDN origin, `'wasm-unsafe-eval'`, and `connect-src` for package fetches, or the "Check any gym" box fails. Test CSP on a deploy preview first.
- Short cache on `/data/*.json` so a new build's data shows immediately.

## Sources
- https://docs.netlify.com/routing/headers/
- https://docs.netlify.com/configure-builds/file-based-configuration/
- https://developer.mozilla.org/en-US/docs/Web/API/Geolocation_API
