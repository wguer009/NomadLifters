"""Shared pytest setup: vendored NLTK data (never download) and repo root on sys.path."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["NLTK_DATA"] = os.path.join(ROOT, "nltk_data")
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import nltk  # noqa: E402  (after NLTK_DATA is set)

_data = os.path.join(ROOT, "nltk_data")
if _data not in nltk.data.path:
    nltk.data.path.insert(0, _data)
