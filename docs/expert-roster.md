# Nomad Lifters — Expert Roster (the agent team)

**Project lead:** the student (William). **Decision:** everything runs on Netlify with no outside servers. NLTK and spaCy run over a committed snapshot of gym data **at Netlify build time** and write static JSON. NLTK also runs **live in the browser through Pyodide** for the "Check any gym" box. Because there is no server, there are no backend, database or DevOps roles.

| # | Agent (file) | One-line job |
|---|---|---|
| 1 | `orchestrator` | Runs the team: splits the work, launches experts in parallel when their inputs are ready, merges results, owns the final push to `main`. |
| 2 | `meta-agent` | Designs and improves the other agents: writes/edits agent and skill files, checks every agent reads its knowledge folder, keeps `docs/agent-brains.md` current. |
| 3 | `travel-fitness-researcher` | Owns the use case: who nomad lifters are, what they need from a gym day pass, what "good" output looks like. |
| 4 | `gym-data-curator` | Collects the gym snapshot: OpenStreetMap (Overpass) listings for Miami, Orlando and Daytona Beach, plus polite, robots.txt-respecting text from each gym's own website. |
| 5 | `nltk-expert` | **Required.** Tokenizing, stopwords, FreqDist "vibe words", bigram collocations (key phrases), VADER sentiment, keyword-based gym-style tags. |
| 6 | `spacy-expert` | **Required.** `en_core_web_sm` pipeline, MONEY/TIME/DATE entities for day-pass price and hours, an EntityRuler for amenities and pass types, noun-chunk extraction. |
| 7 | `build-pipeline-engineer` | Runs NLTK + spaCy over the snapshot during the Netlify build and writes `site/data/*.json` against a fixed schema. |
| 8 | `pyodide-engineer` | Makes NLTK run live in the browser (Pyodide + VADER lexicon + stopwords) for the "Check any gym" box. |
| 9 | `frontend-engineer` | Builds the static web app: city picker, "near me" sort, gym cards, Resources page; labels every result NLTK, spaCy or both. |
| 10 | `data-viz-designer` | Designs the charts and badges: price chips, amenity icons, vibe-word clouds, city comparison. Mobile-first for travelers. |
| 11 | `netlify-engineer` | Writes `netlify.toml` (Python version, build command, publish folder) and fixes failed deploys from the log. |
| 12 | `qa-engineer` | Writes and runs tests (pytest for the NLP + pipeline, a browser smoke test for the site). |
| 13 | `nlp-evaluator` | Measures extraction quality honestly against a hand-labeled sample (price, hours, amenities) and records the errors in `reports/`. |

## Shared skills (who uses what)

| Skill (`.claude/skills/<name>/SKILL.md`) | Used by |
|---|---|
| `read-knowledge-first` | every agent |
| `team-handoff` | orchestrator, meta-agent, every expert |
| `agent-authoring` | meta-agent, orchestrator |
| `traveler-needs` | travel-fitness-researcher, frontend-engineer, data-viz-designer, nlp-evaluator |
| `osm-overpass-gyms` | gym-data-curator, build-pipeline-engineer |
| `polite-web-scraping` | gym-data-curator |
| `nltk-text-pipeline` | nltk-expert, pyodide-engineer, build-pipeline-engineer |
| `vader-sentiment` | nltk-expert, pyodide-engineer, nlp-evaluator |
| `nltk-collocations` | nltk-expert, nlp-evaluator |
| `spacy-entity-extraction` | spacy-expert, build-pipeline-engineer, nlp-evaluator |
| `spacy-entityruler-amenities` | spacy-expert, nlp-evaluator |
| `static-json-contract` | build-pipeline-engineer, frontend-engineer, pyodide-engineer, qa-engineer |
| `pyodide-nltk-runtime` | pyodide-engineer, frontend-engineer, netlify-engineer |
| `netlify-static-deploy` | netlify-engineer, build-pipeline-engineer, orchestrator |
| `accessible-mobile-ui` | frontend-engineer, data-viz-designer |
| `nlp-evaluation` | nlp-evaluator, qa-engineer, nltk-expert, spacy-expert |
| `python-testing` | qa-engineer, build-pipeline-engineer, nltk-expert, spacy-expert |

## Why these roles (and not others)
- **No backend/database engineer:** Netlify serves static files; all heavy NLP happens once per deploy, so there is nothing to host or store at runtime.
- **A Pyodide engineer is worth hiring:** spaCy can't run in the browser, but NLTK can, so this one role is what makes the live box possible without a server.
- **A data curator is essential here** (more than in a review analyzer): the hard part of Nomad Lifters is getting real gym text legally and politely.
- **An evaluator separate from QA:** QA checks the code runs; the evaluator checks the *NLP is right* (e.g. "$15" really is a day-pass price, not a smoothie).
