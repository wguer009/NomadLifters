# NLP evaluation: spaCy extraction vs. 30 hand-labeled gyms

*Authors: Judge (`nlp-evaluator`) and Spacey Stacey (`spacy-expert`). Snapshot: `data/raw/` collected 2026-12-02. Labels: `data/eval/labels.json` (rules in `data/eval/README.md`).*

**What is scored.** We score the spaCy fields the app shows travelers: the **day-pass price** (one value per gym; correct when within $1 of gold), whether a **day-pass-type offer is mentioned**, and the **amenity set** (micro-summed over gyms). A wrong price counts as both an FP and an FN. A gym with no gold price and no predicted price is a true negative and is left out of P/R. We report precision and recall separately rather than accuracy, because most pages have no price, and for prices a wrong value hurts the traveler more than a missing one ([precision/recall](https://en.wikipedia.org/wiki/Precision_and_recall), [scikit-learn PRF](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html)). We score the downstream field, not exact spaCy spans, because span F1 penalizes harmless boundary differences like `$15` vs `15` ([spaCy Scorer](https://spacy.io/api/scorer)).

**Sample.** There are 30 gyms: 13 in Miami, 11 in Orlando and 6 in Daytona Beach. Only **7 of the 30 state a day-pass price**, so one gym moves price recall by about 14 points. Treat every price number below as a small-sample estimate.

## Before / after

| Task | Before P | Before R | Before F1 | After P | After R | After F1 |
|---|---|---|---|---|---|---|
| Day-pass price (within $1) | 0.800 | 0.571 | 0.667 | **1.000** | **1.000** | **1.000** |
| Day-pass mention (pass type found) | 0.846 | 1.000 | 0.917 | **0.917** | 1.000 | **0.957** |
| Amenities (micro) | 0.892 | 0.896 | 0.894 | **0.905** | **0.990** | **0.946** |

The counts behind these scores:

| Task | Before TP / FP / FN | After TP / FP / FN |
|---|---|---|
| Day-pass price | 4 / 1 / 3 | 7 / 0 / 0 |
| Day-pass mention | 22 / 4 / 0 | 22 / 2 / 0 |
| Amenities | 181 / 22 / 21 | 200 / 21 / 2 |

Both columns were computed by the same `pipeline/evaluate.py` from a full `pipeline/build.py` run.

**Read the 1.000 with care.** We wrote the rules after reading the errors on these same 30 gyms. There is no held-out split, so this is a development-set score and an upper bound, not an estimate of accuracy on new gyms. As a partial check, we looked at the 92 gyms without labels:
- **Prices:** all 6 extra day-pass prices predicted there are unchanged from before the fixes. Each one is correct when read against its page: Crunch Altamonte Springs and Belle Isle $15, tenthirtythree drop-in $48, Ahana Yoga $35, Sasaki Judo $30, Devotion Yoga $24.
- **Misses:** a regex sweep of the unlabeled pages for "day pass / drop-in / guest pass / per visit … $N" found only one candidate, All-Inclusive CrossFit's "Interested in Drop-In classes? … $49 /month". That is a monthly price, and it is correctly rejected.

The next labeling round should add a held-out set (see Next steps).

## What we changed and why

All of these are general rules. None of them matches an exact string from the labeled pages, and each one has a unit test in `tests/test_spacy_part.py` written with different wording.

### Day-pass price (`nlp/spacy_part.py`)
1. **Each price belongs to its nearest pass label.** Before, every pass type in a sentence could claim any price. On a pricing table this went wrong: in "Day Pass: $20 7 Day Pass: $52.19 30 Day Pass: $73.48" the "Day Pass" inside "30 Day Pass" claimed $52.19.
   - Now each plausible price is assigned to its nearest PASS_TYPE entity, so a price can never be linked across another pass label.
   - A price **after** its label ("Day Pass: $20") wins ties over a price before the next label (a +1.5-token handicap).
   - A price **before** a label links only when it is adjacent or joined by *for / a / per / each / "/"* ("$15 for a day pass"). This stops a footnote like "…belt $10 \*Drop-in rates are…" from being read as a $10 drop-in.
2. **"N-day pass" is not a day pass.** A generic EntityRuler pattern `<number> [-] day(s) pass(es)` maps N=1 to *day pass*, N≤13 to *week pass* and longer to a new *month pass* type. A small `fix_multi_day` component undoes the match when the number is really a price ("Class $20 Day Pass": 20 is MONEY, not "20-day").
3. **Segments instead of parser sentences for linking.** Pages are flattened to one line, and `en_core_web_sm` split pricing tables mid-label ("…RATES Day | Pass: $20", "1 | Pass Classes $35"). Linking now uses segments that end only at `. ! ?` or a line break, and the 30-token linking cap still applies. The spaCy docs note that the parser's sentence boundaries are learned from training text, not from page layout ([linguistic features](https://spacy.io/usage/linguistic-features)).
4. **New single-visit pass phrasings** (in `nlp/common.py`, shared with NLTK):
   - *visitor pass(es)*, *tourist pass* → guest pass;
   - *single visit*, *1 visit*, *per visit*, *single entry*, *1 pass*, *single pass* → day pass;
   - *month pass*, *30-day pass* → month pass.

   The single-visit phrases are "weak": a named pass next to them wins, so in "Guest passes are $25 per visit" the pass type stays *guest pass*.
5. **Gym access beats a class price.** When the same pass lists "Classes $35 … Gym Only $25", a price labeled by the word *class(es)* right before it gets a 15-token penalty. For a lifter the gym-only price is the useful one. A class-only studio still gets its class price, because it has no other candidate.
6. **Recurring-price check.** We keep 4 tokens before the price and narrow the window after it to 3 tokens. Words that are part of a pass label are ignored. So in "Daily Pass: $10 Monthly Pass: $60", the $10 is no longer rejected because of the *next* label's "Monthly".
7. **Only day-like passes become the day pass** (day pass, drop-in, guest pass). Week passes, class packs and month passes stay in `prices` with kind "other", because the label rules say a week pass is not a day pass. A traveler shown "$45 day pass" for a week pass would be misled.

### Amenities and pass mentions
8. **group classes:** a bare *class/classes* now counts only next to a class-type or schedule word ("Boxing Classes", "classes included", "class schedule", "staff conducts classes every hour"). The list is `CLASS_CONTEXT_WORDS` in `common.py`. A lone nav-bar "Classes" still does not count. We also added *group training*, *bootcamp* and *class schedule* as phrases.
9. **24-hour access** is set only when the 24/7 mention is next to *open / access / gym / club / membership / key fob / hours…* and not next to *advance / notice / cancel / online / content / app*. This removes "24 hours in advance", "my 24/7 Fat Burning methods" and "videos available 24/7".
10. **basketball court:** `common.py` now lists only court phrasings. spaCy also accepts a bare "Basketball" in an amenity list, but not "Basketball Players", "Youth Basketball" or "basketball leagues".
11. **New phrasings:**
    - personal training: *private coaching*, *1:1 coaching*, *private lessons*;
    - childcare: *Kids Klub*, *babysitting*, *kids zone*;
    - recovery: *recovery lounge / spaces / area / studio*, *cryotherapy*, *contrast therapy*.
12. **Drop-in false positives:** *drop-in child care* and *walk in the park* are no longer pass types (2 fewer mention false positives).

<!-- AUTO:START -->
### Current scores (generated by `pipeline/evaluate.py`, n = 30 labeled gyms)

| Task | Precision | Recall | F1 | TP | FP | FN |
|---|---|---|---|---|---|---|
| Day-pass price (within $1) | 1.0 | 1.0 | 1.0 | 7 | 0 | 0 |
| Day-pass mention (pass type found) | 0.917 | 1.0 | 0.957 | 22 | 2 | 0 |
| Amenities (micro) | 0.905 | 0.99 | 0.946 | 200 | 21 | 2 |

Day-pass price: 7 correct, 0 wrong/extra, 0 missed, 23 correctly 'not listed'.

Per city (price TP / FP / FN):

- Daytona Beach: n=6, price 1 / 0 / 0
- Miami: n=13, price 3 / 0 / 0
- Orlando: n=11, price 3 / 0 / 0

#### Price predictions that matched gold

- **Synergy Yoga Center**: $30 (drop-in). Evidence: “Options Drop In $30 Intro Week Pass Only $95 Unlimited 1 Month | Special Promo VIP YOGA PASS UNLIMITED - $165 5 Class Packages – $99 15 Clas”
- **Velocity Climbing**: $30 (day pass). Evidence: “content Instagram Facebook-f Tiktok SIGN WAIVER Gift Cards Members Memberships, Passes, and programs FROM DAY PASSES TO CUSTOM CRAFTED EXPER”
- **South Beach Boxing**: $25 (day pass). Evidence: “1 Pass Classes $35 + tax Valid for 1 week Gym Only $25 + tax Valid for 1 week 3 Passes Classes $99 + tax Valid for 1 week Gym Only $72”
- **Iron Religion Gym**: $18 (day pass). Evidence: “card, cash, apple pay 24 hour access 3 6 MONTHS $220 no autopay card, cash, apple pay 24 hour access 6 1 VISIT $18 best for tourists /guests”
- **Orlando Brazilian Jiu-Jitsu**: $20 (day pass). Evidence: “Contact us below for more specific information: DROP-IN RATES (NON-MEMBERS): Fitness Single Class $10 Single Martial Arts Class $20 Day Pass”
- **Crunch Fitness**: $15 (day pass). Evidence: “Day passes at Crunch Orlando Park are $15 and include Base-level access.”
- **Club Fitness**: $20 (day pass). Evidence: “OUR DROP-IN RATES Day Pass: $20 7 Day Pass: $52.19 30 Day Pass: $73.48 (Passes can only be activated during staff hours) FIND US AT:”

#### Price errors (gold vs. predicted)

- none

#### Amenities with errors (TP / FP / FN)

| Amenity | TP | FP | FN |
|---|---|---|---|
| turf | 0 | 5 | 0 |
| cardio | 15 | 3 | 0 |
| group classes | 26 | 2 | 0 |
| personal training | 22 | 2 | 0 |
| platforms | 0 | 2 | 0 |
| recovery | 9 | 1 | 1 |
| yoga | 16 | 2 | 0 |
| basketball court | 5 | 1 | 0 |
| boxing | 7 | 1 | 0 |
| cold plunge | 0 | 1 | 0 |
| crossfit | 3 | 1 | 0 |
| smoothie bar | 4 | 0 | 1 |

#### Amenity errors per gym (missed / extra)

- **Equinox**: missed —; extra ['cold plunge']
- **Thunder Gym**: missed —; extra ['turf']
- **Life Time**: missed ['smoothie bar']; extra —
- **Central Rock Gym**: missed —; extra ['personal training']
- **South Beach Boxing**: missed —; extra ['yoga']
- **CrossFit ARMED**: missed ['recovery']; extra —
- **Crunch Fitness**: missed —; extra ['platforms', 'turf']
- **Hiperfit**: missed —; extra ['group classes']
- **Roper YMCA Fitness**: missed —; extra ['basketball court']
- **Iron Religion Gym**: missed —; extra ['crossfit']
- **YouFit Health Clubs**: missed —; extra ['turf']
- **Orlando Brazilian Jiu-Jitsu**: missed —; extra ['boxing', 'cardio']
- **F45 Training**: missed —; extra ['cardio']
- **Hotworx**: missed —; extra ['group classes', 'personal training', 'recovery']
- **Crunch Fitness**: missed —; extra ['platforms', 'turf']
- **Revive Fitness & Lifestyle Management**: missed —; extra ['cardio']
- **Anytime Fitness**: missed —; extra ['turf', 'yoga']
<!-- AUTO:END -->

## Remaining errors: concrete examples

1. **Crunch Fitness (Miami) +platforms, +turf.** "Train like an Olympian with our Olympic Platforms!" and "HIITZone … featuring indoor turf". The page is Crunch's chain-wide location template, and the labeler judged that these features are not confirmed for this club. spaCy cannot tell chain marketing from location facts. The same problem gives YouFit +turf ("cardio, strength, and turf areas").
2. **Equinox +cold plunge.** The text says "Cold Plunge\*", where the asterisk marks "select clubs". Footnote markers are invisible to our rules.
3. **Iron Religion +crossfit.** The match comes from an SEO keyword list ("Crosstraining orlando, Crossfit orlando, strength gym…"). The label rules explicitly exclude SEO lists, but nothing in the tokens marks them. The same issue gives Hiperfit +group classes, from an SEO link list ("Miami Beach Boot Camp Miami Beach Personal Training…").
4. **South Beach Boxing +yoga.** "…conditioning, Pilates-style training…" matches *pilates*, which maps to the yoga amenity. A "-style" suffix means "like", not "offered".
5. **Orlando Brazilian Jiu-Jitsu +boxing, +cardio.** *MMA* and *Muay Thai* map to boxing, but the labeler counted only the gym's actual programs. "Every session is a mix of cardio, strength…" describes the workout, not cardio equipment.
6. **Roper YMCA +basketball court.** "Members receive discounted rates on basketball, soccer, volleyball" names a sports program, which our next-word filter does not catch.
7. **Life Time −smoothie bar.** The café is named "LifeCafe", a brand name that no phrase list will match. **CrossFit ARMED −recovery**: no recovery phrase is present in the snapshot text, so the gold label may rely on context we cannot see.
8. **Central Rock Gym (Miami) +personal training.** The text says "Private Coaching … Personalized coaching focused on you". The **same text** is labeled *personal training* for Central Rock Boulder Gym (Orlando), so this is a **labeling inconsistency**. Judge recommends relabeling Miami as personal training.
9. **Mention false positives (Arena Combat Sports, Hotworx).** "free trial" refers to trial *classes*. The label rules count only a free one-day or 3-day trial *pass*.
10. **Thunder Gym +turf.** "pushing the sled on the turf" arguably *is* turf on site. We list it as a disputed label rather than a model error.

## Known limits

- **Planet Fitness is invisible.** Its robots.txt disallows our crawler (`robots_disallowed` on 10 pages), so all 10 Planet Fitness gyms have no text. The app must show "not listed — call ahead" for them, even though the chain is a common day-pass option.
- **Coverage.** Only 56 of 122 gyms have usable text (more than 500 characters): 64 have none and 2 have under 500. 13 gyms have a website but yield no text. Causes are robots.txt, 404s, an SSL error, and **JavaScript-only sites** such as Gold's Gym Ormond Beach (56 chars) and ashtanga-orlando (23 chars), which render pricing client-side. No NLP rule can recover text that was never fetched.
- **Chain-wide brand pages.** LA Fitness, Crunch (crunch-fitness-orlando uses crunch.com) and Amped Fitness pages describe the brand, not the location. Amenities like platforms or turf may not exist at a given club (error 1).
- **Single-line page text.** The collector collapses whitespace, so table and heading structure is lost. That structure is what made the price bugs hard, and our segmenter can only use `. ! ?`. Keeping line breaks in `scripts/collect_pages.py` would make linking easier (owner: gym-data-curator).
- **`en_core_web_sm` limits.** Prices written as words ("twenty dollars") are skipped. Its published NER F of about 84 was measured on OntoNotes news and web text, not list-like gym pages, so do not quote it as our accuracy ([spaCy models](https://spacy.io/models/en)).
- **VADER on marketing copy (NLTK part).** A gym's own website is self-promotion, so tone skews positive and does not measure gym quality. Gym jargon also gets the wrong polarity: *free* (+2.3, as in "free weights"), *killer* (−3.3), *pain* (−2.3, as in "no pain no gain"), *no* (−1.2, as in "no contract"). VADER was built for sentence-level social media text ([vaderSentiment README](https://github.com/cjhutto/vaderSentiment); Hutto & Gilbert, ICWSM-14). The UI should label it "tone of the gym's own copy (NLTK VADER)", not a review score. VADER is not scored here because there are no sentiment labels yet.
- **Small, unsplit sample.** n = 30 with 7 prices, and the rules were tuned on it, as explained above.

## Next steps

1. **Held-out set:** gym-data-curator labels 15–20 more gyms that nobody looks at while writing rules, and we report on those separately.
2. **Fix the Central Rock Miami label** (personal training) and decide the turf/platforms policy for chain template pages.
3. **Keep line breaks** in collected text so pricing tables keep their rows.
4. Possible rules, to be tried only against the held-out set: footnote asterisks ("\*select clubs"), detecting SEO keyword lists (runs of "<keyword> <city>"), and "-style" suffixes.
