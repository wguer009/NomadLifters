# runPython / runPythonAsync and passing data JS <-> Python

## Running code
```js
pyodide.runPython("print(1 + 2)");                         // sync; returns the LAST expression's value
const v = await pyodide.runPythonAsync("await some_coro()"); // top-level await allowed
// both accept options { globals, locals, filename }; globals default to pyodide.globals
```
Define your Python once at startup (functions, analyzers, stopword set), then call it many times — constructing `SentimentIntensityAnalyzer()` per keystroke is wasteful.

## JS -> Python
- `pyodide.globals.set("user_text", text)` then `pyodide.runPython("analyze(user_text)")`. Safer than string-interpolating user text into Python source (no quoting/injection issues).
- Implicit conversions: string -> `str`, boolean -> `bool`, safe-integer Number -> `int`, other Number -> `float`, `undefined`/`null` -> `None`. Mutable JS objects (arrays/objects) arrive as `JsProxy` — convert with `.to_py()` in Python, or pass JSON strings.
- `pyodide.toPy(obj)` converts a JS object to a Python object explicitly.
- From Python, `import js` exposes the JS global scope (`js.document`, `js.console.log`).

## Python -> JS
- Immutable results (int, float, str, bool, None) are converted automatically; dicts/lists come back as `PyProxy`.
- `proxy.toJs()` converts deeply. **Dicts become `Map` by default** — pass `{ dict_converter: Object.fromEntries }` for plain objects. Tuples/lists -> arrays. Other options: `depth`, `pyproxies` (collect created proxies), `create_pyproxies`.
- "Make sure to destroy PyProxies when you are done with them to avoid memory leaks" -> `proxy.destroy()`.

## Pattern used for the live box (verified with pyodide 0.27.8, nltk 3.8.1)
```js
pyodide.runPython(`
import nltk
from nltk.corpus import stopwords
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from nltk.tokenize import RegexpTokenizer
SIA = SentimentIntensityAnalyzer()
SW = set(stopwords.words("english"))
TOK = RegexpTokenizer(r"[a-z]+")
def analyze(text):
    toks = [t for t in TOK.tokenize(text.lower()) if t not in SW]
    return {"compound": SIA.polarity_scores(text)["compound"],
            "top": nltk.FreqDist(toks).most_common(3)}
`);
const analyze = pyodide.globals.get("analyze");      // PyProxy of a function — keep it
function check(text) {
  const res = analyze(text);                           // returns a PyProxy (dict)
  const out = res.toJs({ dict_converter: Object.fromEntries });
  res.destroy();
  return out;   // { compound: 0.8553, top: [["friendly", 2], ["staff", 1], ["clean", 1]] }
}
```
(Actual output for "Friendly staff, clean showers! Friendly vibe.")
- Errors raise a JS exception wrapping `PythonError` — catch it and show a friendly message, don't break the page.
- Long texts block the main thread; if it becomes noticeable, move Pyodide into a Web Worker and `postMessage` the plain-object result.

## Sources
- https://pyodide.org/en/0.27.7/usage/quickstart.html
- https://pyodide.org/en/0.27.7/usage/api/js-api.html
- https://pyodide.org/en/0.27.7/usage/type-conversions.html
