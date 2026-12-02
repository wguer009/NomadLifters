# nltk.download and NLTK_DATA (build time + repo)

## Resources this project needs
| Resource id | Path inside nltk_data | Used by |
|---|---|---|
| `stopwords` | `corpora/stopwords.zip` | FreqDist, collocations |
| `vader_lexicon` | `sentiment/vader_lexicon.zip` | VADER |
| `punkt_tab` | `tokenizers/punkt_tab/` | `sent_tokenize` / `word_tokenize` on NLTK >= 3.9 (build) |
| `punkt` | `tokenizers/punkt/` (pickles) | only NLTK 3.8.1 (Pyodide 0.27.x) if you call `sent_tokenize` there |

The repo already commits `nltk_data/corpora/stopwords.zip` and `nltk_data/sentiment/vader_lexicon.zip`.

## nltk.download
```python
import nltk
nltk.download("punkt_tab", download_dir="nltk_data", quiet=True)
```
Signature (3.9.x source): `download(info_or_id=None, download_dir=None, quiet=False, force=False, prefix="[nltk_data] ", halt_on_error=True, raise_on_error=False, ...)`. Returns True/False; set `raise_on_error=True` in CI so a failed download breaks the build loudly.

Command line (docs):
```bash
python -m nltk.downloader all                                     # everything
sudo python -m nltk.downloader -d /usr/local/share/nltk_data all  # central install
python -m nltk.downloader -d ./nltk_data stopwords vader_lexicon punkt_tab
```
Docs: if you use `-d` to a custom location, "you must set NLTK_DATA" (or add the path in code).

## Where NLTK looks (nltk.data.path)
Order, from `nltk/data.py`: entries of `$NLTK_DATA` (split on `os.pathsep`), then `~/nltk_data`, then `sys.prefix/nltk_data`, `sys.prefix/share/nltk_data`, `sys.prefix/lib/nltk_data`, then `/usr/share/nltk_data`, `/usr/local/share/nltk_data`, `/usr/lib/nltk_data`, `/usr/local/lib/nltk_data` (Windows: `%APPDATA%`, `C:\nltk_data`, ...).

Project rule: don't rely on the home dir on Netlify. Either
```toml
# netlify.toml
[build.environment]
  NLTK_DATA = "/opt/build/repo/nltk_data"   # Netlify checkout path - confirm in the build log
```
or, more portable, in code before first use:
```python
import nltk, pathlib
nltk.data.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "nltk_data"))
```
Prefer committing the small zips (offline, deterministic builds) over downloading in every build. Check with `nltk.data.find("sentiment/vader_lexicon.zip")` — it raises `LookupError` with a download hint if missing.

## Sources
- https://www.nltk.org/data.html
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/downloader.py
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/data.py
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/tokenize/__init__.py
