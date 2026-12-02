# Simple browser smoke test for the static site

Goal: after a build, prove the page loads, data JSON is fetched, cards render, labels appear, and no console errors — not full E2E.

## Level 0 (no browser, fast, runs in CI/Netlify)
- `python -m http.server 8000 --bind 127.0.0.1 --directory site` (dev only — docs warn http.server is not for production).
- pytest + `urllib.request` checks: `/` returns 200 and contains expected `<title>`; each `/data/<city>.json` returns 200 and parses; every `src`/`href` to local files exists in `site/`.

## Level 1 (real browser): pytest-playwright
```
pip install pytest-playwright && playwright install chromium   # install steps are in Playwright's getting-started guide
```
```python
from playwright.sync_api import Page
def test_miami_cards_render(page: Page):
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.goto("/")                      # resolved against --base-url
    page.get_by_role("button", name="Miami").click()     # adapt selector to real UI
    page.wait_for_selector(".gym-card")
    assert page.locator(".gym-card").count() > 0
    assert page.get_by_text("spaCy").first.is_visible()
    assert not errors
```
Run: `pytest tests/smoke --base-url http://127.0.0.1:8000` (`--headed` to watch, `--browser firefox|webkit`). The `page` fixture is a fresh page per test. `--base-url` comes from the bundled pytest-base-url plugin.
- Geolocation in tests: Playwright browser contexts can grant geolocation and set a fake position (check Playwright docs for `geolocation`/`permissions` context options) so "near me" is testable without a real GPS.
- Pyodide box is slow to boot (downloads WASM) — give it a long timeout and keep it as a separate, optional test.
- Also do a 2-minute manual check on the Netlify deploy preview on a phone.

## Sources
- https://playwright.dev/python/docs/test-runners
- https://docs.python.org/3/library/http.server.html
- https://docs.pytest.org/en/stable/getting-started.html
