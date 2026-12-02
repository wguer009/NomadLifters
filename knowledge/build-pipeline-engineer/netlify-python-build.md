# Running the NLP pipeline in the Netlify build

## How Netlify sets up Python
- Build image: **Ubuntu 24.04 (Noble)**. Python default is "3.x"; any official Python version can be requested. pip and Pipenv are available.
- Choose the version with **`PYTHON_VERSION`** env var, or `runtime.txt` (just `3.12`, no trailing newline) in the base directory, or a `Pipfile`. If both `runtime.txt` and `Pipfile` exist, `runtime.txt` wins. (`.python-version` is not documented — don't rely on it.)
- **`requirements.txt` in the base directory → Netlify runs `pip install` automatically** before the build command. If both requirements.txt and Pipfile exist, requirements.txt is used.
- Dependencies are cached after the first build; if something stale breaks, use "Retry without cache" / clear cache and deploy.

## Our setup
`netlify.toml`:
```toml
[build]
  command = "python -m spacy download en_core_web_sm && python scripts/build_data.py"
  publish = "site"

[build.environment]
  PYTHON_VERSION = "3.12"
```
(Alternative to the download step: pin the model wheel URL inside `requirements.txt` so pip installs it with everything else.) Pin versions in `requirements.txt` (`nltk==…`, `spacy==…`) — mismatched versions are the leading cause of failed builds.

## NLTK data at build time
NLTK corpora (stopwords, vader_lexicon, punkt) are not pip packages; download them in the build script into a project folder and point NLTK at it, e.g. `nltk.download("vader_lexicon", download_dir=str(ROOT/".nltk_data"))` then `nltk.data.path.append(...)`. (NLTK API from general knowledge — check knowledge/nltk-expert.)

## Build-time env vars you can read
`NETLIFY=true`, `CONTEXT` (production/deploy-preview/branch-deploy/dev), `COMMIT_REF`, `BUILD_ID`, `DEPLOY_URL`, `URL`. Example: write `COMMIT_REF` and a timestamp into `site/data/meta.json`. Netlify builds do **not** read `.env` files; env values are not available to the deployed static site except what you write into files.

## Script rules
- Exit non-zero on any error (`raise SystemExit(1)`) so a bad deploy never publishes half-written JSON.
- Only files in the publish directory (`site/`) are deployed. Files > 10 MB may fail to upload.
- Run the exact build command locally first (same Python version).

## Sources
- https://docs.netlify.com/configure-builds/manage-dependencies/
- https://docs.netlify.com/configure-builds/available-software-at-build-time/
- https://docs.netlify.com/configure-builds/file-based-configuration/
- https://docs.netlify.com/configure-builds/environment-variables/
- https://docs.netlify.com/configure-builds/troubleshooting-tips/
