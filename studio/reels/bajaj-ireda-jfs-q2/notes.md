# bajaj-ireda-jfs-q2 — director notes

**Angle.** All three lenders grew their loan books this quarter. Only one turned that into matching profit: Bajaj (book +26%, profit +29%). For IREDA it was book +15%, profit +1%. For Jio Financial, book +154%, profit −51%.
**Visual idea.** Read every lender as a plant. The loan book is the root and profit is the fruit, each drawn against last year's dashed outline of itself. That makes three different-sized companies comparable at a glance.
**Signature.** Orchard, at "Jio: all roots": Jio's root plunges out through the bottom of the frame while the camera pulls back, and its fruit shrinks to a red stub (+154% below the ground, −51% above it). The open loop is "Wednesday votes". Bajaj and IREDA reported after Monday's close and Tuesday was Dussehra, so the market hasn't reacted yet.

## Techniques (cards: x-2112030785037594624 "Subtitle play 1", x-2110086295242625024 "Motion fluidity")
- Small lead-in + big italic serif on the feeling word (fell / just / lagged): P9, T3.
- Phrase camera (low levels) + punch/pull only after counts settle: T4, T7.
- Oversized figure overflows the frame (the Jio root out of the frame on the pull-back): F22 hook, F19 counts land at the end of the spoken figure.

## Line → shot
| line | shot |
|---|---|
| Jio Financial's lending grew 154% / Its profit fell 51% | Taproot (own) + Ambani cameo 0.4–2.2 s |
| The loan book is the root | B-roll: banyan roots (full) |
| Profit, the fruit | Orchard (own) legend |
| Bajaj: roots 26%, fruit 29% | B-roll: Sanjiv Bajaj (full) → Orchard tree 1 |
| IREDA: roots 15%. Fruit, just 1% | B-roll: Gujarat Solar Park (full) → Orchard tree 2 |
| Jio: all roots | Orchard signature (plunge + pull back) |
| Results week: Nifty up 1.2% / All three lagged | B-roll: BKC night (full) → DoorFrame (own) |
| Bajaj and IREDA reported Monday night | HeadlineProof (standfirst highlight, Sanjiv Bajaj face) + inset/chips |
| Dussehra shut the market / Wednesday votes | B-roll: Ravan Dahan (full) → VerdictDay (own) → EndBrand |

