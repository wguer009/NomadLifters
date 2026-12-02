---
name: vader-sentiment
description: Score tone with NLTK VADER.
---

# vader-sentiment

`from nltk.sentiment import SentimentIntensityAnalyzer`; needs the `vader_lexicon` resource. Use `polarity_scores(text)['compound']`: ≥0.05 positive, ≤−0.05 negative, else neutral. Score sentence by sentence and average for long pages. Remember: marketing copy is almost always positive; label it 'tone', not 'quality'. VADER misses sarcasm and some negations.

**Used by:** `nltk-expert`, `pyodide-engineer`, `nlp-evaluator`
