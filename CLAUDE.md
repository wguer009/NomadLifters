# CLAUDE.md — Nomad Lifters agent team

**Project:** Nomad Lifters, a static web app on Netlify that helps travelers find gyms they can walk into today in **Miami, Orlando and Daytona Beach**: hours, amenities and the **day-pass price**. NLP final project for CAI2300C (Intro to NLP, Dr. Ernesto Lee), built with an AI agent team.

## Hard rules
- Everything runs on Netlify: **Python only at build time** (`python pipeline/build.py`), **NLTK in the browser via Pyodide**, no servers, no databases, no API keys.
- **NLTK and spaCy must each power a clearly labeled part of the app.** Every result in the UI carries a badge: NLTK, spaCy, NLTK + spaCy, or OpenStreetMap.
- Never invent data. If the text doesn't say it: "not listed — call ahead".
- Every agent reads `knowledge/<agent-name>/` before answering (skill: `read-knowledge-first`).

## The team (`.claude/agents/`)
| Agent | Name | Owns |
|---|---|---|
| orchestrator | Atlas | Runs the team, parallel hand-offs, final push to main |
| meta-agent | Forge | Agents, skills, `docs/agent-brains.md`, this file |
| travel-fitness-researcher | Scout | Use case and acceptance criteria |
| gym-data-curator | Ledger | `scripts/collect_*.py`, `data/raw/`, `data/eval/` |
| nltk-expert | Lex | `nlp/nltk_part.py` (also runs in the browser) |
| spacy-expert | Spacey Stacey | `nlp/spacy_part.py` |
| build-pipeline-engineer | Piper | `pipeline/` → `site/data/*.json` |
| pyodide-engineer | Wasm | `site/live.js` |
| frontend-engineer | Pixel | `site/*.html`, `app.js`, `styles.css` |
| data-viz-designer | Hue | Charts, badges, visual design |
| netlify-engineer | Nets | `netlify.toml`, failed deploys |
| qa-engineer | Rex | `tests/` |
| nlp-evaluator | Judge | `reports/evaluation.md` vs `data/eval/labels.json` |

Names, models and personalities: `docs/agent-brains.md`. Roles and shared skills: `docs/expert-roster.md`. Research: `docs/`.

## Layout
```
docs/            research (use case, NLTK, spaCy, data, Netlify architecture), roster, agent brains
.claude/agents/  13 subagents      .claude/skills/  17 shared skills      knowledge/<agent>/  reference notes with sources
scripts/         data collection (OSM Overpass + polite website text)   data/raw/  committed snapshot   data/eval/  hand labels
nlp/             common.py (shared vocab), nltk_part.py, spacy_part.py
pipeline/        build.py (Netlify build step), schema.py, evaluate.py
site/            static app (index, resources, app.js, live.js, styles.css); site/data, site/py, site/nltk_data are generated
tests/           pytest            reports/  evaluation results
nltk_data/       vendored NLTK resources (stopwords, vader_lexicon) so builds never download
```

## Commands
```bash
uv venv -p 3.12 .venv && uv pip install -p .venv -r requirements-dev.txt
NLTK_DATA=$PWD/nltk_data .venv/bin/python pipeline/build.py      # full build
.venv/bin/python -m pytest -q                                      # tests
.venv/bin/python pipeline/evaluate.py                              # NLP quality report
cd site && python3 -m http.server 8000                             # preview
```
