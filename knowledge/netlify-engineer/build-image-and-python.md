# Build image, Python version, dependencies

| Item | Fact |
|---|---|
| Image | Ubuntu 24.04 (Noble Numbat) |
| Python default | "3.x" (not pinned — **always pin**) |
| Python available | any official Python version |
| Set Python via | `PYTHON_VERSION` env var, `runtime.txt` (e.g. `3.12`, no trailing newline), or `Pipfile`; runtime.txt beats Pipfile |
| pip / Pipenv | built in, match installed Python |
| Node default | 24 (`.nvmrc` > `.node-version` > `NODE_VERSION` > UI) |

## Python dependency install
- `requirements.txt` in base dir → `pip install` runs automatically before the build command.
- `Pipfile` → `pipenv install` (commit `Pipfile.lock`). If both exist, **requirements.txt wins**. Poetry: not documented on the page.
- Deps cached after first build; changed dep files re-run install, but cached packages may persist if they still satisfy constraints → "Retry without cache" when in doubt.

## Practical notes for spaCy/NLTK
- Pin exact versions (`spacy==X.Y.Z`, `nltk==X.Y.Z`) and the same Python minor locally and on Netlify.
- `en_core_web_sm` is a separate model package; install it in the build (download command or pinned wheel URL in requirements.txt).
- Build env sets `CI=true`; irrelevant for Python but some JS tools fail on warnings (`CI='' cmd`, never `CI=false`).

## Sources
- https://docs.netlify.com/configure-builds/available-software-at-build-time/
- https://docs.netlify.com/configure-builds/manage-dependencies/
- https://docs.netlify.com/configure-builds/troubleshooting-tips/
