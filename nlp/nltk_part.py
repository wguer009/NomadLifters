"""NLTK part of Nomad Lifters (owner: nltk-expert "Lex").

Used twice:
  * at build time, per gym (`analyze_text`) and per city (`analyze_corpus`);
  * in the browser via Pyodide, for the "check any gym" box (`live_analyze`).

Pyodide constraints (keep them!): only stdlib + nltk imports, no file I/O, no
spaCy, no punkt (we use `wordpunct_tokenize`, a pure regex tokenizer). Needs only
the `stopwords` and `vader_lexicon` resources on NLTK's data path.

Every result here is produced by NLTK; callers should label it "NLTK".

Sources: https://www.nltk.org/api/nltk.tokenize.html ·
https://www.nltk.org/howto/collocations.html ·
https://www.nltk.org/howto/sentiment.html · https://www.nltk.org/data.html
"""

import re

from nltk.collocations import BigramAssocMeasures, BigramCollocationFinder
from nltk.probability import FreqDist
from nltk.tokenize import wordpunct_tokenize

try:  # repo layout (build time, tests)
    from nlp.common import (AMENITIES, DOMAIN_STOPWORDS, PASS_TYPES,
                            RECURRING_PRICE_WORDS, STYLE_KEYWORDS)
except ImportError:  # browser layout: copied next to common.py in site/py/
    from common import (AMENITIES, DOMAIN_STOPWORDS, PASS_TYPES,
                        RECURRING_PRICE_WORDS, STYLE_KEYWORDS)

# ---------------------------------------------------------------------------
# Lazy resources (module-level cache, so Pyodide loads them once)
# ---------------------------------------------------------------------------
_CACHE = {}

# Short-term passes a traveler buys -> kind "day pass"; other pass types -> "other".
DAY_PASS_LIKE = {"day pass", "drop-in", "guest pass"}
MAX_TONE_CHUNKS = 300
PRICE_WINDOW = 8
# Right after a price, these mean a one-day price ('$15/day', '$20 per visit').
_DAY_PRICE_WORDS = {"day", "daily", "visit", "session"}
_SENT_END = {".", "!", "?", "...", "!!", "?!", "!?"}
_NUM_RE = re.compile(r"^\d+$")
_CHUNK_SPLIT = re.compile(r"[.!?\n]+")


def _stopwords():
    if "stop" not in _CACHE:
        from nltk.corpus import stopwords
        _CACHE["stop"] = set(stopwords.words("english")) | set(DOMAIN_STOPWORDS)
    return _CACHE["stop"]


def _vader():
    if "vader" not in _CACHE:
        from nltk.sentiment.vader import SentimentIntensityAnalyzer
        sia = SentimentIntensityAnalyzer()
        # Gym-domain lexicon patch (nlp-evaluator finding): these words are neutral in gym copy
        # ("free weights", "killer workout", "no pain no gain").
        sia.lexicon.update({"free": 0.0, "killer": 0.0, "pain": -0.5, "beast": 0.0, "crush": 0.0, "burn": 0.0})
        _CACHE["vader"] = sia
    return _CACHE["vader"]


def _raw_tokens(text):
    """wordpunct tokens, lowercased, punctuation kept (used for phrase/price matching)."""
    if not text:
        return []
    return [t.lower() for t in wordpunct_tokenize(str(text))]


def _phrase_tokens(phrase):
    return tuple(t.lower() for t in wordpunct_tokenize(phrase))


# ---------------------------------------------------------------------------
# Tokens
# ---------------------------------------------------------------------------
def tokenize(text):
    """Lowercase alphabetic word tokens; joins 'drop - in' back into 'drop-in'."""
    raw = _raw_tokens(text)
    out = []
    i = 0
    n = len(raw)
    while i < n:
        tok = raw[i]
        if tok.isalpha():
            word = tok
            # glue alpha '-' alpha sequences (drop-in, walk-in, jiu-jitsu)
            while i + 2 < n and raw[i + 1] == "-" and raw[i + 2].isalpha():
                word += "-" + raw[i + 2]
                i += 2
            out.append(word)
        i += 1
    return out


def _segments(text):
    """Token runs between punctuation, so bigrams never jump over ',' or '.'
    ('squat racks, showers' must not yield 'racks showers')."""
    segs = []
    for tok in re.split(r"[^\w\s'-]+|\n+", str(text or "")):
        words = tokenize(tok)
        if words:
            segs.append(words)
    return segs


def content_tokens(tokens):
    """Drop English + domain stopwords and words shorter than 3 letters."""
    stop = _stopwords()
    return [t for t in (tokens or []) if len(t) >= 3 and t not in stop]


# ---------------------------------------------------------------------------
# Vibe words and key phrases
# ---------------------------------------------------------------------------
def _vibe_from_tokens(tokens, n):
    fd = FreqDist(content_tokens(tokens))
    return [[w, c] for w, c in fd.most_common(n)]


def vibe_words(text, n=10):
    """Top-n content words with counts: [[word, count], ...]."""
    return _vibe_from_tokens(tokenize(text), n)


