"""spaCy part of Nomad Lifters (owner: spacy-expert).

Build-time only (spaCy does not run in the browser). Extracts from a gym's web text:
the day-pass price (not monthly fees), other prices, pass types, "no day pass" negation,
amenities, opening-hours snippets, 24/7 flag, distinctive noun phrases and entity counts.

Pipeline: en_core_web_sm + an EntityRuler (before "ner") with labels PASS_TYPE, AMENITY and
HOURS_24 built from the shared vocabulary in nlp/common.py.
Sources: https://spacy.io/usage/rule-based-matching#entityruler ·
https://spacy.io/usage/linguistic-features · https://spacy.io/models/en
"""
from __future__ import annotations

import re
from collections import Counter
from functools import lru_cache

import spacy
from spacy.language import Language

try:
    from nlp.common import (AMENITIES, CLASS_CONTEXT_WORDS, DOMAIN_STOPWORDS, PASS_TYPES,
                            RECURRING_PRICE_WORDS)
except ImportError:  # running from inside nlp/
    from common import (AMENITIES, CLASS_CONTEXT_WORDS, DOMAIN_STOPWORDS, PASS_TYPES,
                        RECURRING_PRICE_WORDS)

MODEL = "en_core_web_sm"
MAX_CHARS = 100_000  # keep well under nlp.max_length (1,000,000) and memory-friendly
CURRENCY = "USD"

# The amenity "24-hour access" is reported via the HOURS_24 label instead of AMENITY.
H24_AMENITY = "24-hour access"
HOURS_24_PHRASES = sorted(set(AMENITIES.get(H24_AMENITY, [])) | {
    "24/7", "24 / 7", "24-7", "open 24 hours", "open 24/7", "24 hours a day", "24hr", "24 hr",
    "24hrs", "24 hrs", "24-hr", "24 hour access", "24-hour access", "around the clock",
})

# Extra phrasings of a free pass, so "free day pass" is a free trial and not a priced day pass.
FREE_TRIAL_EXTRA = ["free day pass", "free day passes", "free guest pass", "free guest passes",
                    "first visit free", "first visit is free", "first day free", "first day is free", "first class free", "free first visit",
                    "free class", "free workout"]

FREE = "free trial"
# Lower rank = better evidence of a one-time day price.
PASS_RANK = {"day pass": 0, "drop-in": 0, "guest pass": 0, "week pass": 1, "class pack": 1, "month pass": 2}
# Generic "<N> day pass" / "<N>-day passes": N=1 is a day pass, N<=13 a week pass, longer a month pass.
MULTI_DAY = "multi-day pass"
WORD_NUMS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "ten": 10,
             "fourteen": 14, "thirty": 30}
# Weak pass phrases ("$25 per visit", "1 Pass") lose ties against a named pass ("Guest passes").
WEAK_PASS_PHRASES = {"per visit", "1 pass", "single pass", "1 visit", "one visit", "single visit", "single entry"}
BEFORE_PENALTY = 1.5  # pricing tables read "Day Pass: $20", so a price after the pass wins ties
BEFORE_GAP_WORDS = {"for", "a", "an", "per", "each", "the", "/"}  # "$15 for a day pass"
SEGMENT_END = {".", "!", "?", "…"}
CLASS_PRICE_PENALTY = 15  # a price labelled "Classes $35" loses to a gym-access price for the same pass
GROUP_CLASSES = "group classes"
# A 24/7 mention counts as opening hours only near one of these words (not "24 hours in advance").
H24_CONTEXT = {"open", "opened", "access", "accessible", "hours", "gym", "gyms", "club", "facility", "location",
               "locations", "membership", "memberships", "members", "member", "key", "keycard", "fob", "card",
               "entry", "staffed", "unstaffed", "train", "training", "workout", "workouts", "lift", "fitness"}
H24_REJECT = {"advance", "notice", "prior", "before", "cancel", "cancellation", "support", "online",
              "content", "on-demand", "app", "virtual", "streaming", "customer", "service"}
