# postmarket-2026-12-03 — desk editor

Roundup (wide), 8 slides, postmarket format; next day's 10:00 IST RBI decision is the spine. Freshness checked
against postmarket-2026-12-01, postmarket-2026-12-02, midday-2026-12-02 (the 25-vs-50 deep dive): the session
data, the rotation into pharma and the three stock stories are all new; the RBI is the event, so its preview is
legitimate, but slide 3 must add the session layer, not re-tell the deep dive.

## Picks

| # | Pick | Useful | Fresh | Balanced | Sourced | Safe | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | Cover — "Banks sold off before the RBI spoke." · "3 December · Close" | 2 | 2 | 2 | 2 | 2 | Keep. True at the numbers (Bank Nifty −0.80%, PSU Bank −1.76%, Nifty −0.08%); "before" is timing, not a cause claim. |
| 2 | The close — Nifty, Sensex, Bank Nifty, breadth, VIX | 2 | 2 | 2 | 1 | 2 | Keep. VIX −4.7% under a "banks sold off" cover is the post's best tension; say it. Print only agreed figures: advances 1,767 agree, the decline count does not (1,842 vs 1,824) — show the agreed or none. |
| 3 | Why it moved — RBI 10 am, repo 5.50%, CPI 6.09%, US 10-yr 5.07%, US futures lower, crude, rotation to pharma | 2 | 1 | 2 | 1 | 2 | **Fix.** Crude slipped over 1% today, so it cannot be a reason for the fall; and a poll ~90% for 25 bp is not a "market split". |
| 4 | Sectors — PSU Bank −1.76%, IT −0.77% / Pharma +0.94%, Media +0.78% | 2 | 2 | 2 | 2 | 2 | Keep. The spread is the story; both leaders and both laggards agree across two outlets. |
| 5 | WILD — Happiest Minds +10.0% at ₹308.60 on CCI clearing ITC Infotech's 22.1% | 2 | 2 | 2 | 2 | 2 | Keep. Biggest genuine company move with a real cause (Mint + filing terms). Say the "why" plainly: the buyer pays ₹390 for the first 11%. |
| 6 | Stocks in the news — Cyient, Fortis, Max Healthcare, SBI, UltraTech | 2 | 2 | 2 | 1 | 2 | **Fix.** Cyient's and Fortis's closes rest on Yahoo alone (the second source carries the event, not the close); Max Healthcare's +5.92% has no stated cause. |
| 7 | Flows, world, tomorrow — FII/DII (2 Dec, labelled), rupee ₹92.96, Brent, RBI 4 Dec, US jobs, Fed 8–9 Dec | 2 | 2 | 1 | 2 | 2 | **Fix.** No geopolitics anywhere in the post while the day's oil move has a live cause; Brent is shown without it. |
| 8 | Solo follow — own head + sub from tonight's session | — | — | — | — | — | Keep; must pass `follow.py check` and carry no figures. |

Safe throughout: no buy/sell/target, no "if you hold", polls attributed as polls, flows labelled 2 Dec.

## Changes (3)

1. **Slide 3** — replace the driver block with: "Tomorrow at 10 am the RBI decides. The repo is 5.50% and October
   inflation was 6.09%. Most economists poll a 25 basis point rise; SBI Research and Nomura say 50. Overnight the
   US 10-year was at 5.07% and US futures were down 0.4%." Then: "Banks fell; pharma and healthcare rose." Drop
   crude from this slide (it slipped over 1% today — a lower oil price is not a reason for a selloff) and drop
   "market split 25 vs 50" (the Reuters poll of 61 is about 90% for 25 bp; the 50 bp calls are named). Say the fall
   came "ahead of" the decision, never "because of" it — no source ties the bank move to the policy date.

