# Facts plan · evening-2026-12-17 (evening deep dive, explained, c4)

Source of every figure: `notes.md` keys. Outlet names never on screen (T36). No buy/sell calls. No listed company named as a winner (not sourced to price level).

## Story spine (one fact per beat)

1. **Cover claim:** India closed three trade pacts in six days.
   - pacts_count, reach, trade_timing (3 in 6 days; 30 countries, ~2.5 bn people, ~50 % of world GDP; cite ET-PC, MINT-PC)
2. **Lock-in (the number that matters today):** the three pacts together cover about half of world GDP; the legal text of only one (EU) was signed, on 16 Dec.
   - reach, eu_date. Who: Goyal, Union commerce minister.
3. **What happened, by date:** 12 Dec Canada talks substantially concluded; 14 Dec US first tranche substantially concluded; 16 Dec EU legal documents signed.
   - ca_date, us_date, eu_date. Cite ET-PC, MINT-PC; Canada status NAIR-CA + IBM-CA.
4. **Still unsigned (the honest part):**
   - Canada: concluded, not signed; signing targeted for 2027 (ca_status).
   - US: first tranche; still needs final signatures and domestic legal approvals (us_status; KT-US, BT-US).
   - EU: concluded in January, legal text signed 16 Dec; gains apply only after ratification by both sides (eu_ratify; TP-EU, MONGA). Entry-into-force: no date set; Goyal hoped 2026, Commerce Secretary said early 2027 (eu_into_force).
5. **Who gains: US side (Indian exporters):**
   - us_tariff: extra 17 % on eligible goods.
   - us_exempt: 1,850+ categories (~$16 bn) exempt.
   - us_textiles (~$10 bn textiles & apparel concessions), us_labour (~$30 bn labour-intensive exports), us_gems (preferential treatment, no % given).
   - Mechanism: the 17 % applies to eligible goods only; the rest keep their earlier terms.
6. **Who gains: EU side (Indian exporters):**
   - in_sectors: textiles, apparel, marine, leather & footwear, gems & jewellery named as gaining access (TP-EU, MONGA). No % on screen (all four EU duty % were single-source and are dropped).
   - Mechanism: EU duties on these goods are to go to zero on day one once in force; qualitative only.
7. **What gets cheaper at home (the EU list, the buyer's side):**
   - eu_cars: 110 % → 10 % within a 250,000-vehicle quota (cites BT-EU, TP-EU, ID-EU).
   - eu_wine: 150 % → 20 % (premium) / 30 % (medium).
   - eu_beer: 110 % → 50 %.
   - eu_machinery: up to 44 % → 0 for almost all products.
   - eu_chem: up to 22 % → 0 for almost all products.
   - eu_pharma: 11 % → 0 for almost all products.
   - eu_med: up to 27.5 % → 0 on 90 % of products.
   - eu_processed: up to 50 % → 0 (biscuits, pasta, chocolate).
   - eu_olive: up to 45 % → 0.
   - Mechanism: the cut reaches the importer's landed cost of the goods; in force only after ratification.
8. **Who pays / who faces rivals (possible effect, labelled as possible):**
   - eu_exposure: cheaper EU imports may hit Indian car and drinks makers (MONGA, one outlet). Put on screen only as "analysts warn", or drop the slide line if the planner wants two-source strictness. Recommendation: keep it as "possible", not a measured effect, and mark it so in the slide's own words.
9. **What stays protected:** dairy (MONGA, one outlet, DROPPED from screen); US deal protected list (us_protected: dairy, meat, poultry, maize, cereals, millets, GM foods, fuel ethanol, tobacco; KT-US, BT-US). Use only the US list, labelled "US deal".
10. **Long view (Goyal's target, never a forecast):** India aims at a $30 trn to $35 trn economy by 2047, from about $4 trn today (vision_47; ET-PC, MINT-PC).
11. **Last line:** "Until both parliaments say yes, the EU list is a plan, and the US list is a first tranche."

## Rules for the copy (from notes)

- Figures on screen: only the keys above with two sources. Each % names its base ("cut from 110 %" = the duty before the deal).
- Do not show: US "$500 bn", US prior rate (18/50 %), Canada 97 % lines, US $3 bn auto parts, US $1.8 bn agri, India to US $103 bn, EU 90 %, marine/textile/gems EU %, EU EV cut date, car price cap, services sub-sector counts.
- The EU pact was concluded 27 Jan 2026 and legal text signed 16 Dec: say both, once.
- Canada: "talks concluded" is not "signed". Keep the word "concluded" for Canada and the US.
- Last-line wording as in item 11, unless the storyteller finds a better one that keeps the same facts.

## Not done (planner to decide)

- No `carousel.json` copy written (this stage does not write it).
- Pop-wit: skipped (pop culture shelf empty). Artwork: none picked (candidates only).
- Listed companies: no price beat planned; a stock-level slide would need its own two-source prices.json (NSE and Yahoo `.NS`).
- The `facts-plan.md` file name is my choice: `engine/edition.py` has no facts-plan writer or reader (only `shared_facts`, for the research flag). Nothing reads this file yet.
