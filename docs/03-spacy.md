# 03 — What spaCy does best for Nomad Lifters

spaCy is an industrial NLP library with trained pipelines. We use `en_core_web_sm` (tagger, parser, lemmatizer, NER) at build time.

| spaCy tool | Use in this app |
|---|---|
| Named entities `MONEY`, `CARDINAL` | Candidate prices ("$20", "25 dollars"). |
| `TIME`, `DATE` | Opening hours when OpenStreetMap has none ("5 am", "Monday through Friday"). |
| `ORG`, `GPE`, `FAC` | Gym brands and places mentioned. |
| `EntityRuler` (added `before="ner"`) | Custom labels: `PASS_TYPE` (day pass, drop-in, guest pass, week pass, punch card), `AMENITY` (sauna, cold plunge, squat rack, showers, towels…), `HOURS_24` ("24/7", "24 hours"). |
| Sentences + dependency parse | Link a price to a pass type: a MONEY entity in the same sentence as, or syntactically attached to, a `PASS_TYPE` entity becomes the day-pass price. Detect negation (`neg` dependency: "we do **not** offer day passes"). |
| `noun_chunks` | Distinctive equipment/feature phrases ("competition bench", "Olympic platforms"). |
| Lemmas | Normalize "showers/shower", "classes/class" for amenity matching. |

**Why spaCy and not regex for prices:** text mixes many prices (memberships, smoothies, personal training, enrollment fees). The entity + sentence + dependency context is what lets us pick the *day-pass* one and skip "$49.99/month".

**Limits we expect:** `en_core_web_sm` misses some prices written as words, and can tag phone numbers as CARDINAL; JS-rendered sites give little text. These are measured by the NLP evaluator.

Sources: https://spacy.io/usage/linguistic-features · https://spacy.io/usage/rule-based-matching#entityruler · https://spacy.io/models/en
