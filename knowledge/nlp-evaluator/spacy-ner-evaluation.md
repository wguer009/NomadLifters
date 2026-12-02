# Evaluating spaCy NER (Scorer, ents_p / ents_r / ents_f)

## API
```python
import spacy
from spacy.training import Example
from spacy.scorer import Scorer

nlp = spacy.load("en_core_web_sm")      # + entity_ruler if evaluating the full pipeline
gold = [("Day pass is $15 and we open at 6am.", [(13, 15, "MONEY"), (31, 34, "TIME")])]
examples = [Example.from_dict(nlp(text), {"entities": ents}) for text, ents in gold]

scores = Scorer.score_spans(examples, "ents")
scores["ents_p"], scores["ents_r"], scores["ents_f"], scores["ents_per_type"]
# or, letting spaCy run the pipeline on example.reference text itself:
nlp.evaluate(examples)   # dict incl. ents_p, ents_r, ents_f, ents_per_type, token_acc, ...
```
- `Example.from_dict(predicted_doc, {"entities": [(start_char, end_char, label), ...]})` (or BILUO tag list). Offsets must align to token boundaries, otherwise spaCy warns **W030 "Some entities could not be aligned"** and *ignores* them — check with `spacy.training.offsets_to_biluo_tags(nlp.make_doc(text), entities)`.
- `Scorer.score_spans(examples, attr, *, getter=getattr, has_annotation=None, labeled=True, allow_overlap=False)` returns `{attr}_p`, `{attr}_r`, `{attr}_f`, `{attr}_per_type`. `labeled=False` -> span boundaries only, label ignored.
- The NER/EntityRuler default scorer is `spacy.scorer.get_ner_prf` — "micro-PRF and per-entity PRF scores".
- `Scorer(nlp)` / `scorer.score(examples)` gives all component scores; `per_component=True` (v3.6+) keys them by component.

## Matching is exact (verified)
Gold `(12, 15, "MONEY")` = "$15" vs prediction "15" (13–15): MONEY P=R=F=0 even though the number is right; with "6am" correct overall `ents_f = 0.5`. Gold `(13, 15, "MONEY")` -> 1.0. So:
- Decide a labeling guideline first ("$ is outside MONEY" matches en_core_web_sm behaviour; "20 dollars" includes the unit).
- Report spaCy span F1 **and** the downstream field metric (normalised price per gym, see precision-recall-f1.md). The latter is what travelers feel; span F1 punishes harmless boundary differences.
- Use `ents_per_type` to show MONEY/TIME/AMENITY/PASS_TYPE separately; overall micro F1 hides a bad rare label.

## Reference point
en_core_web_sm 3.8.0's own reported scores: ENTS_P 84.30 / ENTS_R 84.36 / ENTS_F 84.33 — on OntoNotes-style news/web text. Expect lower on short, list-like gym pages; don't quote 84 as our accuracy.

## Sources
- https://spacy.io/api/scorer
- https://raw.githubusercontent.com/explosion/spaCy/master/website/docs/api/scorer.mdx
- https://raw.githubusercontent.com/explosion/spaCy/master/website/docs/api/example.mdx
- https://raw.githubusercontent.com/explosion/spaCy/master/website/docs/api/data-formats.mdx
- https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0
