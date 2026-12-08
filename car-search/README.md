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