H24_WINDOW = 5
# A bare "basketball" (common.py lists only "basketball court" etc.) is an amenity unless it names a
# program or people: "Youth Basketball", "Basketball Players", "basketball leagues".
# "drop-in child care", "a walk in the park" are not passes.
DROPIN_REJECT_NEXT = {"the", "child", "childcare", "kids", "kid", "care", "babysitting", "nursery", "closet", "cooler"}
BASKETBALL = "basketball court"
BASKETBALL_REJECT_NEXT = {"player", "players", "league", "leagues", "team", "teams", "camp", "camps",
                          "program", "programs", "clinic", "clinics", "game", "games", "season", "coach"}
BASKETBALL_REJECT_PREV = {"youth", "kids", "junior", "watch", "nba", "college"}
DAYLIKE = {k for k, r in PASS_RANK.items() if r == 0}
NO_PASS_TYPES = {"day pass", "drop-in", "guest pass", "week pass"}  # what "no day pass" means

MIN_DAY_PRICE, MAX_DAY_PRICE = 3.0, 150.0
RECURRING_WINDOW = 4   # tokens before the price ("Monthly membership $59")
RECURRING_AFTER = 3    # tokens after it ("$59/month", "$29 a month"); further right is the next label
MAX_LINK_DISTANCE = 30  # tokens between PASS_TYPE and price in the same sentence
SHORT_LINE = 12  # tokens; shorter lines are never split by the parser

NEG_PHRASES = re.compile(
    r"\b(no|not|don'?t|doesn'?t|do not|does not|cannot|can'?t|never)\s+"
    r"(currently\s+)?(offer|sell|have|provide|accept|allow)\b"
    r"|\bnot\s+(offer|available|offered|sold)\b|\bunavailable\b|\bno longer\b",
    re.I,
)
NUM_RE = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")
TIME_RE = re.compile(
    r"\b\d{1,2}(?::\d{2})?\s*(?:a\.?m\.?|p\.?m\.?)(?![a-z])|\b\d{1,2}:\d{2}\b|\bnoon\b|\bmidnight\b",
    re.I,
)
DAY_RE = re.compile(
    r"\b(mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)(day|nesday|sday|rsday|urday)?s?\b|\bweekdays?\b|\bweekends?\b|\bdaily\b",
    re.I,
)
HOURS_WORD_RE = re.compile(r"\b(hours|open|opens|close|closes|closed|staffed)\b", re.I)

GENERIC_NP = set(DOMAIN_STOPWORDS) | {
    "you", "we", "it", "they", "us", "them", "i", "me", "everyone", "anyone", "something", "anything",
    "people", "member", "members", "membership", "memberships", "way", "time", "day", "today", "year",
    "years", "thing", "things", "lot", "lots", "place", "team", "staff", "community", "experience",
    "everything", "nothing", "more", "information", "details", "price", "prices", "pricing", "rate",
    "rates", "pass", "passes", "account", "cart", "form", "message", "question", "questions", "content",
    "access", "goals", "results", "workout", "workouts", "class", "classes", "program", "programs",
}
STRIP_LEADING = {"det", "poss", "predet", "nummod"}


def _phrase_patterns(nlp, label: str, canonical: str, phrases) -> list[dict]:
    """Token patterns from phrases, tokenized with the pipeline's own tokenizer (handles '-', '/', "'s")."""
    pats, seen = [], set()
    for phrase in phrases:
        toks = tuple(t.lower_ for t in nlp.make_doc(phrase.lower()) if not t.is_space)
        if toks and toks not in seen:
            seen.add(toks)
            pats.append({"label": label, "id": canonical, "pattern": [{"LOWER": t} for t in toks]})
    return pats


@Language.component("newline_sentences")
def newline_sentences(doc):
    """Web text puts headings/prices on separate lines: a line break starts a new sentence,
    and a short line (<= SHORT_LINE tokens, e.g. "Week Pass $45") is split only after . ! ?"""
    starts = [0]
    for tok in doc[1:]:
        prev = doc[tok.i - 1]
        if "\n" in prev.whitespace_ or (prev.is_space and "\n" in prev.text):
            tok.is_sent_start = True
            starts.append(tok.i)
    starts.append(len(doc))
    for a, b in zip(starts, starts[1:]):
        if b - a <= SHORT_LINE:
            for tok in doc[a + 1:b]:
                prev = doc[tok.i - 1]
                # inside a short line only real end punctuation splits sentences
                tok.is_sent_start = prev.text in {".", "!", "?"} and bool(prev.whitespace_)
    return doc


