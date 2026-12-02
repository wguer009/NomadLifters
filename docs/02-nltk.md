# 02 — What NLTK does best for Nomad Lifters

NLTK is a classic, transparent toolkit: rule- and statistics-based, easy to explain, and (important for us) **pure Python, so it also runs in the browser through Pyodide**.

| NLTK tool | Use in this app |
|---|---|
| Tokenizers (`wordpunct_tokenize` / `RegexpTokenizer`; `word_tokenize` with punkt where available) | Split gym page text into words and sentences. We prefer the regex tokenizer in the browser so no punkt download is needed. |
| `stopwords` corpus | Remove "the/and/our" plus a domain stop list ("gym", "fitness", "membership", "click", "cookie") so the vibe words are meaningful. |
| `FreqDist` | Top "vibe words" per gym and per city (e.g. *community, coaching, strongman, clean*). |
| `BigramCollocationFinder` + `BigramAssocMeasures` (PMI / likelihood ratio, `apply_freq_filter`) | Key phrases: "personal training", "open gym", "squat racks", "group classes". |
| VADER `SentimentIntensityAnalyzer` | Compound score of the gym's own copy (welcoming vs. pushy) and, in the live box, of any review the user pastes. Thresholds: ≥ 0.05 positive, ≤ −0.05 negative. |
| Simple keyword scoring over tokens | Gym style tags (powerlifting, CrossFit, boutique, big-box chain, yoga/pilates, boxing/MMA). |

**Limits we expect:** VADER was built for social media, so marketing copy scores very positive almost always (we show it as "tone", not "quality"). FreqDist on short JS-heavy pages can be noisy. Negation ("no day passes") is not understood by keyword methods — that's a job for spaCy's sentence context.

Sources: https://www.nltk.org/api/nltk.tokenize.html · https://www.nltk.org/howto/collocations.html · https://www.nltk.org/howto/sentiment.html · https://www.nltk.org/data.html