2. **Slide 6** — Cyient and Fortis: confirm each close on a second published close before the slide is built; if
   not confirmed, cut the level and the % (event only). Remove "Max Healthcare +5.92%" — a 5.9% jump with no stated
   reason is a hole in a slide that promises one plain sentence each; if the hospital pack stays, put it on slide 4
   as one line with Fortis's board meeting. Slide 6 keeps: Cyient ₹1,320.40 +7.7% on the $145 mn European telecom
   deal · Fortis ₹872.75 +8.3% ahead of the 7 Dec board meeting on fundraising · SBI −1.54% and UltraTech Cement
   −1.43%, two of the index's biggest losers as banks and rate-sensitives were sold.

3. **Slide 7** — give Brent its cause: "Brent slipped over 1% to about $94–95 even as US–Iran friction over the
   Strait of Hormuz ran at its highest since the summer; ANZ says it could top $100 even without more escalation,
   if supplies are actually restricted." Keep the FII/DII "2 December" label visible on the slide, and keep the
   closing line "The RBI speaks at 10 tomorrow morning." — no CTA.

## Final

**NOT PASS — 3 fixes.** Format holds (cover · close · why · sectors · wild · stocks · flows/world/tomorrow ·
solo follow; slide 7 closes with no CTA, slide 8 is the only ask, no summary slide); `follow.py check` passes with
the post's own lines; every on-screen figure matches its notes row and the agreed figure; no source named; no
advice. Fixes (exact copy — each keeps the word gate at ≤ 50; re-run `carousel.py` + audit after):

1. **Slide 7** — the Brent line makes the day's geopolitics the *cause of a fall*; the ET wrap says oil slipped
   **despite** US–Iran escalation, so "on" is backwards, and notes row 12 carries no Iran line. Replace
   "Brent slipped to about $94-95 on US-Iran tension." with **"Brent slipped to about $94-95 despite US-Iran
   tension over the Strait of Hormuz."** Add to notes row 12: "US–Iran tension over the Strait of Hormuz at its
   highest since the summer — ET wrap, 3 Dec." Also the RBI time is said twice on the slide: replace "Tomorrow: the
   RBI at 10 am, then US jobs." with **"Tomorrow also brings US jobs."** Leave the closing "The RBI speaks at 10
   tomorrow morning." unchanged. (Slide: 50/50 words.)
2. **Slide 3** — names only the 50 bp camp, so a reader thinks tomorrow's call is expected at 50. Replace
   "Nomura and SBI Research expect a half-point rise." with **"Most economists expect a quarter-point; Nomura and
   SBI Research expect a half-point."** To stay at the 50-word cap, replace "Inflation was 6.09 per cent in
   October." with **"October inflation was 6.09 per cent."** In the caption, "Most economists **poll** a 25 basis
   point rise" → "Most economists **expect** a 25 basis point rise". (Slide: 50/50 words.)