@Language.component("fix_multi_day")
def fix_multi_day(doc):
    """'$20 Day Pass': the number is a price, not '20-day'. Shrink the span to 'Day Pass' so NER can
    still tag 20 as MONEY."""
    from spacy.tokens import Span

    ents, changed = [], False
    for ent in doc.ents:
        if ent.ent_id_ == MULTI_DAY and ent.start > 0 and doc[ent.start - 1].text == "$":
            start = ent.start + 1 + int(doc[ent.start + 1].text == "-")
            ents.append(Span(doc, start, ent.end, label="PASS_TYPE", span_id="day pass"))
            changed = True
        else:
            ents.append(ent)
    if changed:
        doc.ents = ents
    return doc


@lru_cache(maxsize=1)
def build_nlp():
    """en_core_web_sm + EntityRuler(PASS_TYPE, AMENITY, HOURS_24) before 'ner'. Cached."""
    nlp = spacy.load(MODEL)
    nlp.add_pipe("newline_sentences", before="parser")
    ruler = nlp.add_pipe("entity_ruler", before="ner")
    patterns = []
    for canonical, phrases in PASS_TYPES.items():
        extra = FREE_TRIAL_EXTRA if canonical == FREE else []
        patterns += _phrase_patterns(nlp, "PASS_TYPE", canonical, list(phrases) + extra)
    for canonical, phrases in AMENITIES.items():
        if canonical != H24_AMENITY:
            patterns += _phrase_patterns(nlp, "AMENITY", canonical, phrases)
    patterns += _phrase_patterns(nlp, "HOURS_24", H24_AMENITY, HOURS_24_PHRASES)
    patterns.append({"label": "AMENITY", "id": BASKETBALL, "pattern": [{"LOWER": "basketball"}]})
    patterns.append({"label": "PASS_TYPE", "id": MULTI_DAY, "pattern": [
        {"LIKE_NUM": True}, {"ORTH": "-", "OP": "?"}, {"LOWER": {"IN": ["day", "days"]}},
        {"LOWER": {"IN": ["pass", "passes"]}}]})
    ruler.add_patterns(patterns)
    nlp.add_pipe("fix_multi_day", after="entity_ruler")
    return nlp


# ---------------------------------------------------------------- helpers

def _clean(s: str) -> str:
    return " ".join(s.split())


def _trim(s: str, n: int) -> str:
    s = _clean(s)
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def _empty() -> dict:
    return {"day_pass": None, "prices": [], "pass_types": [], "no_day_pass": False, "amenities": [],
            "hours_text": [], "is_24h": False, "noun_phrases": [], "entity_counts": {}}


def _parse_amount(text: str):
    m = NUM_RE.search(text)
    if not m:
        return None
    try:
        return float(m.group().replace(",", ""))
    except ValueError:
        return None


def _price_spans(doc):
    """Candidate prices: (start, end, amount). MONEY ents, plus CARDINAL/number tokens after '$' or before 'dollars'."""
    out, covered = [], set()
    for ent in doc.ents:
        if ent.label_ == "MONEY":
            amt = _parse_amount(ent.text)
            if amt is not None:
                start = ent.start - 1 if ent.start > 0 and doc[ent.start - 1].text == "$" else ent.start
                out.append((start, ent.end, amt))
                covered.update(range(ent.start, ent.end))
    for tok in doc:
        if tok.i in covered or not tok.like_num:
            continue
        prev_dollar = tok.i > 0 and doc[tok.i - 1].text == "$"
        next_dollar = tok.i + 1 < len(doc) and doc[tok.i + 1].lower_ in {"dollars", "dollar", "bucks", "usd"}
        if prev_dollar or next_dollar:
            amt = _parse_amount(tok.text)
            if amt is not None:
                out.append((tok.i - 1 if prev_dollar else tok.i, tok.i + 1 + int(next_dollar), amt))
    return sorted(out)


