---
name: python-testing
description: Write and run pytest tests.
---

# python-testing

Tests in `tests/`, run with `.venv/bin/python -m pytest -q`. Use small inline example texts with known answers (e.g. 'Day pass $15. Membership $39.99/month.' → day pass 15). Parametrize edge cases: negation, multiple prices, '24/7', no text.

**Used by:** `nltk-expert`, `spacy-expert`, `build-pipeline-engineer`, `qa-engineer`
