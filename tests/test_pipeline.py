"""QA (Rex): JSON contract checks for the sample fixtures and, if present, the real build output."""
import json
from pathlib import Path

import pytest

from pipeline.schema import validate_gyms

ROOT = Path(__file__).resolve().parent.parent


def test_sample_fixture_matches_contract():
    gyms = json.loads((ROOT / "site/sample/gyms.json").read_text())
    assert validate_gyms(gyms) == []


@pytest.mark.skipif(not (ROOT / "site/data/gyms.json").exists(), reason="run pipeline/build.py first")
def test_built_data_matches_contract_and_labels_libraries():
    gyms = json.loads((ROOT / "site/data/gyms.json").read_text())
    assert len(gyms) > 50
    assert validate_gyms(gyms) == []
    assert {g["city"] for g in gyms} == {"Miami", "Orlando", "Daytona Beach"}
    assert any(g["spacy"]["day_pass"] for g in gyms), "spaCy should find at least one day-pass price"
    assert any(g["nltk"]["vibe_words"] for g in gyms), "NLTK should produce vibe words"


@pytest.mark.skipif(not (ROOT / "site/data/cities.json").exists(), reason="run pipeline/build.py first")
def test_cities_summary():
    c = json.loads((ROOT / "site/data/cities.json").read_text())
    assert set(c["cities"]) == {"Miami", "Orlando", "Daytona Beach"}
    assert "OpenStreetMap" in c["attribution"]


def test_browser_assets_present_after_build():
    if not (ROOT / "site/data/gyms.json").exists():
        pytest.skip("run pipeline/build.py first")
    for rel in ["py/common.py", "py/nltk_part.py", "nltk_data/corpora/stopwords.zip", "nltk_data/sentiment/vader_lexicon.zip", "live.js", "resources.html"]:
        assert (ROOT / "site" / rel).exists(), rel
