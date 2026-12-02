# Doc.ents, Span, noun_chunks, dependency parse

## Entities
```python
doc = nlp("Day pass is $15 and we open at 6am.")
[(e.text, e.start_char, e.end_char, e.label_) for e in doc.ents]
# [('15', 13, 15, 'MONEY'), ('6am', 31, 34, 'TIME')]
```
- `doc.ents` is a tuple of `Span`. Span has `.text`, `.label_` (str) / `.label` (hash), `.start`/`.end` (**token** indices), `.start_char`/`.end_char` (character offsets), `.sent`, `.root`, `.ent_id_` (pattern id from EntityRuler).
- Token level: `token.ent_iob_` in `{"B","I","O"}`, `token.ent_type_` ("" if none).
- Context window: `doc[max(ent.start-3, 0): ent.end+3].text` — e.g. check "pass"/"drop-in" near a MONEY span to tell a day-pass price from a smoothie price.

## Setting / fixing entities manually
You can't write `token.ent_type`. Build a `Span` (token indices) and use `doc.set_ents`:
```python
from spacy.tokens import Span
span = Span(doc, 0, 1, label="ORG")
doc.set_ents([span], default="unmodified")   # keep other ents
# or: doc.ents = list(doc.ents) + [span]     # must not overlap
span = doc.char_span(12, 15, label="MONEY", alignment_mode="expand")  # from char offsets; returns None if misaligned (default mode "strict")
```

## Noun chunks (needs the parser)
```python
for chunk in doc.noun_chunks:
    print(chunk.text, chunk.root.text, chunk.root.dep_, chunk.root.head.text)
```
"Base noun phrases" — flat, noun-headed. On gym text they give amenity candidates: `'a sauna'`, `'free weights'`, `'a pool'`, `'Drop-in rate'`, `"Gold's Gym Miami Beach"`. Strip leading determiners (`chunk[1:]` if `chunk[0].pos_ == "DET"`) and lowercase `chunk.root.lemma_` for counting. Noise to filter: pronouns ("We"), lone dates ("Friday"), prices.

## Dependency parse
```python
for token in doc:
    print(token.text, token.dep_, token.head.text, token.head.pos_, [c.text for c in token.children])
```
- Every token has exactly one `head`; the root has `token.head == token` (`dep_ == "ROOT"`).
- `token.children`, `token.lefts`, `token.rights`, `token.n_lefts`, `token.subtree` (contiguous for English).
- `doc.has_annotation("DEP")` tells you if a parse exists.
- Useful pattern: find the noun a price attaches to — walk `ent.root.head` up until a NOUN (e.g. `15 -> pass`). Observed: in "Day passes are $15 and a week pass is $45" the parser attached `15` to `pass` (nmod), i.e. parses of list-like marketing copy are noisy; prefer token-window rules and use the parse only as a tie-breaker.

## Sources
- https://spacy.io/usage/linguistic-features
- https://raw.githubusercontent.com/explosion/spaCy/master/website/docs/usage/linguistic-features.mdx
- https://spacy.io/api/entityruler
- https://raw.githubusercontent.com/explosion/spaCy/master/website/docs/api/doc.mdx
