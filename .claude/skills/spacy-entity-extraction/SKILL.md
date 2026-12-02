---
name: spacy-entity-extraction
description: Extract prices, hours and places with spaCy NER.
---

# spacy-entity-extraction

`nlp = spacy.load('en_core_web_sm')`; use `nlp.pipe(texts, batch_size=…)`. Entities: MONEY (prices), CARDINAL (bare numbers near '$' or 'dollars'), TIME/DATE (hours), ORG/GPE/FAC. Link a MONEY entity to a PASS_TYPE entity when they share a sentence (closest wins); skip prices next to month/monthly/mo/year/annual/enrollment/fee; detect negation via a `neg` dependency on the governing verb.

**Used by:** `spacy-expert`, `build-pipeline-engineer`, `nlp-evaluator`
