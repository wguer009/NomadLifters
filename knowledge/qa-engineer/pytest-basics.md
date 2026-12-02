# pytest basics

- Install in a venv: `pip install -U pytest` (check `pytest --version`).
- Discovery: files `test_*.py` or `*_test.py`; functions `test_*`; classes `Test*` (no `__init__`, no subclassing needed).
- Plain `assert` — pytest shows intermediate values on failure.
- Exceptions: `with pytest.raises(ValueError): ...`
- Floats: `assert score == pytest.approx(0.6249, abs=1e-3)` (VADER compound scores!).
- `pytest -q` = quiet; `pytest tests/test_build.py::test_schema -q` runs one test.
- `tmp_path` fixture: unique temp dir per test (a `pathlib.Path`).

## Starter tests for Nomad Lifters
```python
# tests/test_build_output.py
import json
from pathlib import Path
import pytest

DATA = Path(__file__).resolve().parent.parent / "site" / "data"
CITIES = ["miami", "orlando", "daytona-beach"]  # match real filenames

@pytest.mark.parametrize("city", CITIES)
def test_city_json_is_valid(city):
    raw = (DATA / f"{city}.json").read_text(encoding="utf-8")
    assert "NaN" not in raw            # browser JSON.parse rejects NaN
    data = json.loads(raw)
    assert data["gyms"], "no gyms"
    for g in data["gyms"]:
        assert -90 <= g["lat"] <= 90 and -180 <= g["lon"] <= 180
        assert g.get("source_label") in {"NLTK", "spaCy", "both"}

def test_build_script_writes_json(tmp_path):
    # run the pipeline on a tiny fixture snapshot into tmp_path, then assert files exist
    ...
```
(Field names above are placeholders — use the static-json-contract schema.)

## Sources
- https://docs.pytest.org/en/stable/getting-started.html
- https://docs.pytest.org/en/stable/how-to/parametrize.html