def _is_recurring(doc, start: int, end: int) -> bool:
    sent = doc[start].sent
    lo, hi = max(sent.start, start - RECURRING_WINDOW), min(sent.end, end + RECURRING_AFTER)
    for t in doc[lo:hi]:
        if start <= t.i < end or t.ent_type_ == "PASS_TYPE":  # "Monthly Pass" is a pass label, judged by its own price
            continue
        word = t.lower_
        if word in RECURRING_PRICE_WORDS or t.lemma_.lower() in RECURRING_PRICE_WORDS:
            # "no membership required" / "non-membership" does not make the price recurring
            if t.i > 0 and doc[t.i - 1].lower_ in {"no", "without", "non", "-"}:
                continue
            return True
    return False


def _distance(a_start, a_end, b_start, b_end) -> int:
    if a_end <= b_start:
        return b_start - a_end
    if b_end <= a_start:
        return a_start - b_end
    return 0


def _context(doc, start: int, end: int, n: int = 120) -> str:
    sent = doc[start].sent
    lo, hi = max(sent.start, start - 8), min(sent.end, end + 8)
    return _trim(doc[lo:hi].text, n)


def _is_negated(ent, sent) -> bool:
    """Negation scoped to the pass-type entity: 'no day passes', a 'neg' dep on a governing verb, or a phrase."""
    doc = ent.doc
    if ent.start > 0 and doc[ent.start - 1].lower_ in {"no", "without"}:
        return True
    governors = {ent.root.i} | {a.i for a in ent.root.ancestors}
    for tok in sent:
        if tok.dep_ == "neg" and (tok.head.i in governors or abs(tok.i - ent.start) <= 4):
            return True
    return bool(NEG_PHRASES.search(sent.text))


def _hours_snippets(doc, limit: int = 4) -> list[str]:
    out, seen = [], set()
    for sent in doc.sents:
        text = _clean(sent.text)
        has_ent = any(e.label_ in {"TIME", "DATE", "HOURS_24"} for e in sent.ents)
        time_m = TIME_RE.search(text)
        h24 = any(e.label_ == "HOURS_24" for e in sent.ents)
        if not (has_ent or time_m):
            continue
        if not (time_m or h24):
            continue  # DATE-only sentences ("2019", "this month") are not hours
        if not (DAY_RE.search(text) or HOURS_WORD_RE.search(text) or h24 or len(TIME_RE.findall(text)) >= 2):
            continue
        if len(text) > 120:
            anchor = time_m.start() if time_m else 0
            lo = max(0, anchor - 50)
            text = text[lo: lo + 120].strip()
        key = text.lower()
        if key not in seen:
            seen.add(key)
            out.append(text)
        if len(out) >= limit:
            break
    return out


def _noun_phrases(doc, limit: int = 8) -> list[str]:
    counts, first = Counter(), {}
    for chunk in doc.noun_chunks:
        toks = list(chunk)
        while toks and (toks[0].dep_ in STRIP_LEADING or toks[0].is_stop or toks[0].is_punct or toks[0].like_num):
            toks = toks[1:]
        toks = [t for t in toks if not t.is_space]
        if not toks or chunk.root.pos_ == "PRON" or len(toks) > 4:
            continue
        if any(t.like_url or t.like_email or t.like_num or not t.is_alpha for t in toks):
            continue
        words = [t.lower_ for t in toks]
        if all(t.is_stop or w in GENERIC_NP for t, w in zip(toks, words)):
            continue
        phrase = " ".join(words)
        if len(phrase) < 3:
            continue
        counts[phrase] += 1
        first.setdefault(phrase, chunk.start)
    ranked = sorted(counts, key=lambda p: (-(counts[p] * (1 + 0.5 * (len(p.split()) - 1))), first[p]))
    return ranked[:limit]


def _pass_key(ent) -> str:
    """Canonical pass type of a PASS_TYPE entity ('7 Day Pass' -> week pass, '30 Day Pass' -> month pass)."""
    if ent.ent_id_ != MULTI_DAY:
        return ent.ent_id_
    first = ent[0].lower_
    n = WORD_NUMS.get(first)
    if n is None:
        try:
            n = int(float(first))
        except ValueError:
            n = 7
    return "day pass" if n <= 1 else "week pass" if n <= 13 else "month pass"


