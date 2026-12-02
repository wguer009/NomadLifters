# VADER sentiment (nltk.sentiment.vader)

## API
```python
from nltk.sentiment.vader import SentimentIntensityAnalyzer
# __init__(lexicon_file="sentiment/vader_lexicon.zip/vader_lexicon/vader_lexicon.txt")
sia = SentimentIntensityAnalyzer()          # needs nltk resource "vader_lexicon"
sia.polarity_scores("The staff were friendly and the gym is spotless!")
# {'neg': 0.0, 'neu': 0.696, 'pos': 0.304, 'compound': 0.5411}
```
- Keys: `neg`, `neu`, `pos` (rounded to 3 dp) and `compound` (rounded to 4 dp).
- `compound` = sum of word valences adjusted by rules, normalised to [-1, 1] by `normalize(score, alpha=15)` (`score / sqrt(score**2 + alpha)`).
- `neg/neu/pos` are proportions of text in each category (~sum to 1) and **ignore** VADER's rule adjustments (e.g. "but" contrast) — use `compound` for labels.
- Rule constants (NLTK source): booster `B_INCR = 0.293`, `B_DECR = -0.293`, ALL-CAPS `C_INCR = 0.733`, negation `N_SCALAR = -0.74`; negation words include "aint", "arent", "cannot", "cant", "couldnt", ... "not", "no".
- `sia.lexicon` is a plain dict `word -> valence (-4..+4)` — handy for debugging and for domain overrides.

## Thresholds (from the VADER README — "typical threshold values used in the literature")
```python
def label(compound: float) -> str:
    if compound >= 0.05:  return "positive"
    if compound <= -0.05: return "negative"
    return "neutral"
```

## Gym-domain gotchas (checked against this repo's vader_lexicon.zip)
| word | valence | problem |
|---|---|---|
| free | +2.3 | "free weights", "free parking" read as praise ("Free weights and free parking." -> compound 0.765) |
| killer | -3.3 | "killer workouts" reads as very negative |
| pain | -2.3 | "no pain no gain" -> compound -0.8225 |
| no | -1.2 | "no contract" / "no sign-up fee" |
| limited | -0.9 | "limited-time offer" |
| clean / friendly / welcome | +1.7 / +2.2 / +2.0 | genuinely useful |
| crowded, heavy, beast, hardcore, sweat | not in lexicon | neutral |

Fixes: mask domain phrases before scoring (`text.replace("free weights", "dumbbells")`), or patch the lexicon on the instance: `sia.lexicon.update({"killer": 0.0, "free": 0.0})` and re-add sentiment only where meaningful. Do the **same** patch in the Pyodide box so build and browser agree.

## Practical use
- Score **per sentence** and average/aggregate; VADER is designed for sentence-level text (its own datasets were split into sentences with the NLTK tokenizer).
- Marketing copy from a gym's own site is almost always positive. Report sentiment as a soft signal ("tone"), not a quality rating; prefer review text if available.
- Do not remove stopwords before VADER (negations/boosters live there); do not lowercase (ALL CAPS boost).

## Sources
- https://www.nltk.org/api/nltk.sentiment.vader.html
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/sentiment/vader.py
- https://github.com/cjhutto/vaderSentiment
- https://raw.githubusercontent.com/cjhutto/vaderSentiment/master/README.rst
