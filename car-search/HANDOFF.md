# Porsche search: handoff prompt for a desktop session (Claude in Chrome / Remote Control)

Paste everything below the line into a new Claude Code session started from the Claude desktop app, with Claude in Chrome enabled (so it can browse in my own Chrome as me).

---

I'm shopping for a used Porsche and you're picking up work from an earlier cloud session that couldn't reach most car sites (they block automated access). You can now use my Chrome via Claude in Chrome. Use it to browse normally, as I would. Don't try to defeat bot checks or CAPTCHAs; if a site blocks you or asks for a CAPTCHA, stop and tell me so I can solve it in the browser tab myself.

## About me and the search
- I live near ZIP 21904 (Port Deposit, MD). Willing to buy up to ~200+ miles away or have a car shipped.
- Budget: under $140K. Not buying immediately (waiting on a job outcome), so this is tracking and research.
- The 2030 car (set 2027-01-01): I plan to buy a used 911 for everyday driving in July 2030, with a budget of $125,000 in today's dollars. It can be any base Carrera or Carrera S of model year 2022 to 2026. Judge it on price, with no limit by generation or age. This replaces the earlier target of a 992.2 base Carrera alone.
  - In every monthly report, the "2030 car" part lists every base Carrera and Carrera S of model year 2022 to 2026 that is for sale at $125,000 or less, beside the medians, and not only the cheapest one. Put cars confirmed available with a clean history first, then the rest, each group with the cheapest first. Label Cabriolets, and label any car whose history or availability is unconfirmed. Leave out Targas and cars with a reported or suspected accident.
  - Forecast: the dashboard's "Estimated price of each car in July 2030" table (calculation `forecast2030` in `dashboard/index.html`) recalculates from `sales.csv`. It takes unmodified coupes of the same trim that sold in the last 12 months at exactly the age each car will be in July 2030 (or within one model year of that age where fewer than three sold), and adjusts for how much the newer design cost when new, after inflation. The range is the middle half of the sales within one model year. Cabriolets are left out. The first version used 24 months and always pooled neighboring years, which set most estimates too low because 2025 prices were lower; it was corrected on 2027-01-01. In every monthly run, review the forecast and report how each estimate moved since the month before, which cars are expected to fit $125,000, and how sure the estimate is. Starting point on 2027-01-01 (best guess): Carrera 2022 $93,000, 2023 $106,000, 2024 $107,000, 2025 $116,000, 2026 $119,000; Carrera S 2022 $109,000, 2023 $116,000, 2024 $118,000, 2025 $150,000, 2026 $150,000. Change the new prices or inflation figures in the code only if one proves wrong or 2026 inflation is finalized.
  - A median over $125,000 does not mean that a car doesn't fit. The median is the middle auction price for that year, and cheaper cars can come up.
- Currently drive a 2019 Audi S5. Want Android Auto: only 2022+ 992.1 911s have it from the factory; CarPlay-only cars (991.2, 718) are OK as a fallback with a spare iPhone.
- Candidate models:
  - SCOPE (2026-12-08): model year 2022 or newer only. No GTS of any 911 kind, not even for reference.
  - Frank, January 1, 2027: drop the Carrera T. Keep its rows in the CSVs, add no new ones, and show it nowhere. The dashboard leaves it out through the `DROPPED` list near the top of the script in `dashboard/index.html`. To bring it back, take it off that list and add its two lines to the model picker (`#trimSel`) again.
  - 911 992.1 (2022–2024): Carrera, Carrera 4, Carrera S, Carrera 4S. Favorite so far: base Carrera or Carrera 4.
  - 911 992.2 (2025+): same trims, added 2026-12-08. BaT's 992 trim keyword pages cover both generations; classic.com has /m/porsche/911/992/9922/<trim>/.
  - (991.2 dropped 2026-12-08: all pre-2022.)
  - 718 Cayman / Boxster GTS 4.0, 2022+ (6-cyl only). NO 4-cylinder 718s. NO GT4 / Spyder.
- Hard rule: no cars with any accident, flood, hail, fire, salvage/rebuilt/lemon title or frame/structural damage. A clean title alone isn't enough; I want "no accidents reported" on CARFAX/AutoCheck (CarGurus' history section is acceptable).
- Nice to have: Sport Chrono (dash clock + wheel mode dial), Bose or better audio, front-axle lift.

## How I want answers
- Concise. Tables with ONE row per car. Always include a clickable link for every car, price and claim.
- Sort by most recommended based on value.
- When I ask for options, show only cars confirmed still available. Keep sold ones in the database but hide them.

