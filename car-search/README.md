# 911 search database

`listings.csv` tracks every 992.1, 991.2 and 718 GTS 4.0 listing found, including sold ones.

`status` values:
- `available` – confirmed for sale on the listing page (see `last_checked`)
- `unverified` – found via search snapshot, not yet confirmed
- `sold` – listing gone or reported sold
- `sold_comp` – completed sale (auction/private), kept as a price benchmark

`damage_history`: `clean` (CARFAX, AutoCheck, or the Cars.com/CarGurus history section shows no accidents and a clean title), `reported`, `suspected`, or `unknown`.
A clean title alone is not `clean`.
A seller's own word is not enough either, so cars from The Mart (the Porsche Club of America's classified ads, added 2027-01-01) are `unknown` until a report has been seen, or `reported` when the seller names an accident, damage or a rebuilt title. Their prices are asking prices and never go in `sales.csv`. HANDOFF.md says how to read the site.

`sport_chrono` and `audio` (Bose, Burmester, or base) are filled from the dealer page or window sticker; blank means not yet checked.

Scope (Frank, 2026-12-08): model year 2022 or newer, no GTS (911 GTS excluded; 718 GTS 4.0 is the only 718). Includes the 992.2 (2025+, family `911 992.2`) as well as 992.1 (2022-24). Targets are per trim and per model year; a year with fewer than three sales falls back to the trim's 2022+ target.

Frank, January 1, 2027: drop the Carrera T. Keep its rows in the CSVs, add no new ones, and show it nowhere. The dashboard skips it through the `DROPPED` list in `dashboard/index.html`, so older Carrera T rows in `sales.csv` and `listings.csv` are there on purpose.

2030 car (Frank, 2027-01-01): the car to buy in July 2030, on a budget of $125,000 in today's dollars, is any base Carrera or Carrera S of model year 2022 to 2026. The choice is made on price, with no limit by generation or age. This replaces the earlier target of a 992.2 base Carrera alone. The dashboard's "These cars cost $125,000 or less today" section lists every one of these cars for sale at $125,000 or less, worked out from `listings.csv` (coupes and Cabriolets, no Targas, no reported or suspected accidents). It also compares the median of each trim and model year with $125,000, using unmodified coupes sold in the last 12 months (24 months where fewer than three sold). The medians leave out cabriolets, including cars whose VIN in the sale link starts `WP0C`, because some of those have no "Cabriolet" note in `sales.csv`.

Recommendations and the dashboard's deals table show only rows that are `available`, `clean`, 2022+, and $140K or less. `unknown` rows stay in the file until their history is checked.

## Price tracker

- `sales.csv` – dated auction results (sold prices and unsold high bids) for 911 992.1, 992.2, 991.2 and 718 GTS 4.0 since Jan 2023, one row per auction, deduplicated across venues. Bring a Trailer directly; Cars & Bids, PCARMARKET and others via classic.com (its free tier only reaches back 12 months, so older non-BaT results are sparse). Source URLs per row.
- `dashboard/index.html`, with `style.css` and `fonts.css` – page source for the Porsche Price Tracker dashboard (https://claude.ai/artifact/1V3WAF2M3TKW6KmsPGmnst). The dashboard reads `sales.csv` and `listings.csv` as uploaded files (datasets `sales` and `listings`), and one photo per car from the dataset `photos`: the car's own photo, or a labeled example photo of a similar car, never a drawing (see HANDOFF.md).
- A monthly routine appends new sales, rechecks listings, re-uploads both files and reports the best clean deals.
