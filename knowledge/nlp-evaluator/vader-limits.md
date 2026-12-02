# VADER: what it can and can't tell us

## What VADER is (README)
- Lexicon + rules, "specifically attuned to sentiments expressed in social media", also claimed to work "well on texts from other domains".
- Lexicon: ~7,500 features rated by 10 human raters on −4..+4 (kept if mean ≠ 0 and SD < 2.5). E.g. "okay" 0.9, "good" 1.9, "great" 3.1, "horrible" −2.5.
- Rules: punctuation (!), ALL CAPS, degree modifiers (booster ±0.293), "but" contrast, negation (scalar −0.74), emoticons/emoji/slang.
- Built for **sentence-level** text; its benchmark corpora (tweets, NYT editorial snippets, movie-review snippets, Amazon review snippets) were split into sentences. For long text, score sentences then aggregate.
- Citation: Hutto, C.J. & Gilbert, E.E. (2014). *VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text.* ICWSM-14, Ann Arbor, MI.

## Labels
compound ≥ 0.05 positive; ≤ −0.05 negative; otherwise neutral ("typical threshold values used in the literature"). `pos/neu/neg` are text proportions and ignore the rule adjustments — evaluate on `compound`.

## Known limits for Nomad Lifters (checked against the repo lexicon)
1. **Domain words with the wrong polarity**: `free` +2.3 ("free weights"), `killer` −3.3 ("killer workouts"), `pain` −2.3 ("no pain no gain" → −0.82), `no` −1.2 ("no contract"), `limited` −0.9. Gym jargon like "crowded", "beast", "hardcore", "heavy" is absent (scored 0).
2. **Facts score neutral**: "Day pass is $15." → compound 0.0. Most gym-site text is factual or promotional; sentiment ≈ tone of marketing copy, not gym quality.
3. **Selection bias**: a gym's own website is self-promotion → skew positive. Don't present it as a review score.
4. **Mixed sentences**: "Equipment is old and the AC was broken, but staff were nice." → +0.39 (the "but" rule boosts the clause after it). Plausible, but a traveler may care more about the broken AC.
5. **No sarcasm / context understanding** (rule-based, word-level).

## How to evaluate
- Hand-label ~50 sentences from real gym text as pos/neu/neg (two labelers if possible; report agreement).
- Compare VADER labels with the thresholds above: confusion matrix + per-class P/R/F1 (`average=None` and `"macro"`).
- Re-run after any lexicon patch (e.g. neutralising "free", "killer") and report before/after on the *same* sample.
- Note: the README itself publishes no accuracy numbers; paper-reported scores are on tweets and are not transferable.

## Sources
- https://github.com/cjhutto/vaderSentiment
- https://raw.githubusercontent.com/cjhutto/vaderSentiment/master/README.rst
- https://raw.githubusercontent.com/nltk/nltk/develop/nltk/sentiment/vader.py
- https://www.nltk.org/api/nltk.sentiment.vader.html
