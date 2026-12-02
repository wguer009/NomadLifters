---
name: static-json-contract
description: The JSON schema between the pipeline and the site.
---

# static-json-contract

`site/data/gyms.json` = list of gyms with: id, name, city, lat, lon, address, website, osm_hours, text_chars, nltk{vibe_words[], key_phrases[], tone{compound,label}, style_tags[]}, spacy{day_pass{price,currency,evidence}|null, prices[{amount,context}], pass_types[], amenities[], hours_text[], is_24h, noun_phrases[], no_day_pass:bool}. `site/data/cities.json` = per city: counts, median day-pass price, top amenities, top vibe words. `pipeline/schema.py` validates it.

**Used by:** `build-pipeline-engineer`, `pyodide-engineer`, `frontend-engineer`, `qa-engineer`
