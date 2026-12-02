"""Tests for nlp/spacy_part.py (owner: spacy-expert)."""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest

from nlp.spacy_part import analyze_many, analyze_text, build_nlp

KEYS = {"day_pass", "prices", "pass_types", "no_day_pass", "amenities", "hours_text",
        "is_24h", "noun_phrases", "entity_counts"}


@pytest.fixture(scope="module")
def nlp():
    return build_nlp()


@pytest.mark.parametrize("text, price, pass_type", [
    ("Day pass $15. Membership $39.99/month.", 15.0, "day pass"),
    ("Drop-in rate: 20 dollars", 20.0, "drop-in"),
    ("Memberships start at $29/mo. Guest passes are $25 per visit.", 25.0, "guest pass"),
    ("Monthly membership $49.99. Day passes are $20 and include towel service.", 20.0, "day pass"),
    ("Week pass $45 or a day pass for $12.", 12.0, "day pass"),
])
def test_day_pass_price(nlp, text, price, pass_type):
    r = analyze_text(text, nlp)
    assert set(r) == KEYS
    assert r["day_pass"] is not None
    assert r["day_pass"]["price"] == price
    assert r["day_pass"]["currency"] == "USD"
    assert r["day_pass"]["pass_type"] == pass_type
    assert len(r["day_pass"]["evidence"]) <= 200
    assert r["no_day_pass"] is False


@pytest.mark.parametrize("text", [
    "Sorry, we do not offer day passes.",
    "We don't sell guest passes at this location.",
    "No day passes. Members only.",
])
def test_no_day_pass(nlp, text):
    r = analyze_text(text, nlp)
    assert r["no_day_pass"] is True
    assert r["day_pass"] is None


@pytest.mark.parametrize("text", [
    "Membership is $39.99 per month with a $49 enrollment fee.",
    "Try us with a free day pass!",
])
def test_no_price_linked(nlp, text):
    r = analyze_text(text, nlp)
    assert r["day_pass"] is None


def test_free_trial_kept_in_pass_types(nlp):
    r = analyze_text("Try us with a free day pass!", nlp)
    assert "free trial" in r["pass_types"]


def test_recurring_price_kind(nlp):
    r = analyze_text("Day pass $15. Membership $39.99/month.", nlp)
    kinds = {p["amount"]: p["kind"] for p in r["prices"]}
    assert kinds == {15.0: "day pass", 39.99: "recurring"}


def test_24h_and_amenities(nlp):
    r = analyze_text("Open 24/7 with sauna, showers and squat racks", nlp)
    assert r["is_24h"] is True
    assert {"sauna", "showers", "squat racks", "24-hour access"} <= set(r["amenities"])
    assert r["amenities"] == sorted(r["amenities"])


def test_hours_text(nlp):
    r = analyze_text("Hours: Monday through Friday 5 am to 11 pm. Saturday 7am - 8pm.", nlp)
    assert r["hours_text"]
    assert len(r["hours_text"]) <= 4


@pytest.mark.parametrize("text", ["", "   ", None])
def test_empty(nlp, text):
    r = analyze_text(text, nlp)
    assert set(r) == KEYS
    assert r["day_pass"] is None and r["prices"] == [] and r["amenities"] == []
    assert r["is_24h"] is False and r["no_day_pass"] is False and r["entity_counts"] == {}


def test_analyze_many_matches_single(nlp):
    texts = ["Day pass $15. Membership $39.99/month.", "", "Open 24/7 with sauna"]
    many = analyze_many(texts, nlp, batch_size=2)
    assert many == [analyze_text(t, nlp) for t in texts]


def test_multiline_pricing_table(nlp):
    text = "Pricing\nMonthly Membership $59/month\nDay Pass $20\nWeek Pass $45\nYour first visit is free!"
    r = analyze_text(text, nlp)
    assert r["day_pass"]["price"] == 20.0
    assert r["day_pass"]["evidence"] == "Day Pass $20"
    kinds = {p["amount"]: p["kind"] for p in r["prices"]}
    assert kinds == {59.0: "recurring", 20.0: "day pass", 45.0: "other"}
    assert {"day pass", "week pass", "free trial"} <= set(r["pass_types"])


# --- rules added after the first evaluation on real pages (generic phrasings, not the eval strings) ---

@pytest.mark.parametrize("text, price, pass_type", [
    # table-like text: each price belongs to the pass name right before it; "N day pass" is not a day pass
    ("RATES Day Pass: $12 3 Day Pass: $30 14 Day Pass: $55", 12.0, "day pass"),
    ("Weekly Pass: $40 Daily Pass: $10 Monthly Pass: $60", 10.0, "day pass"),
    # visitor / single-visit phrasings
    ("Visitor passes are $22 for tourists.", 22.0, "guest pass"),
    ("PRICING 1 MONTH $70 1 WEEK $35 1 VISIT $14 card or cash", 14.0, "day pass"),
    ("Options for a single visit: $17 plus tax.", 17.0, "day pass"),
    # a class-labelled price loses to the gym-access price for the same pass
    ("1 Pass Classes $40 Gym Only $28 valid for 1 week", 28.0, "day pass"),
    # "$20 Day Pass" is a price before a day pass, not a 20-day pass
    ("Single Class $12 $20 Day Pass (unlimited)", 20.0, "day pass"),
])
def test_day_pass_table_rules(nlp, text, price, pass_type):
    r = analyze_text(text, nlp)
    assert r["day_pass"] is not None, r
    assert (r["day_pass"]["price"], r["day_pass"]["pass_type"]) == (price, pass_type)


def test_multi_day_pass_types(nlp):
    r = analyze_text("Day Pass: $12 3 Day Pass: $30 30-day pass: $80", nlp)
    assert r["pass_types"] == ["day pass", "week pass", "month pass"]


def test_footnote_price_not_linked_backwards(nlp):
    r = analyze_text("Gloves rental $5 *Drop-in rates are for visitors only.", nlp)
    assert r["day_pass"] is None


@pytest.mark.parametrize("text, expected", [
    ("Open 24/7 for members.", True),
    ("24 hour access with your key fob", True),
    ("Requests must be sent at least 24 hours in advance.", False),
    ("On-demand videos available 24/7 in our app.", False),
])
def test_24h_context(nlp, text, expected):
    r = analyze_text(text, nlp)
    assert r["is_24h"] is expected
    assert ("24-hour access" in r["amenities"]) is expected


@pytest.mark.parametrize("text, expected", [
    ("We offer boxing classes and yoga classes.", True),
    ("Our coaches teach classes every hour.", True),
    ("Check the class schedule online.", True),
    ("Home About Classes Pricing Contact", False),
])
def test_group_classes_context(nlp, text, expected):
    assert ("group classes" in analyze_text(text, nlp)["amenities"]) is expected


@pytest.mark.parametrize("text, expected", [
    ("Amenities: Sauna, Basketball, Indoor Pool", True),
    ("Famous visitors include basketball players and boxers.", False),
    ("Register for Youth Basketball today!", False),
])
def test_basketball_context(nlp, text, expected):
    assert ("basketball court" in analyze_text(text, nlp)["amenities"]) is expected


@pytest.mark.parametrize("text", [
    "Members get two hours of drop-in child care.",
    "Getting fit won't be a walk in the park.",
])
def test_drop_in_false_positives(nlp, text):
    assert "drop-in" not in analyze_text(text, nlp)["pass_types"]
