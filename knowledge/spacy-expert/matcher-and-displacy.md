# Matcher basics (+ PhraseMatcher, displaCy)

## Token Matcher
```python
from spacy.matcher import Matcher
matcher = Matcher(nlp.vocab)                    # must share the docs' vocab
matcher.add("PRICE", [
    [{"ORTH": "$"}, {"LIKE_NUM": True}],                             # $15, $45.50
    [{"LIKE_NUM": True}, {"LOWER": {"IN": ["dollars", "usd", "bucks"]}}],  # 20 dollars
])
doc = nlp("Day pass $15, weekly $45.50 or 20 dollars drop-in.")
for match_id, start, end in matcher(doc):
    print(nlp.vocab.strings[match_id], doc[start:end].text)
# PRICE $15 / PRICE $45.50 / PRICE 20 dollars   (verified)
```
- Returns `(match_id, start, end)` token indices; `match_id` is a hash -> `nlp.vocab.strings[match_id]`.
- Each dict = one token. Useful keys: `ORTH`/`TEXT`, `LOWER`, `LEMMA`, `POS`, `SHAPE` (e.g. `"dddd"`), `LENGTH`, `IS_DIGIT`, `IS_PUNCT`, `LIKE_NUM`, `IS_STOP`, `ENT_TYPE`, and set predicates `{"IN": [...]}`, `{"NOT_IN": [...]}`, `{"REGEX": "..."}`.
- `OP` quantifiers: `!` (0 times), `?` (0–1), `+` (1+), `*` (0+), `{n}`, `{n,m}`, `{n,}`, `{,m}`.
- To turn matches into spans: `Span(doc, start, end, label="PRICE")`, then `spacy.util.filter_spans(spans)` to drop overlaps.

## PhraseMatcher (big term lists)
```python
from spacy.matcher import PhraseMatcher
pm = PhraseMatcher(nlp.vocab, attr="LOWER")          # case-insensitive
pm.add("AMENITY", [nlp.make_doc(t) for t in AMENITY_TERMS])   # make_doc = tokenizer only, fast
```
(This is what the EntityRuler uses internally for string patterns.)

## displaCy (debugging only — not shipped to the site)
```python
from spacy import displacy
html = displacy.render(doc, style="ent", page=True,
                       options={"ents": ["MONEY", "TIME", "AMENITY", "PASS_TYPE"],
                                "colors": {"AMENITY": "#9fe2bf"}})
open("reports/ents_preview.html", "w", encoding="utf-8").write(html)
svg = displacy.render(doc, style="dep")   # dependency arcs as SVG
# displacy.serve(doc, style="ent")        # local web server; pass jupyter=False/True to force mode
```
`page=True` wraps markup as a full HTML page. Handy for the evaluator to eyeball errors.

## Sources
- https://spacy.io/usage/rule-based-matching
- https://raw.githubusercontent.com/explosion/spaCy/master/website/docs/usage/rule-based-matching.mdx
- https://spacy.io/usage/visualizers
- https://raw.githubusercontent.com/explosion/spaCy/master/website/docs/usage/visualizers.mdx
