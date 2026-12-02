---
name: nltk-text-pipeline
description: Tokenize and clean gym text with NLTK.
---

# nltk-text-pipeline

Use `nltk.tokenize.wordpunct_tokenize` (no punkt download needed, works in Pyodide) and lowercase alphabetic tokens. Remove `stopwords.words('english')` plus the domain list in `nlp/common.py`. Use `FreqDist(tokens).most_common(n)` for vibe words. Keep functions pure-Python so `site/py/nltk_part.py (live_analyze)` can reuse them.

**Used by:** `nltk-expert`, `build-pipeline-engineer`, `pyodide-engineer`
