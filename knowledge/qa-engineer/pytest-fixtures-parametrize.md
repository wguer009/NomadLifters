# Fixtures and parametrize

## Fixtures
```python
@pytest.fixture(scope="session")          # function (default) | class | module | package | session
def nlp():
    import spacy
    return spacy.load("en_core_web_sm")   # load once per run — slow to load

@pytest.fixture
def sample_text():
    return "Day pass $15. Open 5am-11pm. Towels and showers included."

def test_money_entity(nlp, sample_text):  # request by argument name
    assert "$15" in [e.text for e in nlp(sample_text).ents if e.label_ == "MONEY"]
```
- A fixture runs once per test even if requested several times (cached within the test); fixtures can request other fixtures.
- Teardown: `yield` value, cleanup after the yield (runs in reverse setup order). If the fixture errors before `yield`, its teardown doesn't run. Alternative: `request.addfinalizer(fn)`.
- Share via `conftest.py` (visible to all tests in that directory). Override by redefining same name in a deeper conftest/module.
- `autouse=True` applies to all tests in scope; `@pytest.mark.usefixtures("name")` without an argument.
- Parametrized fixture: `@pytest.fixture(params=[...], ids=[...])` + `request.param`.

## parametrize
```python
@pytest.mark.parametrize("text,expected", [
    ("Day pass $20", 20.0),
    ("Drop-in fee: $25 per class", 25.0),
    pytest.param("Smoothies $8", None, marks=pytest.mark.xfail(reason="price vs non-pass money")),
])
def test_day_pass_price(text, expected):
    assert extract_day_pass_price(text) == expected
```
- argnames as comma string + list of tuples; IDs auto-generated from values (`test_x[Day pass $20-20.0]`).
- `pytest.param(..., marks=...)` marks single cases (xfail/skip).
- Stacked decorators → cartesian product.
- Values aren't copied — don't mutate list/dict params.
- Dynamic params: `pytest_generate_tests(metafunc)` + `metafunc.parametrize(...)`.

## Sources
- https://docs.pytest.org/en/stable/how-to/fixtures.html
- https://docs.pytest.org/en/stable/how-to/parametrize.html
