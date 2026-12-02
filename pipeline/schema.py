"""JSON contract checks for site/data (owner: build-pipeline-engineer; see .claude/skills/static-json-contract)."""

GYM_KEYS = {"id", "name", "city", "lat", "lon", "address", "website", "phone", "osm_hours", "text_chars", "nltk", "spacy"}
NLTK_KEYS = {"vibe_words", "key_phrases", "tone", "style_tags"}
SPACY_KEYS = {"day_pass", "prices", "pass_types", "no_day_pass", "amenities", "hours_text", "is_24h", "noun_phrases", "entity_counts"}
CITIES = {"Miami", "Orlando", "Daytona Beach"}


def validate_gyms(gyms):
    errors = []
    ids = set()
    for g in gyms:
        gid = g.get("id", "?")
        if missing := GYM_KEYS - g.keys():
            errors.append(f"{gid}: missing {sorted(missing)}")
            continue
        if gid in ids:
            errors.append(f"{gid}: duplicate id")
        ids.add(gid)
        if g["city"] not in CITIES:
            errors.append(f"{gid}: unknown city {g['city']}")
        if not (isinstance(g["lat"], (int, float)) and isinstance(g["lon"], (int, float))):
            errors.append(f"{gid}: bad coordinates")
        if missing := NLTK_KEYS - g["nltk"].keys():
            errors.append(f"{gid}: nltk missing {sorted(missing)}")
        if missing := SPACY_KEYS - g["spacy"].keys():
            errors.append(f"{gid}: spacy missing {sorted(missing)}")
        dp = g["spacy"].get("day_pass")
        if dp is not None and not (isinstance(dp.get("price"), (int, float)) and 0 < dp["price"] < 1000):
            errors.append(f"{gid}: bad day_pass {dp}")
    return errors