def _bad_word(w):
    return len(w) < 3 or w in _stopwords()


def _phrases_from_finder(finder, n):
    finder.apply_word_filter(_bad_word)
    # Fallback pool before the frequency filter: most common surviving bigrams.
    common = [pair for pair, _ in finder.ngram_fd.most_common()]
    finder.apply_freq_filter(2)
    best = finder.nbest(BigramAssocMeasures.likelihood_ratio, n) if finder.ngram_fd else []
    phrases = [" ".join(p) for p in best]
    for pair in common:  # short texts: top up with plain frequent bigrams
        if len(phrases) >= n:
            break
        p = " ".join(pair)
        if p not in phrases:
            phrases.append(p)
    return phrases[:n]


def key_phrases(text, n=8):
    """Bigram collocations ranked by likelihood ratio (freq >= 2), e.g. 'squat racks'."""
    segs = [s for s in _segments(text) if len(s) >= 2]
    if not segs:
        return []
    return _phrases_from_finder(BigramCollocationFinder.from_documents(segs), n)


# ---------------------------------------------------------------------------
# Tone (VADER)
# ---------------------------------------------------------------------------
def _label(compound):
    if compound >= 0.05:
        return "positive"
    if compound <= -0.05:
        return "negative"
    return "neutral"


def tone(text):
    """Mean VADER compound over sentence-ish chunks (split on . ! ? newline)."""
    chunks = [c.strip() for c in _CHUNK_SPLIT.split(str(text or ""))]
    chunks = [c for c in chunks if c][:MAX_TONE_CHUNKS]
    if not chunks:
        return {"compound": 0.0, "label": "neutral"}
    sia = _vader()
    mean = sum(sia.polarity_scores(c)["compound"] for c in chunks) / len(chunks)
    mean = round(mean, 3)
    return {"compound": mean, "label": _label(mean)}


# ---------------------------------------------------------------------------
# Style tags
# ---------------------------------------------------------------------------
def _style_scores(tokens):
    words = []
    for t in tokens:
        words.append(t)
        if "-" in t:  # 'jiu-jitsu' also counts as 'jiu' + 'jitsu'
            words.extend(p for p in t.split("-") if p)
    fd = FreqDist(words)
    return {tag: sum(fd[k] for k in kws) for tag, kws in STYLE_KEYWORDS.items()}


def style_tags(text, k=3):
    """Style tags whose keywords occur >= 2 times, best first (max k)."""
    scores = _style_scores(tokenize(text))
    order = list(STYLE_KEYWORDS)
    ranked = sorted((t for t, s in scores.items() if s >= 2),
                    key=lambda t: (-scores[t], order.index(t)))
    return ranked[:k]


# ---------------------------------------------------------------------------
# Amenities (NLTK-only token/phrase matching; spaCy has the richer version)
# ---------------------------------------------------------------------------
def _amenity_patterns():
    if "amen" not in _CACHE:
        pats = []
        for canon, phrases in AMENITIES.items():
            for ph in phrases:
                toks = _phrase_tokens(ph)
                if toks:
                    pats.append((toks, canon))
        _CACHE["amen"] = pats
    return _CACHE["amen"]


def _contains(seq, sub):
    m = len(sub)
    first = sub[0]
    for i in range(len(seq) - m + 1):
        if seq[i] == first and tuple(seq[i:i + m]) == sub:
            return True
    return False


def amenity_mentions(text):
    """Canonical amenity names (AMENITIES keys) mentioned in the text, in vocab order."""
    raw = _raw_tokens(text)
    if not raw:
        return []
    found = set()
    for toks, canon in _amenity_patterns():
        if canon not in found and _contains(raw, toks):
            found.add(canon)
    return [c for c in AMENITIES if c in found]


# ---------------------------------------------------------------------------
# Price mentions
# ---------------------------------------------------------------------------
def _merge_numbers(tokens):
    """Re-join wordpunct splits like '39' '.' '99' -> '39.99' and '1' ',' '200' -> '1200'."""
    out = []
    i = 0
    n = len(tokens)
    while i < n:
        t = tokens[i]
        if _NUM_RE.match(t):
            num = t
            while i + 2 < n and _NUM_RE.match(tokens[i + 2]):
                sep, nxt = tokens[i + 1], tokens[i + 2]
                if sep == "," and len(nxt) == 3:
                    num += nxt
                elif sep == "." and "." not in num:
                    num += "." + nxt
                else:
                    break
                i += 2
            out.append(num)
        else:
            out.append(t)
        i += 1
    return out


def _is_number(t):
    try:
        float(t)
        return t[0].isdigit()
    except (ValueError, IndexError):
        return False


def _pass_patterns():
    if "pass" not in _CACHE:
        pats = []
        for canon, phrases in PASS_TYPES.items():
            for ph in phrases:
                pats.append((_phrase_tokens(ph), canon))
        _CACHE["pass"] = pats
    return _CACHE["pass"]


