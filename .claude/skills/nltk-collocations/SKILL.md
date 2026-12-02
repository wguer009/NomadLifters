---
name: nltk-collocations
description: Find key phrases with NLTK collocations.
---

# nltk-collocations

`BigramCollocationFinder.from_words(tokens)`, `apply_freq_filter(2)`, `apply_word_filter` for stopwords, then `nbest(BigramAssocMeasures.likelihood_ratio, 10)` (PMI favors rare pairs). Return phrases as 'word word'.

**Used by:** `nltk-expert`, `nlp-evaluator`
