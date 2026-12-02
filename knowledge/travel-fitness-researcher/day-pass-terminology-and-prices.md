# Day pass terminology and price ranges (what the NLP must recognise)

## Terms that mean "I can train here once without a membership"
| Term | Typical meaning | Seen at |
|---|---|---|
| **Day pass** | Pay once, use the gym for that day | Gyms (World Gym, Gymbox), campus recs, hotels (ResortPass) |
| **Guest pass** | Often for a *member's guest*; sometimes sold to walk-ins; may require the host to be present | YouFit, Cooper, university recs, YMCA |
| **Drop-in (fee)** | Single class/session at a CrossFit box or studio | CrossFit affiliates |
| **Visitor pass / fitness pass / week pass** | Variants; multi-day passes exist ($65/week example at a CrossFit box, per a blog) | Various |
| "Free trial / first visit free" | Marketing trial, often local residents + sign-up required — **not** a day pass | Chains |
NLP implication: a "$5 guest pass" may only apply when a member brings you → tag pass type and keep the sentence as evidence; don't treat every MONEY near "guest" as a traveler price.

## Price evidence (snapshots; verify per gym, prices change)
| Source | Price | Confidence |
|---|---|---|
| YouFit Miami 72nd St page FAQ | Standard guest pass **$5/visit**; Premium members 50% off; Premium+ bring 1 guest free; guests need valid photo ID | Official page, verified. Unclear whether non-members can buy without a host member — **uncertain** |
| Cooper Fitness Center (Dallas) | Guest day pass **$50**, $25 with a member present | Official page, verified |
| CrossFit drop-ins (blogs: BarBend, Breaking Muscle, Fringe Sport etc. via search) | ~**$20–25** per drop-in; one box $20/day, $65/week | Search summaries of blogs — **unverified** |
| Planet Fitness / LA Fitness day pass | Guide sites claim ~$10–25 for PF; no official figure found; availability varies by club | **Unverified** — low-quality sources disagreed |
| Miami hotel day passes on ResortPass (gym often bundled with pool) | listings ~**$20–$150**, typically $40–150 | Search-result summary of resortpass.com, not page-verified — **uncertain** |
| KUMC group fitness pass | $10 | Search summary — unverified |

Working range for UI/eval sanity checks: **$5–$50 for a gym day/guest pass, ~$20–30 for a CrossFit drop-in; > $60 usually a hotel/resort or spa bundle.** Flag extracted "day pass" prices outside $5–$75 for manual review (heuristic, ours).

## Sources
- https://youfit.com/gyms/miami-72nd-st/
- https://www.cooperaerobics.com/cooper-fitness-center/for-members-only-member-guest-etiquette
- https://www.support.gymbox.com/support/solutions/articles/103000390211-what-is-included-in-a-day-pass-
- https://www.worldgym.com/pensacola/day-pass
- https://www.resortpass.com/s/us/fl/miami/hotel-day-passes?pid=3 (via search summary only)
- https://barbend.com/news/visiting-new-crossfit-gym/ (via search summary only)
- https://www.fringesport.com/blogs/news/9863478-do-it-drop-in-to-a-crossfit-box-while-traveling (via search summary only)
- https://exercisepick.com/how-much-does-planet-fitness-cost-for-one-day/ (low-quality, via search summary only)
- https://www.kumc.edu/academic-and-student-affairs/departments/kirmayer-fitness-center/join-or-visit/guest-policy.html (via search summary only)
