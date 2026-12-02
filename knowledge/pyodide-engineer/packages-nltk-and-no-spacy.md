# Packages: loadPackage, micropip, NLTK version, and why spaCy is out

## Built-in packages
```js
await pyodide.loadPackage("nltk");                // one package (+ its deps)
await pyodide.loadPackage(["nltk", "micropip"]);  // several
// options: { messageCallback, errorCallback, checkIntegrity: true }
```
`loadPackage` loads "from the Pyodide distribution or Python wheels by URL". `pyodide.loadPackagesFromImports(code)` auto-loads packages a code string imports but "will only download packages included in the Pyodide distribution".

## NLTK in Pyodide 0.27.x — confirmed
- "Packages built in Pyodide" table (0.27.7 docs): `| nltk | 3.8.1 |`, `| regex | 2024.9.11 |`.
- `pyodide-lock.json` for v0.27.0, 0.27.5, 0.27.7 and 0.27.8: `nltk` **3.8.1** (`nltk-3.8.1-py3-none-any.whl`), depends on `regex`, `sqlite3`.
- For comparison, the 0.28/0.29 lock files list nltk **3.9.1** (Python 3.13).
- **Version skew**: our Netlify build uses `nltk==3.9.1`; the browser gets 3.8.1. Differences that matter:
  - Punkt: 3.8.1 `sent_tokenize`/`word_tokenize` load `tokenizers/punkt/<lang>.pickle` (old `punkt` package); 3.9.1 uses `punkt_tab`. Avoid both in shared code: use `RegexpTokenizer`/`wordpunct_tokenize`, or `word_tokenize(text, preserve_line=True)`.
  - VADER, stopwords, FreqDist, BigramCollocationFinder APIs used here are the same in both.
  - Add a pytest that runs the shared analysis function and compares against a few golden outputs so drift is caught.

## micropip (pure-Python wheels from PyPI)
```js
await pyodide.loadPackage("micropip");
const micropip = pyodide.pyimport("micropip");
await micropip.install("snowballstemmer");
```
FAQ: micropip errors "if it cannot find a pure Python wheel" (`*py3-none-any.whl`); packages with "binary extensions (e.g. C, Fortran or Rust)" must be built into the Pyodide distribution. Bumping NLTK via micropip is technically possible (nltk is pure Python) but then its deps must also resolve — prefer the bundled 3.8.1.

## spaCy is not available
- spaCy is **absent** from the 0.27.7 built-in packages list and from the `pyodide-lock.json` of 0.27.x, 0.28 and 0.29 (checked).
- spaCy depends on compiled Cython extensions (and `thinc`, `cymem`, `preshed`, `blis`, ...), so per the FAQ rule it can't come from PyPI via micropip either.
- Consequence: all spaCy output (MONEY/TIME/amenity entities) is computed at **build time** and shipped as static JSON. The live box is NLTK-only; label it that way in the UI.

## Sources
- https://pyodide.org/en/0.27.7/usage/loading-packages.html
- https://pyodide.org/en/0.27.7/usage/packages-in-pyodide.html
- https://pyodide.org/en/0.27.7/usage/faq.html
- https://pyodide.org/en/0.27.7/usage/api/js-api.html
- https://cdn.jsdelivr.net/pyodide/v0.27.0/full/pyodide-lock.json
- https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide-lock.json
- https://cdn.jsdelivr.net/pyodide/v0.27.8/full/pyodide-lock.json
- https://cdn.jsdelivr.net/pyodide/v0.29.0/full/pyodide-lock.json
- https://raw.githubusercontent.com/nltk/nltk/3.8.1/nltk/tokenize/__init__.py
