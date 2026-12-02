# en_core_web_sm pipeline (build time only)

Project pins (`requirements.txt`): `spacy==3.8.7` + `en_core_web_sm-3.8.0` wheel from GitHub releases. Model 3.8.0 declares compatibility `spacy >=3.8.0,<3.9.0` — keep both in the 3.8 line together.

## What's inside en_core_web_sm 3.8.0 (release page)
- Components: `tok2vec, tagger, parser, senter, attribute_ruler, lemmatizer, ner` (`senter` is shipped but **disabled**; `nlp.pipe_names` -> `['tok2vec','tagger','parser','attribute_ruler','lemmatizer','ner']`).
- 18 NER labels (OntoNotes): `CARDINAL, DATE, EVENT, FAC, GPE, LANGUAGE, LAW, LOC, MONEY, NORP, ORDINAL, ORG, PERCENT, PERSON, PRODUCT, QUANTITY, TIME, WORK_OF_ART`.
- Reported NER accuracy: ENTS_P 84.30, ENTS_R 84.36, ENTS_F 84.33 (on its own OntoNotes-style eval, *not* gym web text). Size ~12 MB. Genre: web text (blogs, news, comments).
- `spacy.explain("MONEY")` -> "Monetary values, including unit"; `spacy.explain("CARDINAL")` -> "Numerals that do not fall under another type".

Labels we care about: **MONEY** (day-pass price), **TIME** (hours), **DATE** (days of week, "weekends"), **CARDINAL** (stray numbers — often mislabeled prices/hours), **ORG** (gym/brand names), **GPE** (city names).

## Loading & speed
```python
import spacy
nlp = spacy.load("en_core_web_sm")                      # whole pipeline
nlp = spacy.load("en_core_web_sm", exclude=["lemmatizer"])  # skip what you don't need
docs = list(nlp.pipe(texts, batch_size=64))             # stream many gym pages; nlp.pipe returns a generator
```
- `disable=[...]` loads but switches off components (can re-enable); `exclude=[...]` doesn't load them.
- Keep `parser` if you use `doc.noun_chunks` (they need the dependency parse) and `tagger`/`attribute_ruler` for POS.
- `nlp.pipe(..., n_process=2)` multiprocessing exists but is rarely worth it for a few hundred pages on Netlify.

## Observed behaviour on gym text (spaCy 3.8.7 + sm 3.8.0, checked locally)
Input: "Day passes are $15 and a week pass is $45. We are open Monday through Friday 5am to 11pm and weekends 7 AM - 8 PM. Gold's Gym Miami Beach offers a sauna, free weights and a pool. Drop-in rate: 20 dollars. Open 24/7."
| Span | Label | Note |
|---|---|---|
| `15`, `45` | MONEY | **the `$` is NOT inside the entity** — read `doc[ent.start-1]` to recover the currency |
| `20 dollars` | MONEY | unit included here |
| `Monday` | DATE | "through Friday" missed |
| `11pm` | TIME | **"5am" missed** — range only half captured |
| `7 AM - 8 PM` | TIME | full range captured |
| `Gold's` | ORG | "Gym Miami Beach" split off |
| `Miami Beach` | GPE | |
| `Drop` | PERSON | wrong — fix with EntityRuler |
| `24/7` | CARDINAL | should be hours — fix with EntityRuler |
Tokenizer: `"5am-11pm"` stays **one token**, `"$15"` -> `"$", "15"`, `"Drop-in"` -> `"Drop", "-", "in"`. Always check `[t.text for t in nlp.make_doc(s)]` before writing patterns.

Takeaway: use NER MONEY/TIME as candidates, then confirm with rules (EntityRuler/Matcher) and context words ("day pass", "drop-in", "open", "hours").

## Sources
- https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0
- https://huggingface.co/spacy/en_core_web_sm
- https://spacy.io/models/en
- https://raw.githubusercontent.com/explosion/spaCy/master/website/docs/usage/processing-pipelines.mdx
- https://spacy.io/usage/linguistic-features
