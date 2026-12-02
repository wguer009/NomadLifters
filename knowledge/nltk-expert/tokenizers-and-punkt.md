# NLTK tokenizers: which one to use where

Project context: the build (Netlify, `requirements.txt` pins `nltk==3.9.1`) and the browser (Pyodide 0.27.x ships **nltk 3.8.1**) run *different* NLTK versions. The tokenizer choice decides which data files each side needs.

## word_tokenize (Treebank + Punkt)
```python
from nltk.tokenize import word_tokenize, sent_tokenize
word_tokenize(text, language="english", preserve_line=False)
sent_tokenize(text, language="english")
```
- Internally: `sentences = [text] if preserve_line else sent_tokenize(text, language)`, then each sentence goes through `NLTKWordTokenizer` (improved Treebank). Splits contractions (`"don't" -> "do", "n't"`), keeps `$` as its own token (`"$15" -> "$", "15"`).
- **Needs Punkt sentence models** unless `preserve_line=True`.
  - NLTK **3.9+** (build): loads via `PunktTokenizer(language)` (cached with `functools.lru_cache`); the missing-model message tells you to run `nltk.download('punkt_tab')`. Resource = `tokenizers/punkt_tab/<language>/` (plain-text params, no pickle).
  - NLTK **3.8.1** (Pyodide 0.27.x): `sent_tokenize` does `load(f"tokenizers/punkt/{language}.pickle")` -> needs the old **`punkt`** package.
  - NLTK 3.9 release note: "Avoid need for pickled models, resolves security vulnerability CVE-2024-39705."
- `word_tokenize(text, preserve_line=True)` skips Punkt entirely — useful in the browser or when text is already one line/snippet. Caveat (checked in Pyodide/NLTK 3.8.1): only the *final* period is split, so `"Don't stop. Go!"` -> `['Do', "n't", 'stop.', 'Go', '!']`.

## wordpunct_tokenize (regex, no data needed)
```python
from nltk.tokenize import wordpunct_tokenize
wordpunct_tokenize("Day pass $15, open 5am-11pm!")
# ['Day', 'pass', '$', '15', ',', 'open', '5am', '-', '11pm', '!']
```
Docs: "a simpler, regular-expression based tokenizer, which splits text on whitespace and punctuation". Pattern is `\w+|[^\w\s]+`. Splits contractions badly (`don't -> don, ', t`) but needs **no downloaded data**, identical in 3.8.1 and 3.9.x — the safest choice for code shared between build and Pyodide.

## RegexpTokenizer (your own pattern)
```python
from nltk.tokenize import RegexpTokenizer
# __init__(pattern, gaps=False, discard_empty=True, flags=re.UNICODE | re.MULTILINE | re.DOTALL)
tok = RegexpTokenizer(r"\$\d+(?:\.\d{2})?|\d{1,2}(?::\d{2})?\s?(?:am|pm)|[a-z]+(?:'[a-z]+)?")
tok.tokenize("day pass $15.00, open 5 am to 11pm. we're 24/7")
# ['day', 'pass', '$15.00', 'open', '5 am', 'to', '11pm', "we're"]
# prices/times stay single tokens; note "24/7" is dropped -> add a pattern if you need it
```
- `gaps=True` means the pattern matches the *separators* (e.g. `WhitespaceTokenizer` is `RegexpTokenizer(r"\s+", gaps=True)`).
- Good for "vibe word" counting: `RegexpTokenizer(r"[a-z]+")` on lowercased text gives alphabetic tokens only, no punctuation filtering step needed.

## Recommendation for Nomad Lifters
| Use | Tokenizer | Data needed |
|---|---|---|
| Vibe words / FreqDist / collocations (build + browser) | `RegexpTokenizer(r"[a-z]+(?:'[a-z]+)?")` on `text.lower()` | none |
| VADER per sentence (build) | `sent_tokenize` | `punkt_tab` (3.9.1) |
| VADER per sentence (browser, 3.8.1) | regex split on `[.!?]\s+` or ship `punkt` | none / `punkt` |

Keep one shared `tokenize()` helper so build output and the live box agree.

## Sources
- https://www.nltk.org/api/nltk.tokenize.html
- https://www.nltk.org/api/nltk.tokenize.punkt.html
- https://www.nltk.org/news.html
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/tokenize/__init__.py
- https://raw.githubusercontent.com/nltk/nltk/3.8.1/nltk/tokenize/__init__.py
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/tokenize/regexp.py
- https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide-lock.json
