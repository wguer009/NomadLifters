# 05 — Netlify: what it can and can't run, and our architecture

## Findings
| Question | Answer |
|---|---|
| Can Netlify run Python? | **Only during the build.** The build image installs `requirements.txt` automatically and honors `PYTHON_VERSION`. The build command can run any Python script. |
| Can Netlify Functions run Python? | **No.** Netlify Functions support JavaScript/TypeScript and Go. So spaCy can't run on request. |
| Can the browser run Python? | **Yes, with Pyodide** (CPython compiled to WebAssembly). Pure-Python packages work; **NLTK is in Pyodide's package list**. **spaCy is not** (compiled extensions, large models). |
| Do we need a database or API key? | No. Everything is static files. |

## Architecture
```
 scripts/collect_osm.py + collect_pages.py   (run occasionally, by the data curator)
        │  committed snapshot → data/raw/gyms.json + data/raw/pages/*.txt
        ▼
 Netlify build:  pip install -r requirements.txt  (nltk, spacy, en_core_web_sm)
                 python pipeline/build.py
                   ├─ nlp/nltk_part.py  → vibe words, key phrases, tone, style tags
                   └─ nlp/spacy_part.py → day-pass price, pass types, hours, amenities, noun phrases
                 → site/data/gyms.json, site/data/cities.json, site/nltk_data/ (for the browser)
        ▼
 Netlify CDN serves site/ (static HTML/CSS/JS)
        ▼
 Browser: city picker + "near me" (Geolocation API) + gym cards
          "Check any gym" box → Pyodide loads NLTK → VADER + vibe words live
```

## netlify.toml (summary)
`[build] command = "python pipeline/build.py"`, `publish = "site"`, `[build.environment] PYTHON_VERSION = "3.12"`, `NLTK_DATA` pointing at the committed `nltk_data/` so the build never downloads at deploy time.

Sources: https://docs.netlify.com/configure-builds/file-based-configuration/ · https://docs.netlify.com/configure-builds/manage-dependencies/#python · https://docs.netlify.com/functions/overview/ · https://pyodide.org/en/stable/usage/packages-in-pyodide.html
