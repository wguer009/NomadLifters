# OSM licence (ODbL) and attribution — what Nomad Lifters must do

- OSM **data** is under the **Open Database License (ODbL)**, held by the OpenStreetMap Foundation (docs/wiki text is CC BY-SA 2.0).
- **Attribution is required.** The credit must name "OpenStreetMap" and make clear the data is under ODbL. Recommended approach: the text "OpenStreetMap" linking to **https://www.openstreetmap.org/copyright**. "© OpenStreetMap contributors" is a historical form that is still acceptable.
- Credit must be visible, legible, near the data or where users expect it, and not misleading about OSM's role.
- **Databases/datasets:** credit OSM plus the ODbL text or a link, where users would look (README, or inside the data/metadata).
- **Share-alike:** if you alter/build on the data and distribute a derived database, it must be under the same licence (ODbL).

## Do in this repo
1. Footer on every page + Resources page: `Gym listings © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, available under the ODbL.`
2. In `site/data/*.json` add a top-level `"attribution"` / `"license": "ODbL-1.0"` field and `"source": "https://www.openstreetmap.org/copyright"`.
3. README "Data" section stating the snapshot (and derived JSON) is ODbL.
4. Text scraped from gym websites is **not** OSM data — it is the gyms' content; store only what's needed for NLP, cite the gym URL, and don't republish full pages.

## Sources
- https://www.openstreetmap.org/copyright
- https://osmfoundation.org/wiki/Licence/Attribution_Guidelines