## Where everything lives
- GitHub repo: ffratrik-byte/retirement-model, branch `ccr-cf6f84a6-fsdz0l`, folder `car-search/`:
  - `listings.csv` – every for-sale listing seen (status: available / unverified / sold / sold_comp; damage_history: clean / reported / suspected / unknown). See README.md for the rules.
  - `sales.csv` – dated auction results (sold price or unsold high bid) per model/trim with source URL.
  - `dashboard/index.html`, `dashboard/style.css` and `dashboard/fonts.css` – source of the dashboard page (redesigned 2027-01-01). Each is stored in the artifact's database as `files/<name>` in the field `text`. `dashboard/index-before-redesign.html` is the page as it was before.
  - `README.md` – column/status definitions.
- Dashboard (Claude artifact, "Data" type): https://claude.ai/artifact/1V3WAF2M3TKW6KmsPGmnst — "Porsche Price Tracker". A section on the 2030 car (each base Carrera and Carrera S of model year 2022 to 2026 compared with $125,000), price-over-time chart per trim (dots + 6-month median), target-price table (12-month median and 25th–75th pct), and best-deals table. It reads the two CSVs as uploaded files via store docs `datasets/sales` and `datasets/listings` (update with the ArtifactData tool: upload new CSV with Artifact `asset: true`, then `update` the dataset doc's `source.url` and `updated` {at, by}, pinned with `if_version`).
- Photos on the dashboard (added 2027-01-01). Frank, January 1, 2027: no drawings of cars. This replaces the sentence in the monthly run's prompt that says a car with no photo keeps the labeled drawing.
  Each car for sale shows one photo from its own listing where there is one. The page finds it by VIN in the artifact's database, in the collection `data/gallery/cars` (one document per car, named by VIN, read through the dataset `photos`). In every monthly run, after `listings.csv` is updated:
  1. For each car that the page shows and that has no document there, or whose document has `example: true` (available, model year 2022 or newer, $140,000 or less), open the car's own listing in the browser and take one exterior photo of the actual car. Three-quarter front views look best. Leave out people and readable private license plates. Don't work around a site that blocks the browser.
  2. Crop it to 640 by 370 pixels, without the site's buttons or banners, and save it as a webp file of about 20 KB or less. Look at the cropped picture before using it.
  3. Upload it to the dashboard as an asset, then write the document `data/gallery/cars/<VIN>` with these fields: `vin`, `listing_url`, `img` (the address the upload returned, which starts with `/_blob/`), `credit` (the seller's name) and `taken` (the date).
  4. For a car that has sold or is no longer listed, delete its document in `data/gallery/cars`. Nothing on the page depends on it.
  5. If a listing has no photo, look once for a real photo of that same car elsewhere, such as the dealer's own site or an earlier listing with the same VIN. Computer-generated pictures from Porsche's configurator don't count.
  6. If there is none, use a real photo of a similar car: the same generation, body style and color, under a free license that allows cropping (Wikimedia Commons is a good source; search for color, model and body style, and wait about a minute if it says "Too many requests"). Check the generation by eye, because some files there are named wrongly. Write the document with the fields from step 3, with the photographer's name as `credit`, and add `example: true`, `shows` (what the photo shows, such as "a red 911 Carrera S Coupe"), `title` (the file's name), `source_url` (its page), `license` and `license_url`. The page then labels the picture "Example photo, not this car" and lists the credit at the bottom. Replace the whole document as soon as the car's own photo is available.
  7. If there is no such photo either, write no document. The card then shows no picture. Never add a drawing.
  8. On 2027-01-01 three cars had no photo of their own and show an example photo: VINs WP0AA2A95NS205061 (red Coupe), WP0CA2A94NS236925 (silver Cabriolet) and WP0CA2A92NS236518 (white Cabriolet).
