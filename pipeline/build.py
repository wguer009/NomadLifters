"""Netlify build step (owner: build-pipeline-engineer).

Runs NLTK and spaCy over the committed gym snapshot (data/raw/) and writes static JSON for the site:
  site/data/gyms.json, site/data/cities.json
and copies what the browser needs for the live NLTK box:
  site/py/{common.py,nltk_part.py}, site/nltk_data/{corpora/stopwords.zip,sentiment/vader_lexicon.zip}
"""
import json
import os
import shutil
import statistics
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("NLTK_DATA", str(ROOT / "nltk_data"))

from nlp import nltk_part, spacy_part  # noqa: E402
from pipeline.schema import validate_gyms  # noqa: E402

RAW = ROOT / "data" / "raw"
SITE = ROOT / "site"
OUT = SITE / "data"
MIN_TEXT = 200  # characters of website text needed before we run NLP on a gym


def load_gyms():
    gyms = json.loads((RAW / "gyms.json").read_text())
    for g in gyms:
        tf = g.get("text_file")
        path = (ROOT / tf) if tf and (ROOT / tf).exists() else (RAW / "pages" / f"{g['id']}.txt")
        g["_text"] = path.read_text(errors="ignore") if path.exists() else ""
    return gyms


def clean_text(text):
    # drop the "=== URL ===" separators written by the curator
    return "\n".join(line for line in text.splitlines() if not line.startswith("=== "))


def main():
    t0 = time.time()
    gyms = load_gyms()
    print(f"[build] {len(gyms)} gyms in snapshot")

    texts = [clean_text(g["_text"]) if len(g["_text"]) >= MIN_TEXT else "" for g in gyms]

    print("[build] spaCy: loading en_core_web_sm + EntityRuler")
    nlp = spacy_part.build_nlp()
    spacy_results = spacy_part.analyze_many(texts, nlp)

    print("[build] NLTK: vibe words, key phrases, tone, style tags")
    out = []
    for g, text, sp in zip(gyms, texts, spacy_results):
        out.append({
            "id": g["id"], "name": g["name"], "city": g["city"],
            "lat": g["lat"], "lon": g["lon"],
            "address": g.get("address") or "", "website": g.get("website") or "",
            "phone": g.get("phone") or "", "osm_hours": g.get("osm_opening_hours") or "",
            "brand": g.get("brand") or "",
            "text_chars": len(text),
            "nltk": nltk_part.analyze_text(text),
            "spacy": sp,
        })

    errors = validate_gyms(out)
    if errors:
        print("[build] SCHEMA ERRORS:\n  " + "\n  ".join(errors[:30]))
        sys.exit(1)

    cities = {}
    for city in ["Miami", "Orlando", "Daytona Beach"]:
        cg = [g for g in out if g["city"] == city]
        ctexts = [t for g, t in zip(out, texts) if g["city"] == city and t]
        prices = [g["spacy"]["day_pass"]["price"] for g in cg if g["spacy"]["day_pass"]]
        amen = Counter(a for g in cg for a in g["spacy"]["amenities"])
        corpus = nltk_part.analyze_corpus(ctexts)
        cities[city] = {
            "gyms": len(cg),
            "with_text": len(ctexts),
            "with_day_pass_price": len(prices),
            "median_day_pass": round(statistics.median(prices), 2) if prices else None,
            "top_amenities": amen.most_common(10),
            "vibe_words": corpus["vibe_words"],
            "key_phrases": corpus["key_phrases"],
        }

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "gyms.json").write_text(json.dumps(out, ensure_ascii=False))
    (OUT / "cities.json").write_text(json.dumps({
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "cities": cities,
        "attribution": "Gym listings © OpenStreetMap contributors (ODbL); text from each gym's own public website.",
    }, ensure_ascii=False, indent=1))

    # browser assets for the live NLTK box (Pyodide)
    (SITE / "py").mkdir(exist_ok=True)
    for f in ["common.py", "nltk_part.py"]:
        shutil.copy(ROOT / "nlp" / f, SITE / "py" / f)
    for rel in ["corpora/stopwords.zip", "sentiment/vader_lexicon.zip"]:
        dst = SITE / "nltk_data" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "nltk_data" / rel, dst)

    n_price = sum(1 for g in out if g["spacy"]["day_pass"])
    print(f"[build] wrote {len(out)} gyms ({n_price} with a day-pass price) in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