def _is_weak(ent) -> bool:
    return " ".join(t.lower_ for t in ent) in WEAK_PASS_PHRASES


def _class_priced(doc, s: int) -> bool:
    """'Classes $35': the price is labelled as a class price by the word right before it."""
    return s > 0 and doc[s - 1].lower_ in {"class", "classes"}  # s is the "$" (or the number)


def _segments(doc) -> list[int]:
    """Segment id per token: segments end only at . ! ? or a line break. More robust than parser
    sentences on flattened pricing tables (the parser splits 'RATES Day | Pass: $20')."""
    seg, cur = [], 0
    for tok in doc:
        seg.append(cur)
        if tok.text in SEGMENT_END or "\n" in tok.whitespace_ or (tok.is_space and "\n" in tok.text):
            cur += 1
    return seg


def _before_ok(doc, s_end: int, p_start: int) -> bool:
    """A price before the pass links only if adjacent or joined by 'for a', 'per', '/'."""
    return all(t.lower_ in BEFORE_GAP_WORDS for t in doc[s_end:p_start])


def _is_real_24h(ent) -> bool:
    """'Open 24/7', '24 hour access' count; '24 hours in advance', 'content available 24/7' do not."""
    doc = ent.doc
    if ent[0].lower_ == "open" or (ent.start > 0 and doc[ent.start - 1].lower_ in {"open", "opened"}):
        return True
    lo, hi = max(ent.sent.start, ent.start - H24_WINDOW), min(ent.sent.end, ent.end + H24_WINDOW)
    words = {t.lower_ for t in doc[lo:hi]} | {t.lemma_.lower() for t in doc[lo:hi]}
    if words & H24_REJECT:
        return False
    return bool(words & H24_CONTEXT)


def _has_group_classes(doc) -> bool:
    """A bare 'class(es)' next to a class-type or schedule word ('Boxing Classes', 'classes included')."""
    for tok in doc:
        if tok.lower_ not in {"class", "classes"} or tok.ent_type_ == "PASS_TYPE":
            continue
        nb = [doc[j].lower_ for j in (tok.i - 2, tok.i - 1, tok.i + 1) if 0 <= j < len(doc)]
        if any(w in CLASS_CONTEXT_WORDS for w in nb):
            return True
    return False


def _pass_ok(ent) -> bool:
    if ent.ent_id_ == "drop-in" and ent.end < len(ent.doc):
        return ent.doc[ent.end].lower_ not in DROPIN_REJECT_NEXT
    return True


def _amenity_ok(ent) -> bool:
    if ent.ent_id_ == BASKETBALL and len(ent) == 1:
        doc = ent.doc
        nxt = doc[ent.end].lower_ if ent.end < len(doc) else ""
        prv = doc[ent.start - 1].lower_ if ent.start > 0 else ""
        return nxt not in BASKETBALL_REJECT_NEXT and prv not in BASKETBALL_REJECT_PREV
    return True


def _evidence(doc, seg, ent, s: int, e: int) -> str:
    lo, hi = min(ent.start, s), max(ent.end, e)
    sid = seg[s]
    while lo > 0 and seg[lo - 1] == sid and hi - lo < 30:
        lo -= 1
    while hi < len(doc) and seg[hi] == sid and hi - lo < 36:
        hi += 1
    return _trim(doc[lo:hi].text, 200)


# ---------------------------------------------------------------- main

