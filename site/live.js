/* Nomad Lifters — "Check any gym" live box.
 *
 * Runs NLTK in the browser with Pyodide (CPython compiled to WebAssembly).
 * spaCy cannot run in the browser, so the full extraction happens at build time
 * (see docs/05-netlify-architecture.md); this box only runs the NLTK part.
 *
 * Pyodide version: v0.28.3 (released Sept 2025).
 *   Verified 2026-12-02 by fetching
 *   https://cdn.jsdelivr.net/pyodide/v0.28.3/full/pyodide-lock.json :
 *   it lists "nltk" 3.9.1 (depends: regex, sqlite3) on Python 3.13.
 *   Chosen because its nltk (3.9.1) matches the build-time pin in
 *   requirements.txt, so the browser and the build score text the same way,
 *   and it has been stable for over a year. loadPackage("nltk") pulls in
 *   regex + sqlite3 automatically from the lock file.
 *   Source: https://pyodide.org/en/stable/usage/packages-in-pyodide.html
 *
 * Page contract (elements provided by the page):
 *   #live-input (textarea) · #live-run (button) · #live-status (aria-live p) · #live-output (div)
 * Files served next to this script (placed by the build):
 *   py/common.py · py/nltk_part.py (exposes live_analyze(text) -> dict)
 *   nltk_data/corpora/stopwords.zip · nltk_data/sentiment/vader_lexicon.zip
 */
