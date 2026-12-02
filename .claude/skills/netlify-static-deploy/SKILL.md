---
name: netlify-static-deploy
description: Deploy the static site on Netlify.
---

# netlify-static-deploy

`netlify.toml`: `[build] command = "python pipeline/build.py"`, `publish = "site"`; `[build.environment] PYTHON_VERSION = "3.12"`, `NLTK_DATA = "/opt/build/repo/nltk_data"`. requirements.txt at the repo root is installed automatically. Commit nltk_data so the build never downloads. On failure: read the deploy log top-down, fix, push to main (auto-redeploys).

**Used by:** `orchestrator`, `build-pipeline-engineer`, `netlify-engineer`
