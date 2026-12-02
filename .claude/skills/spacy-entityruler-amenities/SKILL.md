---
name: spacy-entityruler-amenities
description: Custom EntityRuler for pass types and amenities.
---

# spacy-entityruler-amenities

`ruler = nlp.add_pipe('entity_ruler', before='ner')`; patterns use `{'LOWER': …}` or `{'LEMMA': …}` token patterns so plurals match. Labels: PASS_TYPE (day pass, drop-in, guest pass, week pass, day rate, punch card, class pack), AMENITY (canonical names in `nlp/common.py`), HOURS_24 ('24/7', '24 hours', 'open 24'). Keep the canonical amenity list in one place.

**Used by:** `spacy-expert`, `nlp-evaluator`
