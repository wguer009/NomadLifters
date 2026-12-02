# Virtual filesystem + getting NLTK data into the browser

## The FS (Emscripten, via pyodide.FS)
- "The default file system used in Pyodide is MEMFS, which is a virtual in-memory file system. The data stored in MEMFS will be lost when the page is reloaded."
- Persistence options exist (`pyodide.FS.mount(pyodide.FS.filesystems.IDBFS, {}, mountDir)`, `pyodide.mountNativeFS()` experimental) — not needed here; just re-fetch the small zips (browser HTTP cache handles it).
- Working dir is `/home/pyodide`, `sys.prefix` is `/` (observed in 0.27.8).

```js
pyodide.FS.mkdirTree("/nltk_data/sentiment");
pyodide.FS.writeFile("/hello.txt", data, { encoding: "utf8" });   // docs example
let text = pyodide.FS.readFile("/hello.txt", { encoding: "utf8" });
```

## nltk.download does NOT work in Pyodide
Observed (pyodide 0.27.8 in Node): `nltk.download("punkt")` prints `Error loading punkt: <urlopen error unknown url type: https>` and returns `False`. So: **self-host the data** next to the site (the repo already has `nltk_data/corpora/stopwords.zip` and `nltk_data/sentiment/vader_lexicon.zip`; publish copies under e.g. `site/nltk_data/`) and write them into the FS.

## Recipe (verified end-to-end with pyodide 0.27.8 + repo zips)
```js
async function installNltkData(pyodide) {
  const files = {
    "/nltk_data/corpora/stopwords.zip":      "/nltk_data/corpora/stopwords.zip",
    "/nltk_data/sentiment/vader_lexicon.zip": "/nltk_data/sentiment/vader_lexicon.zip",
  };
  pyodide.FS.mkdirTree("/nltk_data/corpora");
  pyodide.FS.mkdirTree("/nltk_data/sentiment");
  await Promise.all(Object.entries(files).map(async ([fsPath, url]) => {
    const buf = new Uint8Array(await (await fetch(url)).arrayBuffer());
    pyodide.FS.writeFile(fsPath, buf);          // keep as .zip — NLTK reads inside zips
  }));
  pyodide.runPython(`import nltk; nltk.data.path.insert(0, "/nltk_data")`);
}
```
- Keep the zips zipped: VADER's default `lexicon_file` is `sentiment/vader_lexicon.zip/vader_lexicon/vader_lexicon.txt`, and the stopwords corpus loader finds `corpora/stopwords.zip`.
- `nltk.data.path.insert(0, "/nltk_data")` (or write into a default path like `/home/pyodide/nltk_data`) — must run before the first `stopwords.words(...)` / `SentimentIntensityAnalyzer()`.
- Alternative: `pyodide.unpackArchive(buffer, format, { extractDir })` to unpack a single bundle (e.g. one `nltk_data.zip` with both resources) — "Unpack an archive into a target directory"; `extractDir` defaults to the working directory.
- If you ever need Punkt in the browser, NLTK 3.8.1 wants `tokenizers/punkt/english.pickle` (the old `punkt` package, not `punkt_tab`). Simpler to avoid it.

## Sources
- https://pyodide.org/en/0.27.7/usage/file-system.html
- https://pyodide.org/en/0.27.7/usage/api/js-api.html
- https://pyodide.org/en/0.27.7/usage/faq.html
- https://www.nltk.org/api/nltk.sentiment.vader.html
- https://raw.githubusercontent.com/nltk/nltk/3.8.1/nltk/tokenize/__init__.py