3. **Slide 2** — VIX is a short form with no one-line explanation, and its fall (the post's best tension) is
   missing. Replace "VIX read 15.33." with **"VIX, the fear gauge, eased to 15.33 even as banks fell."** In the
   caption, "India VIX, the fear gauge, fell 4.7% to 15.33." → **"India VIX, the fear gauge, fell to 15.33."**
   (4.7% is one outlet's computation — Upstox 4.73, Yahoo 4.9; the 15.33 level is agreed, the % is not.)
   (Slide: 48/50 words.)

Cold read: slides **2** (an unexplained VIX) and **7** (the backwards Brent cause; the RBI time told twice) lost
it — fixes 3 and 1; every other slide says who, what and when from any slide. The cover's short form "RBI" is the
one exception, accepted as universal.

Ceiling: the cover does not beat the editor's screenprint — the 4× upscale softens its halftone and the crop
closes the original's negative space. What it adds is the idea: the held disc is tomorrow's call, the red field
the selling already on the tape.

Same artist: slides 2–7 stay in the print's two inks, halftone and unprinted stock; slide 8's plate is the follow
furniture, not a new medium. No slide leaves the series.

Noted, not blocking: "Pharma rose farthest." (slide 4) is true of the four sectors shown; notes row 6 has Nifty
Healthcare +1.7%, so it should not be read as the day's farthest gainer, and is not reworded while the four-tile
claim stands.


## Final (round 2)

**PASS.** All three round-1 fixes are on the render and in notes: slide 2 reads "VIX, the fear gauge, eased to
15.33 even as banks fell."; slide 3 reads "Most economists expect a quarter-point; Nomura and SBI Research expect
a half-point." with "October inflation was 6.09 per cent."; slide 7 reads "Brent slipped to about $94-95 despite
US-Iran tension over the Strait of Hormuz." and gives the RBI time once ("Tomorrow also brings US jobs."). Notes
row 12 carries the "despite" wording and the ET wrap source. The caption has no "poll 25 basis points" and no
"fell 4.7%" (VIX is the 15.33 level only); carousel.json and caption.txt agree. No new figure, overclaim or advice
line was introduced; slide 7 still closes with no CTA, slide 8 is the only ask, no summary slide. Cold read: PASS.
Ceiling and same-artist judgements from round 1 stand unchanged.

## Final · 3 December cover revision

Cold read: PASS. The SBI storefront and descending arrow make the bank selloff legible before the headline is read. “Before” gives the sequence of events without claiming that the forthcoming decision caused the fall. The close, policy decision, sector moves, stock news, and next-session setup remain in that order. Slide 3 brings back the fascia beside the policy figures, with the lime follow footer clear. Slide 7 closes on the RBI decision and slide 8 is a solo brand follow. No source outlet or trade advice appears.

The revised cover beats the original on legibility of the subject. The actual bank signage and downward cut make the sector and direction immediate. The halftone, spot inks, and unprinted stock carry through the slides.

**Editorial review requires 3 sourcing fixes.** The revision introduced no new figure and preserved the reader copy. The inherited fact table leaves these figures short of two matching sources. A matching 3 December closing record would clear each item without a copy change.

1. **Slide 2 and caption.** Verify that India VIX closed at 15.33. Row 8 pairs Upstox’s 15.33 with Yahoo’s 15.3125, which rounds to 15.31. If no matching close is available, use the agreed direction with “VIX, the fear gauge, eased even as banks fell.”
2. **Slide 4 and caption.** Verify Nifty Media’s +0.78%. Row 7 pairs Upstox’s +0.78% with DSIJ’s +0.68%. If no matching close is available, show the agreed rise without a percentage or a bar suggesting a precise move.
3. **Slide 6 and caption.** Verify Cyient’s +7.7% and Fortis Healthcare’s +8.3% against independent closing prints. Rows 19–20 give Yahoo’s share closes and Business Standard’s event coverage. The second source for Cyient gives the intraday high, and the second source for Fortis gives the board meeting. If no matching closes are available, keep both stories and omit the stock-move percentages.

The exchange archive timed out in this review. Live snapshots found in search did not establish the closing figures. The visual revision is approved from the desk and the sourcing fixes remain open.

## Final · filmed revision and closing figures

The three sourcing items are resolved. Slide 2 and the caption now show India VIX at 15.31, the NSE close and Yahoo's quote rounded to two decimals. The NSE index close confirms Nifty Media rose 0.78%. The 3 December equity bhavcopy confirms Cyient rose 7.7% from ₹1,225.80 to ₹1,320.40 and Fortis Healthcare rose 8.3% from ₹806.00 to ₹872.75. The 2 December bhavcopy confirms both prior closes. The notes now link the exchange records.

The opening, middle and held cover frames keep the SBI storefront, downward arrow and headline legible. The bank sign on slide 3 connects the selloff to the policy figures. The 15.31 correction is visible on the rendered slide and in the caption. The other reviewed wording and figures match the prior copy.

**Desk-editor verdict: PASS. Cold read: PASS.**
