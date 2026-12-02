# Nomad Lifters 🏋️‍♂️✈️

**Find a gym you can walk into today: hours, amenities and the day-pass price, for Miami, Orlando and Daytona Beach.**

Built for travelers, remote workers and vacationers who train but won't sign a membership for a few days. An NLP final project for CAI2300C Introduction to NLP (Miami Dade College, Dr. Ernesto Lee). The whole app was built by a team of 13 AI agents in Claude Code.

- **Live app:** _add your Netlify URL here after deploying_
- **Guide followed:** [NLP final exam: an NLTK + spaCy app, built by your own AI agent team](https://claude.ai/artifact/K55JqCeSxXULMmzki6yv73)

## What the NLP does

| In the app | Library | How |
|---|---|---|
| Day-pass price, pass types (day / drop-in / guest / week), "no day passes" | **spaCy** | `en_core_web_sm` MONEY entities + an **EntityRuler** for pass types, linked within the sentence, with negation detection |
| Amenities (showers, squat racks, sauna, pool…), 24/7, hours text | **spaCy** | EntityRuler (AMENITY, HOURS_24) + TIME/DATE entities |
| Distinctive features ("olympic platforms") | **spaCy** | noun chunks |
| Vibe words, key phrases | **NLTK** | tokenizing, stopwords, `FreqDist`, bigram collocations |
| Website tone | **NLTK** | VADER (with a small gym-domain lexicon patch) |
| Gym style (powerlifting, CrossFit, boutique…) | **NLTK** | keyword scoring over tokens |
| **"Check any gym" live box** | **NLTK in your browser** | Pyodide (Python on WebAssembly); nothing is sent anywhere |
| Locations, OSM hours, "near me" | OpenStreetMap + JavaScript | not NLP, labeled as such |

Quality is measured against 30 hand-labeled gyms: see [reports/evaluation.md](reports/evaluation.md).

## Architecture (everything runs on Netlify)
Netlify runs Python **only at build time**, and Netlify Functions don't support Python, so:
1. `scripts/collect_osm.py` + `scripts/collect_pages.py` (run occasionally) collect gyms from OpenStreetMap and polite, robots.txt-respecting text from each gym's own website → committed snapshot in `data/raw/`.
2. On every deploy Netlify runs `python pipeline/build.py`: spaCy + NLTK process the snapshot → `site/data/gyms.json`, `site/data/cities.json`.
3. The static site in `site/` is served from Netlify's CDN; the live box loads NLTK in the browser with Pyodide.

Details: [docs/05-netlify-architecture.md](docs/05-netlify-architecture.md).

## The agent team
13 agents in [`.claude/agents/`](.claude/agents) (including **Lex, the NLTK expert** and **Spacey Stacey, the spaCy expert**), 17 shared skills in [`.claude/skills/`](.claude/skills), and a [`knowledge/`](knowledge) folder per agent with notes from the official docs. Roster: [docs/expert-roster.md](docs/expert-roster.md) · Names, models, personalities: [docs/agent-brains.md](docs/agent-brains.md) · Team rules: [CLAUDE.md](CLAUDE.md).

## Run it locally
```bash
uv venv -p 3.12 .venv && uv pip install -p .venv -r requirements-dev.txt
export NLTK_DATA=$PWD/nltk_data
.venv/bin/python pipeline/build.py        # NLTK + spaCy → site/data
.venv/bin/python -m pytest -q             # tests
.venv/bin/python pipeline/evaluate.py     # quality report → reports/
cd site && python3 -m http.server 8000    # open http://localhost:8000
```

## Deploy on Netlify
1. app.netlify.com → **Add new project → Import an existing project → GitHub** → pick `NomadLifters`.
2. Name the project (this becomes the URL). **Don't change the build settings**: Netlify reads `netlify.toml` (`python pipeline/build.py`, publish `site`, Python 3.12).
3. **Deploy.** Every push to `main` redeploys automatically. If a deploy fails, copy the error from the deploy log and give it to the `netlify-engineer` agent.

## Data and credits
Gym listings © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL). Page text comes from each gym's own public website, collected with robots.txt respected (for example, Planet Fitness disallows crawlers, so it has no text). Prices and hours can change: always call ahead.
