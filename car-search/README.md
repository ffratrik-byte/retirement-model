# 911 search database

`listings.csv` tracks every 992 911 listing found, including sold ones.

`status` values:
- `available` – confirmed for sale on the listing page (see `last_checked`)
- `unverified` – found via search snapshot, not yet confirmed
- `sold` – listing gone or reported sold
- `sold_comp` – completed sale (auction/private), kept as a price benchmark

`damage_history`: `clean` (CARFAX/AutoCheck shows no accidents), `reported`, `suspected`, or `unknown`.
Cars with `reported` or `suspected` damage are excluded from recommendations.

Only `available` (and, until checked, `unverified`) rows with `damage_history` not `reported`/`suspected` are shown when asking for options.

## Price tracker

- `sales.csv` – dated auction results (sold prices and unsold high bids) for 911 992.1, 991.2 and 718 GTS 4.0, one row per auction. Source URLs per row.
- `dashboard/index.html` – page source for the Porsche Price Tracker dashboard (https://claude.ai/artifact/1V3WAF2M3TKW6KmsPGmnst). The dashboard reads `sales.csv` and `listings.csv` as uploaded files (datasets `sales` and `listings`).
- A monthly routine appends new sales, rechecks listings, re-uploads both files and reports the best clean deals.
