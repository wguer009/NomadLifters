---
name: pyodide-nltk-runtime
description: Run NLTK in the browser with Pyodide.
---

# pyodide-nltk-runtime

Load `pyodide.js` from jsDelivr (pinned version), `await pyodide.loadPackage('nltk')`, fetch `nltk_data/sentiment/vader_lexicon.zip` and the stopwords zip from the site and write them into the Pyodide FS under `/home/pyodide/nltk_data/...`, set `NLTK_DATA`, then run `py/nltk_part.py (live_analyze)`. Load lazily on first use and show progress text. spaCy is not available in Pyodide.

**Used by:** `pyodide-engineer`, `frontend-engineer`, `netlify-engineer`
