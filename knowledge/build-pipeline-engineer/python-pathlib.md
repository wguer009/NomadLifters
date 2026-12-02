# `pathlib` basics for the build script

```python
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent   # repo root from scripts/build_data.py
SNAPSHOT = ROOT / "data" / "snapshot"
OUT = ROOT / "site" / "data"
OUT.mkdir(parents=True, exist_ok=True)           # like mkdir -p
for f in sorted(SNAPSHOT.glob("*.json")):        # glob order is arbitrary → sort for determinism
    city = f.stem                                 # "miami" from miami.json
    text = f.read_text(encoding="utf-8")
    (OUT / f"{city}.json").write_text(..., encoding="utf-8")
```
- `/` joins paths; an absolute right-hand side replaces the left.
- `resolve()` makes absolute, follows symlinks, removes `..` — use it with `__file__` so the script works no matter where Netlify's cwd is.
- Parts: `.parent`, `.name` (`grail.tar.gz`), `.stem` (`grail.tar`), `.suffix` (`.gz`), `.suffixes`.
- `.exists()`, `.is_file()`, `.is_dir()` return False (no exception) for missing/inaccessible paths.
- `mkdir(parents=True, exist_ok=True)` still raises `FileExistsError` if a *file* sits at that path.
- `glob("*.json")` one level; `rglob("*.json")` recursive; `iterdir()` children — all arbitrary order, so `sorted()`.
- `relative_to(base)` is pure string logic (ValueError if not under base) — handy for printing short paths in logs.
- `with_suffix(".json")` swaps the last suffix.
- **Always pass `encoding="utf-8"`** to `read_text`/`write_text`; otherwise the platform default is used and Mac vs Netlify Linux can differ.
- Netlify's filesystem is case-sensitive: `Miami.json` ≠ `miami.json` (see Netlify troubleshooting).

## Sources
- https://docs.python.org/3/library/pathlib.html
- https://docs.netlify.com/configure-builds/troubleshooting-tips/
