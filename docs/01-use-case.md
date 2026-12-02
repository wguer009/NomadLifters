# 01 — Use case: Nomad Lifters

## Users
"Nomad lifters": people who train regularly but are temporarily away from their home gym — remote workers on the move, people traveling for work, vacationers, visiting family, students home for break. They will **not** sign a membership for a few days. They want a **day pass** (also called drop-in, guest pass, or day rate).

## Questions they ask
1. Which gyms are near where I am staying?
2. Is it open now / what are the hours?
3. Does it sell a day pass, and how much is it?
4. Does it have what I need (squat racks, free weights, showers, lockers, towels, sauna, pool, classes)?
5. What kind of gym is it (big-box, powerlifting, CrossFit box, boutique studio, yoga) and what's the vibe?

## Why this is an NLP problem
Map data (OpenStreetMap) gives the name, location and sometimes hours. Everything else — price, pass type, amenities, style — is written in free text on the gym's own website, in inconsistent formats: "Day Pass $20", "Drop-in: 25 dollars", "Guests welcome for $15/day", "open 24/7", "5AM–11PM Mon–Fri". Turning that text into structured fields is **information extraction**, and describing the gym's character is **text summarization by frequency/collocation and sentiment**.

## What the app shows (and which library does it)
| Feature | Library |
|---|---|
| Day-pass price, other prices, pass type (day / week / guest / drop-in) | **spaCy** (MONEY/CARDINAL entities + EntityRuler for pass types, linked by sentence and dependency proximity) |
| Hours from text (TIME/DATE entities, "24/7") when OSM has none | **spaCy** |
| Amenities (sauna, showers, squat racks…) | **spaCy** EntityRuler (phrase patterns, lemma-insensitive) |
| Key noun phrases ("Olympic lifting platforms", "turf area") | **spaCy** noun chunks |
| Vibe words (top non-stopword words) and key phrases (bigram collocations) | **NLTK** (tokenize, stopwords, FreqDist, BigramCollocationFinder) |
| Tone of the gym's own copy (welcoming vs. salesy/strict) | **NLTK** VADER |
| Gym style tags (powerlifting, CrossFit, boutique, big-box, yoga, boxing) | **NLTK** token-keyword scoring |
| "Check any gym" live box: paste a gym page or a review and get sentiment, vibe words, amenities and price mentions instantly | **NLTK in the browser** (Pyodide) |
| "Near me" sorting and hours from OSM | plain JavaScript (not NLP; clearly labeled) |

## What "good" looks like
- A traveler in Daytona Beach can see, in under a minute, the 5 closest gyms with a day-pass price (or an honest "price not listed — call ahead").
- Every result says which library produced it.
- Known errors are documented, not hidden (see `reports/`).