## Facts and sources (figures with two sources are in prices.json)
- Article: Mint, Asit Manohar, 20 Oct 2026 — https://www.livemint.com/market/stock-market-news/bajaj-finance-vs-ireda-vs-reliances-jio-financial-top-financial-stock-to-buy-after-q2-results-2026-for-best-returns-11792493516210.html
- **IREDA inconsistency resolved:** ₹891.75 Cr is the **H1 FY27** standalone PAT (+12.1% vs ₹795.68 Cr; Mint's "₹95.68 crore" is a typo). The **Q2** standalone PAT is ₹554.26 Cr vs ₹549.00 Cr (+0.96%, "1%"). The loan book is ₹93,961.30 Cr vs ₹82,012.15 Cr (+14.6%, "15%"). Sources: indianmasterminds.com, scanx.trade. The reel uses the quarter (Q2) so it compares like with like.
- JFS "lending" = Jio Credit gross AUM ₹37,320 Cr, +153.7% (Kotak Neo) / "lending AUM +154%" (Mint).
- Prices: a window from 14 Oct to 19 Oct close (NSE historicalOR API = Yahoo chart API, exact match). Bajaj +0.04%, IREDA −1.78%, JFS −2.28%, Nifty 50 +1.18%.
- "Monday night" = results approved and released after the 19 Oct close (Upstox article 19:12 IST; IREDA board meeting 19 Oct). "Dussehra shut the market": NSE holiday list (api/holiday-master), 20-Oct-2026 Tuesday, Dussehra. "Wednesday" = 21 Oct, first session after the results.
- Not on screen: analyst levels (Mahesh M Ojha, KC Securities) and Anuj Gupta's view. They are opinions, and leaving them off avoids any buy/sell framing.
- IREDA's CMD Pradip Kumar Das retired on 30 Jun 2026; Bijay Kumar Mohanty holds additional charge (egov.eletsonline.com, energetica-india.net). So there is no IREDA face; the IREDA beat is a place (solar park).

## Assets (all Flickr, recorded in assets/sources.json)
- Mukesh Ambani — WEF Davos, flickr.com/photos/worldeconomicforum/8413733321
- Sanjiv Bajaj — WEF 2023, flickr.com/photos/worldeconomicforum/52636861019 (full) and 52636089997 (headline face cutout)
- Gujarat Solar Park — flickr.com/photos/128721081@N04/21136802962
- Banyan roots — flickr.com/photos/kostakis/50540217226
- Bandra Kurla Complex at night — flickr.com/photos/sathish_urs/14115123594
- Ravan Dahan, Ramleela Maidan — flickr.com/photos/santoshmaurya/21766606584
- Unused: Muppandal wind farm (53575829010).
- No logos: Wikipedia/Wikidata is blocked, and the company sites expose no SVG mark. Names are set in type.
- Rajeev Jain and Hitesh Sethia: no photo with a short side ≥ 1200 px found (P4).

## Reel-local devices (for the learner if published)
shots/soil-section.js (background) · shots/sprout.js (caption) · Taproot · Orchard (signature) · DoorFrame · VerdictDay.

## Weak spots (visual pass)
- Estimated timings run long (31.7 s spoken). On the voice pass, cut "Results week:" if the real take is longer than 32 s.
- HeadlineProof sits small inside the inset frame for about 1 s; that is acceptable, but the voice pass could drop the inset.

## Critic loop 1
- Removed broll[0] (Ambani cameo); Taproot anchors.root -> word:lending (root drill and +154% count start at 1.3 s).
- HeadlineProof caption cue 11 chips -> karaoke.
- soil-section: warm umber/ochre filled strata, adjacent-band steps >= 8% luminance, pure function of t.
- Extra: the inset camera move (word:reported) swapped the soil for the dark theme canvas in one frame (hard cut at 27.3 once the soil was bright). Replaced with a push (amt 0.05, dur 1.2). Engine behaviour: rig background in play.js E.rig is not the reel background; worth an engine fix.
- Audit PASS (0 hard cuts, gap 1.49 s, B-roll 26%). Critic loop 2 still to judge.

## T8 rewrite
- [context] narration now plain figures only (Bajaj loans 26 / profit 29; IREDA loans 15 / profit 1; Jio loans up, profit halved). No root/fruit words.
- Orchard anchors moved to loans/profit/halved; "ROOT =" / "FRUIT =" pills in shots/Orchard.js now read "Loans" / "Profit"; Taproot label "Lending". Plant drawings kept.
- Banyan-roots B-roll removed (asset left in assets/, unused). Added Muppandal wind farm cutaway (Jio line); BKC, Sanjiv, IREDA solar, Dussehra re-timed. B-roll 29%.
- Extra push move at "up" to close a 1.54 s content gap. Caption cue styles remapped to 12 cues.

## Critic loop 2
- broll[2]: Muppandal wind swapped for assets/photo-ambani-davos.jpg (kind full, name "Mukesh Ambani", role "Reliance · spun off Jio Financial"), at word:Jio#2-0.3, out word:up-0.1 (15.93-16.90 s). Wind photo unused.
- shots/Orchard.js: keyRoot in at roots[0]-0.05, keyFruit in at fruits[0]-0.05, both out at fruitsEnd[0]+0.2..+0.5 (pure functions of t). Stills at 8.6/10.4 s show both pills.
- Style audit PASS: B-roll 27%, longest gap 1.49 s, 0 hard cuts.
