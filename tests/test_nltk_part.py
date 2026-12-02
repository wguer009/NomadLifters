"""Tests for nlp/nltk_part.py (NLTK part; also runs in the browser via Pyodide)."""
import ast
import os

import pytest

from nlp import nltk_part as N

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.mark.parametrize("text", [None, "", "   ", "\n\n", "...!?"])
def test_empty_text_is_graceful(text):
    out = N.live_analyze(text)
    assert out["tone"] == {"compound": 0.0, "label": "neutral"}
    assert out["vibe_words"] == [] and out["key_phrases"] == []
    assert out["style_tags"] == [] and out["amenities"] == []
    assert out["price_mentions"] == [] and out["token_count"] == 0
    assert N.analyze_text(text)["vibe_words"] == []
    assert N.tokenize(text) == []


def test_analyze_corpus_empty():
    assert N.analyze_corpus([]) == {"vibe_words": [], "key_phrases": []}
    assert N.analyze_corpus(None) == {"vibe_words": [], "key_phrases": []}
    assert N.analyze_corpus([None, ""]) == {"vibe_words": [], "key_phrases": []}


def test_tokenize_joins_hyphens_and_drops_numbers():
    assert N.tokenize("Drop-in at 5AM, $20!") == ["drop-in", "at"]


def test_content_tokens_drops_stopwords_domain_and_short():
    assert N.content_tokens(["the", "gym", "ok", "sauna", "miami"]) == ["sauna"]


@pytest.mark.parametrize("text,expected", [
    ("Day pass $15. Membership $39.99/month.", [(15.0, "day pass"), (39.99, "recurring")]),
    ("Drop-in: 25 dollars", [(25.0, "day pass")]),
    ("Guests welcome for $15/day", [(15.0, "day pass")]),
    ("Plans from $49 per month plus $99 enrollment", [(49.0, "recurring"), (99.0, "recurring")]),
    ("Annual fee $1,200", [(1200.0, "recurring")]),
    ("Water bottles $2", [(2.0, "other")]),
    ("Open 24/7, no prices here", []),
])
def test_price_mentions(text, expected):
    got = [(p["amount"], p["kind"]) for p in N.price_mentions(text)]
    assert got == expected


def test_price_context_window():
    p = N.price_mentions("Day pass $15. Membership $39.99/month.")[0]
    assert "Day pass" in p["context"] and "Membership" not in p["context"]


@pytest.mark.parametrize("text,expected", [
    ("We have squat racks, showers and a sauna", {"squat racks", "showers", "sauna"}),
    ("Open 24/7 with free Wi-Fi", {"24-hour access", "wifi"}),
    ("Dumbbells up to 150 lb and a cold plunge", {"free weights", "cold plunge"}),
    ("Nothing to see", set()),
])
def test_amenity_mentions(text, expected):
    assert set(N.amenity_mentions(text)) == expected


def test_tone_negative_review():
    t = N.tone("Terrible place. Dirty showers, rude staff, broken machines. Never again!")
    assert t["label"] == "negative" and t["compound"] <= -0.05


def test_tone_positive_copy():
    t = N.tone("Friendly coaches and a great, welcoming community!")
    assert t["label"] == "positive"
    assert t["compound"] == round(t["compound"], 3)


def test_style_tags_powerlifting():
    text = ("Powerlifting gym with deadlift platforms, competition bench, squat racks "
            "and barbells. Strength focus. Strongman Saturdays.")
    assert N.style_tags(text)[0] == "powerlifting / strength"


def test_style_tags_need_two_hits():
    assert N.style_tags("We also have one yoga mat.") == []


def test_vibe_words_and_key_phrases():
    text = ("Personal training and group classes. Personal training daily. "
            "Group classes all week, personal training on request.")
    assert N.vibe_words(text, 2) == [["personal", 3], ["training", 3]]
    phrases = N.key_phrases(text)
    assert phrases[:2] == ["personal training", "group classes"] or \
        set(phrases[:2]) == {"personal training", "group classes"}


def test_key_phrases_do_not_cross_punctuation():
    assert "racks showers" not in N.key_phrases("squat racks, showers, squat racks, showers")


def test_analyze_corpus_city_level():
    out = N.analyze_corpus(["Personal training and group classes.",
                            "Group classes, personal training, squat racks."])
    assert "personal training" in out["key_phrases"]
    assert out["vibe_words"][0][1] == 2


def test_live_analyze_keys():
    out = N.live_analyze("Day pass $20. Sauna and showers. Great vibe!")
    assert set(out) >= {"tone", "vibe_words", "key_phrases", "style_tags", "amenities",
                        "price_mentions", "token_count"}
    assert out["price_mentions"][0]["amount"] == 20.0


def test_pyodide_safe_imports():
    """Only stdlib + nltk + common may be imported, and no file I/O."""
    src = open(os.path.join(ROOT, "nlp", "nltk_part.py")).read()
    allowed = {"re", "nltk", "common", "nlp"}
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            mods = [node.module or ""]
        else:
            continue
        for m in mods:
            assert m.split(".")[0] in allowed, m
    calls = {n.func.id for n in ast.walk(ast.parse(src))
             if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert "open" not in calls
    assert "nltk.download" not in src and ".download(" not in src