def _recurring_patterns():
    if "recur" not in _CACHE:
        _CACHE["recur"] = [_phrase_tokens(w) for w in RECURRING_PRICE_WORDS]
    return _CACHE["recur"]


def _find_all(seq, sub, lo, hi):
    """Start positions of sub inside seq[lo:hi]."""
    m = len(sub)
    return [i for i in range(lo, hi - m + 1) if tuple(seq[i:i + m]) == sub]


def _pretty(tokens):
    s = " ".join(tokens)
    s = re.sub(r"\$ (?=\d)", "$", s)
    s = re.sub(r" ([.,!?;:%)])", r"\1", s)
    s = re.sub(r" ?([/-]) ?", r"\1", s)
    return s


def price_mentions(text):
    """Prices written as '$15', '$39.99' or '25 dollars', with a ±8-token context and a kind.

    kind = "recurring" if a membership/month word is right after the price or is the
    nearest cue; "day pass" if the nearest cue is a day/drop-in/guest pass phrase;
    else "other". The window is clipped at sentence ends so one sentence's
    "Membership" does not leak into the previous "Day pass $15.".
    """
    if not text:
        return []
    orig = _merge_numbers(wordpunct_tokenize(str(text)))
    low = [t.lower() for t in orig]
    results = []
    for i, tok in enumerate(low):
        amount_idx = None
        if tok == "$" and i + 1 < len(low) and _is_number(low[i + 1]):
            amount_idx = i + 1
        elif _is_number(tok) and i + 1 < len(low) and low[i + 1] in {"dollars", "dollar", "usd", "bucks"} \
                and not (i > 0 and low[i - 1] == "$"):
            amount_idx = i
        if amount_idx is None:
            continue
        amount = float(low[amount_idx])
        start = i  # first token of the mention ('$' or the number)
        end = amount_idx + 1 if tok == "$" else i + 2  # exclusive
        lo = max(0, start - PRICE_WINDOW)
        hi = min(len(low), end + PRICE_WINDOW)
        # clip at sentence boundaries
        for j in range(start - 1, lo - 1, -1):
            if low[j] in _SENT_END:
                lo = j + 1
                break
        for j in range(end, hi):
            if low[j] in _SENT_END:
                hi = j
                break

        def dist(pos, length):
            return start - (pos + length) if pos < start else pos - end

        best_pass = None  # (distance, canonical)
        for toks, canon in _pass_patterns():
            for pos in _find_all(low, toks, lo, hi):
                d = dist(pos, len(toks))
                if best_pass is None or d < best_pass[0]:
                    best_pass = (d, canon)
        best_rec = None
        for toks in _recurring_patterns():
            for pos in _find_all(low, toks, lo, hi):
                d = dist(pos, len(toks))
                if pos >= end and d <= 2:  # '$39.99/month', '$40 per month'
                    d = -1
                if best_rec is None or d < best_rec:
                    best_rec = d

        if any(low[j] in _DAY_PRICE_WORDS for j in range(end, min(hi, end + 3))) \
                and not (best_rec is not None and best_rec < 0):
            best_pass = (-1, "day pass")

        if best_rec is not None and (best_pass is None or best_rec < best_pass[0]):
            kind = "recurring"
        elif best_pass is not None:
            kind = "day pass" if best_pass[1] in DAY_PASS_LIKE else "other"
        else:
            kind = "other"
        results.append({
            "amount": amount,
            "context": _pretty(orig[lo:hi]),
            "kind": kind,
            "pass_type": best_pass[1] if (best_pass and kind != "recurring") else None,
        })
    return results


# ---------------------------------------------------------------------------
# Entry points
# ---------------------------------------------------------------------------
def analyze_text(text):
    """Per-gym build-time summary (NLTK)."""
    tokens = tokenize(text)
    return {
        "vibe_words": _vibe_from_tokens(tokens, 10),
        "key_phrases": key_phrases(text, 8),
        "tone": tone(text),
        "style_tags": style_tags(text, 3),
    }


def analyze_corpus(texts, n_words=15, n_phrases=10):
    """City-level vibe words and key phrases over many gym texts (NLTK)."""
    texts = [t for t in (texts or []) if t]
    all_tokens = [tok for t in texts for tok in tokenize(t)]
    if not all_tokens:
        return {"vibe_words": [], "key_phrases": []}
    segs = [s for t in texts for s in _segments(t) if len(s) >= 2]
    finder = BigramCollocationFinder.from_documents(segs)  # no bigrams across gyms/punctuation
    return {
        "vibe_words": _vibe_from_tokens(all_tokens, n_words),
        "key_phrases": _phrases_from_finder(finder, n_phrases),
    }


def live_analyze(text):
    """Everything the browser 'check any gym' box shows (all NLTK)."""
    tokens = tokenize(text)
    return {
        "library": "NLTK",
        "tone": tone(text),
        "vibe_words": _vibe_from_tokens(tokens, 10),
        "key_phrases": key_phrases(text, 8),
        "style_tags": style_tags(text, 3),
        "amenities": amenity_mentions(text),
        "price_mentions": price_mentions(text),
        "token_count": len(tokens),
    }
