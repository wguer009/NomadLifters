# EntityRuler for amenities, pass types and hours

## Patterns
Dicts with `"label"`, `"pattern"`, optional `"id"`:
1. **Phrase pattern** (string): `{"label": "AMENITY", "pattern": "sauna"}`
2. **Token pattern** (list of dicts, one dict = one token): `{"label": "PASS_TYPE", "pattern": [{"LOWER": "day"}, {"LOWER": "pass"}]}`
With `"id"`, the matched span's `ent_id_` is set — lets "steam room" and "steam rooms" map to one amenity key.

## Add before "ner"
```python
import spacy
nlp = spacy.load("en_core_web_sm")
ruler = nlp.add_pipe("entity_ruler", before="ner",
                     config={"phrase_matcher_attr": "LOWER"})   # case-insensitive phrase patterns
ruler.add_patterns([
    {"label": "AMENITY", "pattern": "sauna", "id": "sauna"},
    {"label": "AMENITY", "pattern": "free weights", "id": "free_weights"},
    {"label": "AMENITY", "pattern": "pool", "id": "pool"},
    {"label": "PASS_TYPE", "id": "day_pass",
     "pattern": [{"LOWER": {"IN": ["day", "week", "weekly"]}}, {"LOWER": {"IN": ["pass", "passes"]}}]},
    {"label": "PASS_TYPE", "id": "drop_in",
     "pattern": [{"LOWER": "drop"}, {"ORTH": "-", "OP": "?"}, {"LOWER": "in"}]},
    {"label": "HOURS", "pattern": [{"TEXT": "24/7"}]},
])
doc = nlp(text)
[(e.text, e.label_, e.ent_id_) for e in doc.ents]
```
Verified output (spaCy 3.8.7): `('Day passes','PASS_TYPE','day_pass')`, `('sauna','AMENITY','sauna')`, `('free weights','AMENITY','free_weights')`, `('Drop-in','PASS_TYPE','drop_in')` (previously mis-tagged PERSON), `('24/7','HOURS','')` (previously CARDINAL), while NER still adds `15` MONEY, `11pm` TIME, etc.

## Placement rules (docs)
- **Before `ner`**: "the entity recognizer will respect the existing entity spans and adjust its predictions around it." <- our default.
- **After `ner`**: ruler only adds spans that don't overlap model entities — unless `config={"overwrite_ents": True}`.
- Overlaps among ruler matches: longest match wins; ties -> earliest.

## Config (defaults)
`phrase_matcher_attr=None` (exact text; set `"LOWER"` for case-insensitive phrase patterns — token patterns choose their own attrs), `validate=False` (set True while developing to catch bad keys), `overwrite_ents=False`, `ent_id_sep="||"`, `scorer=spacy.scorer.get_ner_prf`. `ruler.labels`, `ruler.ent_ids`, `ruler.patterns` for inspection.

## Patterns file (keep amenities editable by non-coders)
```json
{"label": "AMENITY", "pattern": "sauna", "id": "sauna"}
{"label": "AMENITY", "pattern": [{"LOWER": "steam"}, {"LOWER": {"IN": ["room", "rooms"]}}], "id": "steam_room"}
```
```python
ruler = nlp.add_pipe("entity_ruler", before="ner", config={"phrase_matcher_attr": "LOWER"})
ruler.from_disk("nlp/patterns/amenities.jsonl")     # JSONL, one pattern per line
ruler.to_disk("nlp/patterns/amenities.jsonl")
```
Use `nlp.make_doc(...)`/tokenizer output to design token patterns: e.g. "Drop-in" is 3 tokens, "5am-11pm" is 1 token, "$15" is 2.

## Sources
- https://spacy.io/usage/rule-based-matching
- https://raw.githubusercontent.com/explosion/spaCy/master/website/docs/usage/rule-based-matching.mdx
- https://spacy.io/api/entityruler
- https://raw.githubusercontent.com/explosion/spaCy/master/website/docs/api/entityruler.mdx
