# Stopwords + FreqDist ("vibe words")

## Stopwords corpus
```python
from nltk.corpus import stopwords          # resource: corpora/stopwords(.zip)
sw = set(stopwords.words("english"))       # list -> make it a set for O(1) lookups
```
- Official NLTK book pattern (ch. 2): `content = [w for w in text if w.lower() not in stopwords]`.
- Checked against this repo's `nltk_data/corpora/stopwords.zip` with NLTK 3.9.1: **198** English words. It **contains `not`, `no`** (and other negations), so do *not* strip stopwords before VADER — negation matters there. Strip them only for FreqDist / collocations.
- Add domain stopwords for gym pages, otherwise every gym's top words are the same: e.g. `{"gym", "fitness", "club", "membership", "member", "members", "us", "day", "pass", "miami", "orlando", "daytona", "beach", "florida", "fl", "com", "www", "click", "call", "contact"}`. Keep this list in one shared module (build and Pyodide both import it).

## FreqDist
`nltk.FreqDist` subclasses `collections.Counter` ("Bases: Counter").

| Method | Meaning |
|---|---|
| `most_common(n=None)` | top-n `(sample, count)` pairs, descending |
| `N()` | total outcomes (token count) |
| `B()` | distinct samples with count > 0 |
| `freq(sample)` | count / N, in [0, 1] |
| `hapaxes()` | samples seen exactly once |
| `update(...)` | like Counter.update, invalidates cached N |
| `plot(...)`, `tabulate(...)` | need matplotlib / print table (don't use at build time) |

## Project recipe (verified with NLTK 3.9.1)
```python
import nltk
from nltk import FreqDist
from nltk.corpus import stopwords
from nltk.tokenize import RegexpTokenizer

nltk.data.path.insert(0, "nltk_data")          # repo-local data, see data-paths.md
SW = set(stopwords.words("english")) | GYM_STOPWORDS
TOK = RegexpTokenizer(r"[a-z]+")

def vibe_words(text: str, n: int = 8) -> list[tuple[str, int]]:
    toks = [t for t in TOK.tokenize(text.lower()) if t not in SW and len(t) > 2]
    return FreqDist(toks).most_common(n)
```
Sample output on a short review blob: `[('friendly', 3), ('staff', 3), ('clean', 2), ('locker', 2), ('rooms', 2)]`, `N()=27`, `B()=16`.

Tips
- Gym sites are short; raw counts of 1–2 are noise. Require `count >= 2` or normalise with `freq()` before showing a word cloud.
- For cross-gym comparison, prefer words frequent in *this* gym but rare across the city (simple ratio vs. a city-wide FreqDist) — otherwise "equipment", "classes" dominate everywhere.
- JSON-serialise as `[{"word": w, "count": c} for w, c in fd.most_common(n)]` (tuples become lists anyway).

## Sources
- https://www.nltk.org/book/ch02.html
- https://www.nltk.org/api/nltk.probability.FreqDist.html
- https://www.nltk.org/data.html