(function () {
  "use strict";

  var PYODIDE_VERSION = "0.28.3";
  var PYODIDE_BASE = "https://cdn.jsdelivr.net/pyodide/v" + PYODIDE_VERSION + "/full/";
  var HOME = "/home/pyodide";
  var NLTK_DATA_DIR = HOME + "/nltk_data";

  var EXAMPLE_TEXT =
    "Day passes are $20 and a week pass is $45. Memberships start at $39/month. " +
    "We have squat racks, deadlift platforms, dumbbells up to 150 lb, a sauna and showers. " +
    "Friendly staff, great vibe, no judgment. Open 5am to 11pm.";

  var pyodidePromise = null; // shared across runs; Pyodide is loaded once
  var running = false;

  function $(id) { return document.getElementById(id); }

  function setStatus(msg, isError) {
    var el = $("live-status");
    if (!el) return;
    el.textContent = msg;
    el.classList.toggle("is-error", !!isError);
  }

  // Resolve a site-relative asset against this script's own URL so the
  // page can live at any path.
  var SCRIPT_BASE = (function () {
    var s = document.currentScript;
    return s && s.src ? new URL(".", s.src).href : new URL(".", location.href).href;
  })();
  function assetUrl(path) { return new URL(path, SCRIPT_BASE).href; }

  function injectScript(src) {
    return new Promise(function (resolve, reject) {
      if (window.loadPyodide) { resolve(); return; }
      var s = document.createElement("script");
      s.src = src;
      s.async = true;
      s.crossOrigin = "anonymous";
      s.onload = function () { resolve(); };
      s.onerror = function () { reject(new Error("Could not load " + src + " (offline or blocked?)")); };
      document.head.appendChild(s);
    });
  }

  function fetchOk(url, kind) {
    return fetch(url).then(function (r) {
      if (!r.ok) throw new Error("Could not fetch " + url + " (HTTP " + r.status + ")");
      return kind === "text" ? r.text() : r.arrayBuffer();
    });
  }

  function writeFile(pyodide, path, data) {
    var dir = path.slice(0, path.lastIndexOf("/"));
    pyodide.FS.mkdirTree(dir);
    pyodide.FS.writeFile(path, typeof data === "string" ? data : new Uint8Array(data));
  }

  async function initPyodide() {
    setStatus("Loading Python (first time ~10–20 s)…");
    await injectScript(PYODIDE_BASE + "pyodide.js");
    var pyodide = await window.loadPyodide({ indexURL: PYODIDE_BASE });

    setStatus("Loading NLTK…");
    // Fetch our data + code in parallel with the nltk wheel download.
    var results = await Promise.all([
      pyodide.loadPackage("nltk"), // pulls regex + sqlite3 from pyodide-lock.json
      fetchOk(assetUrl("nltk_data/corpora/stopwords.zip")),
      fetchOk(assetUrl("nltk_data/sentiment/vader_lexicon.zip")),
      fetchOk(assetUrl("py/common.py"), "text"),
      fetchOk(assetUrl("py/nltk_part.py"), "text"),
    ]);

    // NLTK reads both resources straight from the zips; no unzip needed.
    writeFile(pyodide, NLTK_DATA_DIR + "/corpora/stopwords.zip", results[1]);
    writeFile(pyodide, NLTK_DATA_DIR + "/sentiment/vader_lexicon.zip", results[2]);
    writeFile(pyodide, HOME + "/common.py", results[3]);
    writeFile(pyodide, HOME + "/nltk_part.py", results[4]);

    await pyodide.runPythonAsync(
      [
        "import os, sys",
        "os.environ['NLTK_DATA'] = '" + NLTK_DATA_DIR + "'",
        "if '" + HOME + "' not in sys.path:",
        "    sys.path.insert(0, '" + HOME + "')",
        "import nltk",
        "if '" + NLTK_DATA_DIR + "' not in nltk.data.path:",
        "    nltk.data.path.insert(0, '" + NLTK_DATA_DIR + "')",
        "import nltk_part",
      ].join("\n")
    );
    return pyodide;
  }

  function getPyodide() {
    if (!pyodidePromise) {
      pyodidePromise = initPyodide().catch(function (err) {
        pyodidePromise = null; // allow a retry after a failed load
        throw err;
      });
    }
    return pyodidePromise;
  }

  function analyze(pyodide, text) {
    var mod = pyodide.pyimport("nltk_part");
    var pyResult = null;
    try {
      pyResult = mod.live_analyze(text);
      return pyResult.toJs({ dict_converter: Object.fromEntries, create_pyproxies: false });
    } finally {
      if (pyResult && pyResult.destroy) pyResult.destroy();
      mod.destroy();
    }
  }

  /* ---------- rendering (DOM APIs + textContent only) ---------- */

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = String(text);
    return n;
  }

  function badge(text, extra) {
    return el("span", "badge" + (extra ? " " + extra : ""), text);
  }

  function block(title) {
    var sec = el("section", "live-block");
    var h = el("h3", "live-block-title");
    h.appendChild(document.createTextNode(title + " "));
    h.appendChild(badge("NLTK", "badge-nltk"));
    sec.appendChild(h);
    return sec;
  }

  function notListed(sec) {
    sec.appendChild(el("p", "live-empty", "Not listed — call ahead"));
    return sec;
  }

  function chipList(items, cls) {
    var ul = el("ul", "chip-list" + (cls ? " " + cls : ""));
    items.forEach(function (it) {
      var li = el("li", "chip");
      if (Array.isArray(it)) {
        li.appendChild(document.createTextNode(String(it[0])));
        li.appendChild(el("span", "chip-count", "×" + it[1]));
      } else {
        li.textContent = String(it);
      }
      ul.appendChild(li);
    });
    return ul;
  }

  function arr(x) { return Array.isArray(x) ? x : []; }

  function render(result, ms, usedExample) {
    var out = $("live-output");
    out.replaceChildren();

    if (usedExample) {
      out.appendChild(el("p", "live-note", "The box was empty, so this ran on a short example gym blurb."));
    }

    // Tone (VADER)
    var tone = result.tone || {};
    var compound = typeof tone.compound === "number" ? tone.compound : 0;
    var label = tone.label || "neutral";
    var toneSec = block("Tone (NLTK VADER)");
    var meter = el("meter", "tone-meter");
    meter.min = -1; meter.max = 1; meter.low = -0.05; meter.high = 0.05; meter.optimum = 1;
    meter.value = compound;
    meter.setAttribute("aria-label", "Tone score " + compound.toFixed(2) + " from -1 to 1");
    toneSec.appendChild(meter);
    var toneLine = el("p", "tone-line");
    toneLine.appendChild(el("strong", "tone-score", (compound >= 0 ? "+" : "") + compound.toFixed(2)));
    toneLine.appendChild(document.createTextNode(" "));
    toneLine.appendChild(badge(label, "badge-tone badge-tone-" + label));
    toneSec.appendChild(toneLine);
    toneSec.appendChild(el("p", "live-hint", "Tone of the wording (−1 to +1), not gym quality. Marketing copy is usually positive."));
    out.appendChild(toneSec);

    // Vibe words (FreqDist)
    var vibe = arr(result.vibe_words);
    var vibeSec = block("Vibe words (NLTK FreqDist)");
    vibe.length ? vibeSec.appendChild(chipList(vibe)) : notListed(vibeSec);
    out.appendChild(vibeSec);

    // Key phrases (collocations)
    var phrases = arr(result.key_phrases);
    var phSec = block("Key phrases (NLTK collocations)");
    phrases.length ? phSec.appendChild(chipList(phrases)) : notListed(phSec);
    out.appendChild(phSec);

    // Style tags
    var styles = arr(result.style_tags);
    var stSec = block("Gym style (NLTK keywords)");
    styles.length ? stSec.appendChild(chipList(styles, "chip-list-style")) : notListed(stSec);
    out.appendChild(stSec);

    // Amenities
    var amen = arr(result.amenities);
    var amSec = block("Amenities mentioned (NLTK token match)");
    amen.length ? amSec.appendChild(chipList(amen, "chip-list-amenities")) : notListed(amSec);
    out.appendChild(amSec);

    // Prices
    var prices = arr(result.price_mentions);
    var prSec = block("Prices mentioned (NLTK)");
    if (prices.length) {
      var ul = el("ul", "price-list");
      prices.forEach(function (p) {
        p = p || {};
        var li = el("li", "price-item");
        var amt = p.amount;
        var amtText = typeof amt === "number" ? "$" + (amt % 1 ? amt.toFixed(2) : String(amt)) : String(amt == null ? "" : amt);
        li.appendChild(el("strong", "price-amount", amtText));
        li.appendChild(document.createTextNode(" "));
        var kind = String(p.kind || "other");
        li.appendChild(badge(kind, "badge-kind badge-kind-" + kind.replace(/[^a-z0-9]+/gi, "-").toLowerCase()));
        if (p.context) {
          li.appendChild(el("span", "price-context", " “" + p.context + "”"));
        }
        ul.appendChild(li);
      });
      prSec.appendChild(ul);
    } else {
      notListed(prSec);
    }
    out.appendChild(prSec);

    var foot = el("p", "live-footnote");
    var tc = typeof result.token_count === "number" ? result.token_count + " tokens · " : "";
    foot.textContent =
      tc + "Ran in your browser in " + ms + " ms with NLTK on Pyodide. " +
      "spaCy can't run in the browser, so full extraction (day-pass price, pass types, hours) runs at build time.";
    out.appendChild(foot);
  }

  /* ---------- wiring ---------- */

  async function run() {
    if (running) return;
    var input = $("live-input");
    var btn = $("live-run");
    var raw = input ? input.value.trim() : "";
    var usedExample = !raw;
    var text = raw || EXAMPLE_TEXT;

    running = true;
    if (btn) { btn.disabled = true; btn.setAttribute("aria-busy", "true"); }
    var t0 = performance.now();
    try {
      var pyodide = await getPyodide();
      setStatus(usedExample ? "Box is empty — analyzing an example gym blurb…" : "Analyzing…");
      // Let the status paint before the synchronous Python call.
      await new Promise(function (r) { setTimeout(r, 0); });
      var tA = performance.now();
      var result = analyze(pyodide, text);
      var ms = Math.round(performance.now() - tA);
      render(result, ms, usedExample);
      var total = Math.round(performance.now() - t0);
      setStatus("Done in " + total + " ms" + (usedExample ? " (example text used — paste a gym's page text to check it)." : "."));
    } catch (err) {
      console.error("[live.js]", err);
      var msg = err && err.message ? err.message : String(err);
      // Python tracebacks are long; show the last line.
      var lines = msg.trim().split("\n");
      setStatus("Error: " + lines[lines.length - 1], true);
    } finally {
      running = false;
      if (btn) { btn.disabled = false; btn.removeAttribute("aria-busy"); }
    }
  }

  function init() {
    var btn = $("live-run");
    var input = $("live-input");
    if (btn) btn.addEventListener("click", run);
    if (input) {
      input.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); run(); }
      });
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
