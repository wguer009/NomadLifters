# Loading Pyodide from the jsDelivr CDN

## Pick a version and pin it
- Latest 0.27.x on npm/jsDelivr: **0.27.8** (0.27.0–0.27.8 exist; newer lines 0.28.x / 0.29.x also exist). 0.27.x = **Python 3.12.7**, ABI `2024_0`.
- The official quickstart (0.27.7 docs) uses: `https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js`. Same layout for any version: `https://cdn.jsdelivr.net/pyodide/v<VERSION>/full/`.
- Pin one exact version in one constant; `pyodide.js`, `indexURL` and every package wheel must come from the **same** version folder.

## Minimal page (classic script)
```html
<script src="https://cdn.jsdelivr.net/pyodide/v0.27.8/full/pyodide.js"></script>
<script>
  const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.27.8/full/";
  let pyodideReady = (async () => {
    const pyodide = await loadPyodide({ indexURL: PYODIDE_URL });   // global from pyodide.js
    await pyodide.loadPackage("nltk");          // pulls deps regex + sqlite3 automatically
    return pyodide;
  })();
  // later: const pyodide = await pyodideReady;
</script>
```
ES module alternative: `import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v0.27.8/full/pyodide.mjs";`

## loadPyodide options (JS API docs)
| option | meaning |
|---|---|
| `indexURL` | "The URL from which Pyodide will load the main Pyodide runtime and packages." |
| `packages` | "A list of packages to load as Pyodide is initializing." — e.g. `packages: ["nltk"]` saves one round trip |
| `fullStdLib` | "Load the full Python standard library." (leave false; smaller download) |
| `stdout` / `stderr` | override output callbacks, e.g. `stdout: (s) => console.log("[py]", s)` |
| `lockFileURL` | URL of `pyodide-lock.json` (package index) |

## UX notes for the "Check any gym" box
- First load downloads the runtime (`pyodide.asm.wasm`, stdlib zip) + nltk/regex/sqlite3 wheels — several MB. Start loading lazily on first focus of the box (or `requestIdleCallback`), show a "Loading NLTK in your browser…" state, keep the precomputed build-time results visible meanwhile.
- `pyodide.version` returns the runtime version string — show it on the Resources page.
- Verified (Node, pyodide npm 0.27.8): `loadPackage("nltk")` logs "Loaded nltk, regex, sqlite3". In Node, don't pass a CDN `indexURL` (it tries to import it as a file); in the browser the CDN `indexURL` is the documented path.

## Sources
- https://pyodide.org/en/0.27.7/usage/quickstart.html
- https://pyodide.org/en/0.27.7/usage/api/js-api.html
- https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide-lock.json
- https://cdn.jsdelivr.net/pyodide/v0.27.8/full/pyodide-lock.json
- https://registry.npmjs.org/pyodide (version list, read via `npm view pyodide versions`)
