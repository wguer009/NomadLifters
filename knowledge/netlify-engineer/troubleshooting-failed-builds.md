# Reading deploy logs and fixing failed builds

**Deploy log** = record of everything in the build + deploy, including errors (Deploys → pick the deploy). Public repos default to *public* logs; can switch to private. Set `NETLIFY_BUILD_DEBUG=true` **in the UI** for extra output. The UI has "Why did it fail?" (free AI diagnosis).

## Triage order
1. **Build locally first** with the same command and Python version.
2. **Version mismatch** is the leading cause → compare local `pip freeze` vs log; pin in requirements.txt; set `PYTHON_VERSION`.
3. **command not found** → toolchain/dep file missing or not in the base directory (requirements.txt must be in base dir).
4. **Case sensitivity**: Netlify FS is case-sensitive, macOS usually isn't. Fix renames with `git mv`.
5. **Stale cache** → Deploys → "Retry without cache" / clear cache and deploy.
6. **Page not found after deploy** → wrong `publish` directory.
7. **Exit status 128** → Netlify lost repo access; relink repo, check duplicate webhooks, admin rights.
8. Files > 10 MB may fail upload. Redirect/header rules that fail to process are listed near the end of the log but don't fail the build.
9. Enqueued builds: system/team/context queue — cancel older builds.
10. Core Starter plan + org-owned private GitHub repo → builds fail (upgrade, manual deploy, or make public/personal).

## Python-specific checklist (our own, not from the page)
- `ModuleNotFoundError` → package missing from requirements.txt or wrong Python.
- `OSError: [E050] Can't find model 'en_core_web_sm'` → model not installed in build.
- NLTK `LookupError: Resource ... not found` → nltk data not downloaded / path not set.
- Script must exit non-zero on failure so Netlify marks the deploy failed rather than publishing bad JSON.

## Sources
- https://docs.netlify.com/configure-builds/troubleshooting-tips/
- https://docs.netlify.com/configure-builds/overview/
- https://docs.netlify.com/configure-builds/environment-variables/
