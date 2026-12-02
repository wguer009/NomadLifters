# Python `json` for writing `site/data/*.json`

```python
json.dump(obj, fp, *, skipkeys=False, ensure_ascii=True, check_circular=True,
          allow_nan=True, cls=None, indent=None, separators=None,
          default=None, sort_keys=False)
json.load(fp, *, object_hook=None, parse_float=None, parse_int=None,
          parse_constant=None, object_pairs_hook=None)
```
(`dumps`/`loads` = string versions. All optional args are keyword-only.)

## Settings for this project
```python
from pathlib import Path
import json
def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")
```
- `allow_nan=False` — Python emits `NaN`/`Infinity` by default, which is **not valid JSON** and breaks `JSON.parse`/`response.json()` in the browser. With False it raises `ValueError` so the build fails loudly. Convert missing prices to `None` → `null`.
- `ensure_ascii=False` + `encoding="utf-8"` keeps "Café" readable; RFC requires UTF-8/16/32 and UTF-8 is recommended. `dumps` adds no BOM; `loads` rejects input starting with a BOM.
- `sort_keys=True` + `indent=2` → deterministic, diff-friendly output (reproducible builds). For the smallest file use `separators=(",", ":")` and no indent.
- Type mapping: dict→object, list/tuple→array, str→string, int/float→number, True/False→true/false, None→null. **Sets, datetimes, numpy types are not serializable** → convert first or pass `default=` (must return serializable value or raise `TypeError`).
- Non-str dict keys (int, float, bool, None) are turned into strings → `loads(dumps(x)) != x`. Use string keys.
- Never call `dump` twice on the same file — the result is not valid JSON (JSON is not framed). For many records, build one list.

## Reading the snapshot
```python
try:
    data = json.loads(Path("data/snapshot/miami.json").read_text(encoding="utf-8"))
except json.JSONDecodeError as e:   # subclass of ValueError
    raise SystemExit(f"bad snapshot: {e.msg} line {e.lineno} col {e.colno}")
```

## Quick validation from the shell
`python -m json.tool site/data/gyms.json > /dev/null` (or `python -m json` on 3.14+). Flags: `--sort-keys`, `--no-ensure-ascii`, `--compact`, `--json-lines`.

## Sources
- https://docs.python.org/3/library/json.html
