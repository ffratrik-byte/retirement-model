# 911 search database

`listings.csv` tracks every 992.1, 991.2 and 718 GTS 4.0 listing found, including sold ones.

`status` values:
- `available` – confirmed for sale on the listing page (see `last_checked`)
- `unverified` – found via search snapshot, not yet confirmed
- `sold` – listing gone or reported sold
- `sold_comp` – completed sale (auction/private), kept as a price benchmark

`damage_history`: `clean` (CARFAX, AutoCheck, or the Cars.com/CarGurus history section shows no accidents and a clean title), `reported`, `suspected`, or `unknown`.
A clean title alone is not `clean`.

`sport_chrono` and `audio` (Bose, Burmester, or base) are filled from the dealer page or window sticker; blank means not yet checked.

Scope (Frank, 2026-12-08): model year 2022 or newer, no GTS (911 GTS excluded; 718 GTS 4.0 is the only 718). Includes the 992.2 (2025+, family `911 992.2`) as well as 992.1 (2022-24). Targets are per trim and per model year; a year with fewer than three sales falls back to the trim's 2022+ target.

Recommendations and the dashboard's deals table show only rows that are `available`, `clean`, 2022+, and $140K or less. `unknown` rows stay in the file until their history is checked.

## Price tracker

- `sales.csv` – dated auction results (sold prices and unsold high bids) for 911 992.1, 992.2, 991.2 and 718 GTS 4.0 since Jan 2023, one row per auction, deduplicated across venues. Bring a Trailer directly; Cars & Bids, PCARMARKET and others via classic.com (its free tier only reaches back 12 months, so older non-BaT results are sparse). Source URLs per row.
- `dashboard/index.html` – page source for the Porsche Price Tracker dashboard (https://claude.ai/artifact/1V3WAF2M3TKW6KmsPGmnst). The dashboard reads `sales.csv` and `listings.csv` as uploaded files (datasets `sales` and `listings`).
- A monthly routine appends new sales, rechecks listings, re-uploads both files and reports the best clean deals.
