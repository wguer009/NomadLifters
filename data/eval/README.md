# Hand labels (`labels.json`)

There are 30 gyms: 13 in Miami, 11 in Orlando and 6 in Daytona Beach (every Daytona gym that has usable text). Each was labeled by reading `data/raw/pages/<id>.txt` on 2026-12-02. The keys are gym ids from `data/raw/gyms.json`.

Rules (label only what the snapshot text says, never outside knowledge):
- `day_pass_price`: the USD price the text states for a single visit or day for a non-member, such as "Day Pass $20", "1 VISIT $18" or "Drop-In $30" (for a class-based studio, the single drop-in class price). It is `null` if the text doesn't state one. A free trial pass is `null`, not 0. Week passes, class packs, guest add-on fees and membership prices are not counted.
- `has_day_pass_mention`: `true` if the text mentions any way for a non-member to visit once: a day pass, drop-in, guest or visitor pass, or a free one-day or 3-day trial pass. Drop-in **child care** does not count.
- `amenities`: a subset of the fixed 23-term vocabulary. A term is listed only when the text names it as offered at the gym or brand page (a class type such as yoga or boxing counts). Incidental words, such as a trainer's bio mentioning swimming, "24 hours in advance" or an SEO keyword list, do not count.

Seven gyms have a stated price. These include south-beach-boxing ($25 "Gym Only" single visitor pass), crunch-fitness-orlando-2 ($15) and club-fitness-daytona-beach ($20).
