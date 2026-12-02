# netlify.toml (file-based configuration)

- Lives in the **repo root** (or base/package dir for monorepos). **Settings in netlify.toml override the Netlify UI.**
- `[build]` keys: `base` (where deps install + command runs; default repo root), `command` (runs in **Bash**), `publish` (folder deployed, relative to base), `environment`, `processing`. Per the doc, `ignore` is a top-level attribute and functions go in their own `[functions]` section.

## Nomad Lifters config
```toml
[build]
  command = "python scripts/build_data.py"
  publish = "site"

[build.environment]
  PYTHON_VERSION = "3.12"

[context.deploy-preview]
  command = "python scripts/build_data.py --fast"   # optional per-context override

[[headers]]
  for = "/data/*"
  [headers.values]
    Cache-Control = "public, max-age=0, must-revalidate"
    Access-Control-Allow-Origin = "*"
```
- Contexts: `production`, `deploy-preview`, `branch-deploy`, `dev`, or a branch name (`[context.staging]`); more specific overrides less specific.
- `[[headers]]` and `[[redirects]]` are **global**, not per-context.
- Redirect shape: `[[redirects]] from="/old" to="/new" status=301`; SPA fallback `from="/*" to="/index.html" status=200` (we don't need it for a multi-page static site).
- Don't put secrets in netlify.toml. `key = "$VAR"` does **not** interpolate.
- Some vars must be set in the UI because the toml is read after clone: `NETLIFY_BUILD_DEBUG` (extra log output), `GIT_LFS_ENABLED`.
- Don't name the build command literally `build`.

## Sources
- https://docs.netlify.com/configure-builds/file-based-configuration/
- https://docs.netlify.com/configure-builds/overview/
- https://docs.netlify.com/configure-builds/environment-variables/
- https://docs.netlify.com/configure-builds/troubleshooting-tips/
