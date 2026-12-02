---
name: nlp-evaluation
description: Measure NLP quality honestly.
---

# nlp-evaluation

Compare predictions with `data/eval/labels.json`. Price: exact match within $1 = correct; report precision (of prices we showed, how many right) and recall (of labeled prices, how many found). Amenities: micro precision/recall/F1. Write `reports/evaluation.md` with numbers, 5+ concrete error examples, and the fix tried.

**Used by:** `nltk-expert`, `spacy-expert`, `qa-engineer`, `nlp-evaluator`