- Photos on the four-price page (added 2027-01-01). Frank, January 1, 2027: "Add pictures in the same way to the four price page".
  The page is "Porsche: best car at four prices", https://claude.ai/artifact/AkWFR1QBzz5n1aDbkZqMxt (slug `4ef5414d-7502-4be7-b7e3-80f91da71659`). It is an ordinary page made of files, with no database. Each photo is a file beside the page at `photos/<VIN>.webp`, so it does not depend on the seller's site. Keep the page private to Frank.
  1. Each car in the script's `T` list names its photo in the field `photo`, for example `photo:"photos/WP0AB2A95NS220138.webp"`. The line on the picture that says who took it comes from the start of the `seller` field, up to the first comma.
  2. The two cars in the 2025 718 GTS 4.0 section are plain HTML. Each card starts with `<span class="shot"><img src="photos/<VIN>.webp" alt="..." onerror="this.parentNode.remove()"><span class="by">Photo: the seller's name</span></span>`.
  3. When a pick, a runner-up or a 2025 GTS 4.0 car changes, get the new car's photo by steps 1, 2, 5, 6 and 7 of the dashboard photos above (own listing first, 640 by 370 pixels, webp, about 35 KB or less, never a drawing). If the dashboard already has the car, use that same photo. The VIN is on the listing page when `listings.csv` has none.
  4. Read the live page first. Then add the new photo file and the changed `index.html` in one `publish_files` call in patch mode, with the live version as `base_version`. Files must be in the session's working folder. Files that the call doesn't name stay as they are. Or publish the photo file first and change the `T` list with `edit_version`. Never change the `T` list before its photo is there.
  5. In the same call, list in `remove` the photo of a car that the page no longer shows. When only a price or the checked date changes, leave the photos alone.
  6. For a photo of a similar car, name the file after the car for sale all the same, and give the car in `T` the field `example:{shows:"a red 911 Carrera S coupe",by:"photographer",title:"file name",url:"its page",license:"CC BY-SA 4.0",licenseUrl:"license page"}`. The card then says "Example photo, not this car" and shows the credit with its links. In the 2025 GTS 4.0 section, write the same label and credit by hand.
  7. With no photo at all, leave out `photo`. The card then shows no picture.
  8. On 2027-01-01 all ten cars show their own photo.
- Changing the dashboard page: read the live `files/index.html` first and edit that version. Keep links as plain links that open in the same tab, use full plain sentences in headings and labels, and keep the page free of sideways scrolling on a phone. Copy any change back to `dashboard/` in this repo.
- Monthly routine already exists: trigger `trig_017qtWttsN84wCVQCszoyyJr` ("Porsche price tracker monthly", 1st of each month 8:48am ET, fresh cloud session) that appends new sales, rechecks listings, re-uploads both files and reports best deals. Don't create a duplicate.

## What I want you to do now (with browser access)
1. Build a much bigger, more realistic sales history in `sales.csv` (same columns), going back to at least Jan 2023, from:
   - classic.com market pages for each trim (e.g. https://www.classic.com/m/porsche/911/992/9921/carrera/coupe/ , /carrera-4/, /carrera-t/, /carrera-s/, /carrera-4s/, /carrera-gts/; 991.2 under /m/porsche/911/991/9912/...; 718 GTS 4.0 under /m/porsche/718/cayman/gts-40/ and /m/porsche/718/boxster/...).
   - Bring a Trailer completed auctions (bringatrailer.com, search each model, "Sold" results), Cars & Bids past auctions, PCARMARKET results.
   - Record: date, model year, transmission, miles, price, outcome (sold / not sold), venue, location, URL, notes (Modified, Aerokit, etc.). Real values only, never estimates. Deduplicate (same car often appears on several sites).
2. Recheck every `available`/`unverified` row in `listings.csv` in the browser; mark sold ones; fill in color, miles, VIN, Sport Chrono and audio where shown; check CARFAX/AutoCheck/CarGurus history and set damage_history.
3. Find new for-sale cars under $140K for the trims above (Porsche Finder https://finder.porsche.com/us/en-US , dealer sites, CarGurus, Cars.com, Autotrader, classic.com, PCA Mart). Add them to listings.csv.
4. Commit and push both CSVs to `ccr-cf6f84a6-fsdz0l`, upload them to the dashboard and update the dataset docs; then read `data/users/me/check` in the artifact db to confirm the page passes.
5. Reply with: (a) best current deals (available + no accidents), one row per car, sorted by price vs the trim's target, with Car, Color, Miles, Price, Target, vs target, Sport Chrono, Seller, Link; (b) updated target-price table per trim.

## Context from the earlier session (don't redo)
- Current confirmed-available car: 2022 911 Carrera (RWD, PDK), Black/Black, 7,956 mi, $116,995, RP Exotics St. Louis, VIN WP0AA2A94NS205701, clean title and no accidents per CarGurus, appears to lack Sport Chrono, audio unknown: https://rpexotics.com/inventory/2022-porsche-911-rpp-3876
- Many earlier dealer listings turned out sold; the sold ones are marked in listings.csv.
- Earlier targets (small samples): 992.1 Carrera ~$114K, Carrera 4 ~$122K, Carrera T ~$126K, Carrera 4S ~$128K, Carrera S ~$143K; 991.2 Carrera ~$99K, Carrera S ~$105K, Carrera T ~$121K; 718 Cayman GTS 4.0 ~$101K, Boxster GTS 4.0 ~$111K. Auction prices run ~$10–20K under dealer asks.
