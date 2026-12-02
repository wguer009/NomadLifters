# Bigram collocations (key phrases like "free weights", "squat racks")

## API (nltk.collocations / nltk.metrics.association)
```python
from nltk.collocations import BigramCollocationFinder, BigramAssocMeasures

measures = BigramAssocMeasures()
finder = BigramCollocationFinder.from_words(tokens)            # window_size=2 default
finder.apply_freq_filter(2)                                   # drop bigrams seen < 2 times
finder.apply_word_filter(lambda w: len(w) < 3 or w in SW)     # drop a bigram if EITHER word matches
finder.nbest(measures.likelihood_ratio, 10)                   # -> [('free','weights'), ...]
finder.score_ngrams(measures.raw_freq)                        # -> [(('a','b'), score), ...] sorted desc
finder.above_score(measures.pmi, 3.0)                         # generator of bigrams with score > 3
```
Other finder methods: `apply_ngram_filter(fn)` (fn gets both words: `fn(w1, w2)`), `from_documents(docs)` (bigrams don't cross document boundaries — use this to pool many gyms without creating fake "gymA-last-word + gymB-first-word" pairs), `from_words(words, window_size=N)` for skip-bigrams.

Association measures on `BigramAssocMeasures`: `raw_freq`, `pmi`, `likelihood_ratio`, `chi_sq`, `student_t`, `poisson_stirling`, `jaccard`, `mi_like`, `phi_sq`, `dice`, `fisher`.

## Which measure?
- **PMI** strongly favours rare pairs; on tiny gym pages almost every once-seen pair ties. Always `apply_freq_filter` first (the NLTK howto does `finder.apply_freq_filter(3)` before `nbest(bigram_measures.pmi, 10)`).
- **likelihood_ratio** is the more stable choice for small text and is our default for "key phrases".
- **raw_freq** is easiest to explain in the UI ("appears in 11% of word pairs").

## Project recipe (verified with NLTK 3.9.1)
```python
def key_phrases(tokens, n=5, min_freq=2):
    f = BigramCollocationFinder.from_words(tokens)
    f.apply_freq_filter(min_freq)
    return [" ".join(bg) for bg in f.nbest(BigramAssocMeasures().likelihood_ratio, n)]
```
On a sample review blob (stopwords removed) likelihood_ratio returned `friendly staff, clean locker, free weights, locker rooms, squat racks`.

Gotchas
- Remove stopwords *before* building the finder, or filter with `apply_word_filter`, otherwise "of the", "in our" win.
- Tokens must be lowercased consistently; `("Free","weights")` and `("free","weights")` are different bigrams.
- With `min_freq=2` a single short gym page may return nothing — fall back to `min_freq=1` + likelihood_ratio, or pool text per city with `from_documents` for city-level phrases.

## Sources
- https://www.nltk.org/howto/collocations.html
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/collocations.py
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/metrics/association.py