def _analyze_doc(doc) -> dict:
    res = _empty()
    if len(doc) == 0:
        return res

    res["entity_counts"] = dict(Counter(e.label_ for e in doc.ents))

    pass_ents = [e for e in doc.ents if e.label_ == "PASS_TYPE" and _pass_ok(e)]
    res["pass_types"] = list(dict.fromkeys(_pass_key(e) for e in pass_ents))
    amen = {e.ent_id_ for e in doc.ents if e.label_ == "AMENITY" and _amenity_ok(e)}
    if _has_group_classes(doc):
        amen.add(GROUP_CLASSES)
    res["is_24h"] = any(e.label_ == "HOURS_24" and _is_real_24h(e) for e in doc.ents)
    if res["is_24h"]:
        amen.add(H24_AMENITY)
    res["amenities"] = sorted(amen)

    prices = _price_spans(doc)
    recurring = {(s, e): _is_recurring(doc, s, e) for s, e, _ in prices}

    # 1) Each plausible price belongs to its nearest pass-type entity in the same sentence (so in
    #    "Day Pass: $20 7 Day Pass: $52.19" the $52.19 belongs to the week pass). A price after the
    #    pass ("Day Pass: $20") wins ties over one before it.
    # 2) The day pass is the best (pass rank, weak phrase, distance + class-price penalty) pair
    #    among prices owned by a day-like pass.
    seg = _segments(doc)
    best = None
    day_linked = set()
    order = {ent.start: i for i, ent in enumerate(pass_ents)}
    for s, e, amt in prices:
        if recurring[(s, e)] or not (MIN_DAY_PRICE <= amt <= MAX_DAY_PRICE):
            continue
        same = [p for p in pass_ents if seg[p.start] == seg[s] and (p.end <= s or _before_ok(doc, e, p.start))]
        if not same:
            continue

        def eff(p):
            return _distance(p.start, p.end, s, e) + (BEFORE_PENALTY if e <= p.start else 0.0)

        owner = min(same, key=lambda p: (eff(p) + (2 if _is_weak(p) else 0), order[p.start]))
        key = _pass_key(owner)
        if key == FREE or _distance(owner.start, owner.end, s, e) > MAX_LINK_DISTANCE:
            continue
        if key in DAYLIKE:
            day_linked.add((s, e))
        score = (PASS_RANK.get(key, 3), int(_is_weak(owner)),
                 eff(owner) + (CLASS_PRICE_PENALTY if _class_priced(doc, s) else 0), order[owner.start])
        if key in DAYLIKE and (best is None or score < best[0]):
            best = (score, owner, key, (s, e, amt))

    if best is not None:
        _, ent, key, (s, e, amt) = best
        res["day_pass"] = {"price": amt, "currency": CURRENCY, "pass_type": key,
                           "evidence": _evidence(doc, seg, ent, s, e)}
        day_linked.add((s, e))

    seen_amt = {}
    for s, e, amt in prices:
        if amt <= 0 or amt >= 10_000:
            continue
        kind = "day pass" if (s, e) in day_linked else "recurring" if recurring[(s, e)] else "other"
        if amt in seen_amt:
            if kind == "day pass":
                seen_amt[amt]["kind"] = kind
            continue
        item = {"amount": amt, "context": _context(doc, s, e), "kind": kind}
        seen_amt[amt] = item
    res["prices"] = list(seen_amt.values())[:8]

    # Negation: a non-free pass type in a negated sentence. Only reported when no day-pass price was found.
    if res["day_pass"] is None:
        res["no_day_pass"] = any(
            _pass_key(ent) in NO_PASS_TYPES and _is_negated(ent, ent.sent) for ent in pass_ents
        )

    res["hours_text"] = _hours_snippets(doc)
    res["noun_phrases"] = _noun_phrases(doc)
    return res


def _prep(text) -> str:
    return (text or "")[:MAX_CHARS]


def analyze_text(text: str, nlp=None) -> dict:
    """Analyze one text. Returns the spaCy block of the static JSON contract."""
    nlp = nlp or build_nlp()
    text = _prep(text)
    if not text.strip():
        return _empty()
    return _analyze_doc(nlp(text))


def analyze_many(texts, nlp=None, batch_size: int = 16) -> list[dict]:
    """Analyze many texts with nlp.pipe; output order matches input."""
    nlp = nlp or build_nlp()
    prepped = [_prep(t) for t in texts]
    return [_analyze_doc(doc) if t.strip() else _empty()
            for t, doc in zip(prepped, nlp.pipe(prepped, batch_size=batch_size))]


if __name__ == "__main__":
    import json
    import sys

    data = sys.stdin.read() if len(sys.argv) < 2 else open(sys.argv[1], encoding="utf-8").read()
    print(json.dumps(analyze_text(data), indent=2, ensure_ascii=False))
