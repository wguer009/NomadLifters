# What a traveling lifter needs to know before walking in

Ordered by how often it decides "can I train here today" (ordering is our judgement; each item backed by at least one source below).

1. **Is a day pass / drop-in sold to non-members at all?** Some boxes have stopped accepting visitors; some guest passes need a member host (U. Minnesota: guests must enter/leave with host). → field `pass_types` + evidence sentence.
2. **Price** and what it covers (single day vs week; member-present discount, e.g. Cooper $50 vs $25). → `day_pass_price` (MONEY) + `pass_type`.
3. **Hours** — today's open/close; holiday closures (OSM `opening_hours` + spaCy TIME). Example: YouFit Miami 72nd St lists Mon–Thu 5AM–11PM, Fri 5AM–9PM, Sat–Sun 8AM–6PM.
4. **What to bring:** valid **photo ID** (YouFit, Cooper); **signed liability waiver** (Cooper, KUMC; some let you sign online beforehand, e.g. Seattle YMCA) or health statement (Gymbox); **own lock** (Gymbox lockers need your own combination lock); **own towel** unless included (Gymbox and Texas A&M Rec include towels).
5. **Amenities:** showers, towels, lockers/day lockers, sauna, pool, free weights/squat racks/platforms ("powerlifting zone"), classes. World Gym Pensacola day pass lists full gym, powerlifting cage, turf room, recovery zone, outdoor showers.
6. **Experience rules for drop-ins:** e.g. some CrossFit boxes want ≥ 3 months of training or membership elsewhere; may exclude holidays/special workouts; may be cash-only.
7. **Age rules:** minors typically need a parent/guardian to sign (UToledo); kids' hours restricted (Cooper).
8. **Booking:** many require booking or contacting ahead; some sell passes online only.
9. **Distance / transport** from where the traveler is (near-me sort).

## "Good output" definition for a gym card (proposal)
Name · distance · **"Day pass $X" or "Price not listed — call"** · hours today · 3–5 amenity icons with text · bring: ID / lock / towel · source label (NLTK, spaCy, both) · link to gym site · OSM attribution. Never show a price without the sentence it came from (evidence on tap).

## Uncertain / unverified
- Whether chains (Planet Fitness, LA Fitness, Crunch) sell walk-in day passes in Miami/Orlando/Daytona and at what price — no official source found.
- CrossFit drop-in figures come from blogs, not official CrossFit policy (affiliates set their own).
- Hotel "fitness pass" pricing from ResortPass was not page-verified.

## Sources
- https://youfit.com/gyms/miami-72nd-st/
- https://www.cooperaerobics.com/cooper-fitness-center/for-members-only-member-guest-etiquette
- https://www.support.gymbox.com/support/solutions/articles/103000390211-what-is-included-in-a-day-pass-
- https://www.worldgym.com/pensacola/day-pass
- https://recwell.umn.edu/welcome/membership/guest-passes (via search summary only)
- https://recsports.tamu.edu/member-services/guest-passes/ (via search summary only)
- https://seattleymca.org/node/3664256 (via search summary only)
- https://www.utoledo.edu/studentaffairs/rec/about/policies/minors.html (via search summary only)
- https://www.kumc.edu/academic-and-student-affairs/departments/kirmayer-fitness-center/join-or-visit/guest-policy.html (via search summary only)
- https://crossfitsouthbrooklyn.com/visit/ (via search summary only)
- https://barbend.com/news/visiting-new-crossfit-gym/ (via search summary only)
