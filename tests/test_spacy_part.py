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
