# market-top5-nov26: notes (storyteller, 26 Nov 2026, facts read 12:30–12:40 IST)

Status: facts locked · carousel copy drafted (no script, no VO)
Input: news/inbox/market-top5-nov26 (meta.json notes, article.md = the 12:22 Top 5 now brief, leads/01–05.md) + the Mint, ET and NSE pages listed in the facts table.
Source rule for this post (editor 2026-11-26): Mint, ET and primary sources only; every on-screen figure on two of those pages. Never named or shown on a slide (T36): everything below is for the record only.
Market is live (Thursday 26 Nov, open): on-screen numbers are settled ones (Wednesday 25 Nov closes, proposal terms, announced stake sales) or carry their time.

## Brief
- STAKE: the Nifty, and any Nifty fund you hold, is up 12% this month and 2.1% short of its record; five things today decide whether it gets there or gives some back.
- QUESTION: what stands between Wednesday's rally and the record?
- ANGLE: foresight / checklist. Wednesday's rally stood on foreign money and cheap oil; overnight oil turned and Washington moved.
- AUDIENCE: Indian retail investors and traders checking the market at lunch on a live day.
- LENS: two of the five are about the whole market (oil, the US tariff), three are about where money is moving (gold, two parent companies, foreign buyers).
- LAST LINE: The record is 2.1% away. Watch oil and Washington first.
- CTA: Save this, and check at 3:30 pm which of the five moved the market.
- FOLLOW: `big-calm` ("When markets shake, we show the numbers." / "Follow Rupee Mechanics for calm, clear takes on the big days."), top of `engine/follow.py suggest`.

## Hooks (cover, ≤ 10 words, claim + tension word)
1. **Five things could stop the Nifty before its record.** (9 words; tension "stop", "before") **KEPT**: names the subject (Nifty), the stake (the record, 2.1% away), and leaves the gap (which five, which one first). It fits all five points, because each one is a test for the rally.
2. "Cheap oil built Wednesday's rally. Oil just turned." (8 words): sharper, but it only covers point 3 and has no tension word from the list.
3. "The Nifty's best month in years faces five tests." (9 words): "best month since April 2020" is only "on course" until 30 Nov, so the claim would be ahead of the facts.
Ledger: hook opening "five things could", CTA "save this and check…", last line "the record is…" are all unused in studio/ledger/storyteller.json.

## Structure
HOOK: Five things could stop the Nifty before its record.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (proof): The Nifty is 2.1% short of its record high. It closed Wednesday at 25,819, up 1.85% in one day.
BODY 1 — insight: the month's 12% climb is foreign money in big companies; smaller companies sat Wednesday out, and the climb stalled just under 26,000.
REHOOK 1: After the close, Washington moved.
BODY 2 — insight: the 25% US tariff is a proposal with hearings in January, and it hits goods, not software, so Indian IT shares rose on Thursday.
REHOOK 2: The tariff is months away. The oil bill is due now.
BODY 3 — insight: cheap oil was one of Wednesday's two supports, and it has already turned back near $95, which leans on the rupee.
REHOOK 3: The same night, gold hit its lowest level in over a year.
BODY 4 — insight: gold fell on hot US inflation and bounced anyway; silver bounced harder, and analysts still call it a bounce, not a turn.
REHOOK 4: The last test is closer to home: two parent companies are selling.
BODY 5 — insight: for LG the sale is forced by a rule, not by the business; Schaeffler's is reported, not yet announced by the company.
CLOSING: The record is within reach. Watch oil and Washington first.  (Claude 2026-11-26: "2.1%" lives on slide 2 only — one number, one place)
CTA: Save this, and check at 3:30 pm which of the five moved the market.

Slides: 1 cover (HOOK) · 2 point 1, markets (LOCK-IN + BODY 1, densest, ends on REHOOK 1) · 3 point 2, tariff (BODY 2 → REHOOK 2) · 4 point 3, oil (BODY 3 → REHOOK 3) · 5 point 4, gold (BODY 4 → REHOOK 4) · 6 point 5, parent stake sales (BODY 5) · 7 receipt + CLOSING + CTA (`receipt: true`, second-last) · 8 solo follow slide (`big-calm`).
Hook and rehook sentences must reach the slides word for word (engine/carousel.py "Script rulebook" check).

## Slide copy (full sentences, ≤ 16 words each; [ids] = facts table rows)
**1 cover.** Kicker: Thursday, 26 November · five things. Title: Five things could stop the Nifty before its record. [N3]

**2 · 1 of 5: the market.**
- The Nifty is 2.1% below its record high. [N3]
- It closed Wednesday at 25,819, up 1.85% in one day. [N1]
- It has gained 12% this month, as foreign investors bought at a record pace. [N4, N6]
- Big companies did the lifting. The index of smaller companies slipped on Wednesday. [N7]
- Wednesday's climb stalled at 25,951. Analysts are watching 26,000. [N2, N8]
- After the close, Washington moved.

**3 · 2 of 5: the US tariff.**
- The US has proposed a tariff of up to 25% on Indian goods. [T1]
- If India signs a trade deal, the rate is capped at 17%. [T1]
- It is a proposal, not a law yet. Hearings start on 25 January 2027. [T3, T4]
- India rejects the US charge that it makes more than it can sell. [T5]
- Some goods are exempt, and software is not a good: Indian IT shares rose on Thursday. [T6, T7]
- The tariff is months away. The oil bill is not.

**4 · 3 of 5: oil.**
- Brent, the global oil price, fell below $90 a barrel earlier this week. [C1]
- By 8 am on Thursday it was back near $95. [C2]
- Attacks on Saudi oil sites revived fears that supply could be cut. [C3]
- Cheap oil helped Wednesday's rally. India buys most of its oil abroad. [C5, C4]
- Dearer oil weighs on the rupee and on prices at home. [C4]
- The rupee gained 2.9% against the dollar in November, then slipped on Thursday morning. [R1, R3]
- The same night, gold hit its lowest level in over a year.

**5 · 4 of 5: gold and silver.**
- Gold fell below $3,500 an ounce on Wednesday, for the first time since September 2025. [G1, G2]
- Hot US inflation data made a US rate rise next month look likely. [G3]
- On Thursday morning, MCX gold touched ₹1,23,673 for 10 grams. [G4]
- MCX silver touched ₹1,48,336 a kilo, and bounced harder than gold. [G5, G6]
- Analysts still call it a bounce, not a turnaround. [G7]
- The last test is closer to home: two parent companies are selling.
(MCX = India's commodity exchange; say it once in small type.)

**6 · 5 of 5: two parents selling.**
- LG Electronics plans to sell up to 2% of LG Electronics India by 31 December. [B1]
- That cuts its stake from 85% to 83%. [B1]
- The reason is a rule: the public must hold at least 25% of a listed company. [B2]
- Schaeffler AG is reported to be selling up to 6% of Schaeffler India. [B4]
- That reported sale is worth about ₹3,188 crore. [B4]
- For LG, the reason is a rule, not the business.

**7 receipt (second-last).** Thursday, 26 November, in five lines:
- The Nifty closed at 25,819 on Wednesday, 2.1% below its record. [N1, N3]
- The US proposes a 25% tariff, or 17% with a deal. [T1]
- Oil is back near $95 a barrel. [C2]
- Gold broke below $3,500, then bounced on Thursday. [G1, G4]
- LG's and Schaeffler's parents are selling Indian shares. [B1, B4]
- Closing: The record is 2.1% away. Watch oil and Washington first.
- CTA: Save this, and check at 3:30 pm which of the five moved the market.

**8 follow (solo).** When markets shake, we show the numbers. / Follow Rupee Mechanics for calm, clear takes on the big days.

No buy/sell/hold line anywhere. Analyst levels (26,000; "bounce, not a turnaround") are the analysts' views, said as theirs.

## Facts table (every on-screen figure: two pages from Mint / ET / primary)
| id | On screen | Value as read | Source A | Source B | Note |
|---|---|---|---|---|---|
| N1 | Nifty closed Wednesday at 25,819, up 1.85% | 25,819.25 · +469.60 · +1.85% (25 Nov) | NSE ind_close_all_25112026.csv (primary) | Mint, "Nifty recovers Monday's losses…" 25 Nov 20:48 + "Stock market outlook today, 26 Nov" 06:38; ET "Stocks in news: LG Electronics, HDFC Bank…" 26 Nov 06:00 (470 pts, 1.85%, 25,819) | settled close |
| N2 | climb stalled at 25,951 | intraday high 25,951.65 (25 Nov) | NSE ind_close_all_25112026.csv | Mint outlook 26 Nov + Mint "Nifty recovers…" ("just 48 points short" of 26,000) | |
| N3 | 2.1% below its record high | record 26,373.2 (intraday high, 5 Jan 2026); (26,373.2 − 25,819.25) / 26,373.2 = 2.10% (or +2.15% to get there) | NSE ind_close_all_05012026.csv, High = 26,373.2 | Mint "Nifty recovers…" ("previous peak of 26,373.2 scaled in January"; "5 January record high of 26,373.2") | computed by us from the two values; "record high" = intraday high |
| N4 | gained 12% this month | 23,053.10 (30 Oct, last October session) → 25,819.25 = +12.0% | NSE ind_close_all_30102026.csv + 25112026.csv | Mint "Indian shares set to extend gains…" 26 Nov 08:40 ("climbed 12% this month") + Mint "Nifty recovers…" ("gaining 12%"); ET "Rupee scales 8-month high…" 25 Nov ("best monthly gain since April 2020") | 31 Oct 2026 was a Saturday |
| N6 | foreign investors bought at a record pace (words) | record November FPI buying | Mint (Reuters) "Indian shares set to extend gains…" ("a record $15.16 billion this month") | ET (Reuters) "Rupee scales 8-month high…" ("a record $14.28 billion… so far this month") | dollar totals differ by cut-off date → no number on screen |
| N7 | smaller companies slipped Wednesday (words) | Nifty Smallcap 250 −0.18% (NSE) | NSE ind_close_all_25112026.csv | Mint "Nifty recovers…" ("fell 0.26%") | the two % disagree → words only |
| N8 | analysts are watching 26,000 | resistance near 26,000 | Mint "Indian shares set to extend gains…" ("26,000 can act as a key resistance level… two analysts said") | ET "Stocks in news…" 26 Nov ("26,000 is the next psychological resistance level") | analysts' view, said as theirs |
| T1 | up to 25% on Indian goods; 17% with a trade deal | 25% / 17%, proposed 25 Nov by USTR Jamieson Greer | Mint "US proposes extra tariffs of up to 25% on Indian goods, 17% after trade deal" 25 Nov 23:17 + Mint "India rejects US' structural excess capacity allegations…" 23:45 | ET "US to cap India tariff at 17% if trade deal is reached, USTR clarifies" 26 Nov 06:25 + ET rupee 10:54 | settled proposal terms |
| T2 | (14 economies, if used) | 14 | Mint (both tariff pages) | ET "US to cap India tariff at 17%…" | |
| T3 | hearings start 25 January 2027 | comments due 5 Jan 2027; hearings from 25 Jan 2027 | Mint "US proposes extra tariffs…" | ET "US tariffs may hurt India less than feared…" 26 Nov 12:04 | |
| T4 | a proposal, not a law yet | not in effect | Mint "US proposes extra tariffs…" ("does not mean that the proposed additional tariffs have already come into effect") | ET "US tariffs on India: What a proposed 25% Trump levy means…" 26 Nov 10:25 ("proposals, with public comments and hearings scheduled before any implementation") | |
| T5 | India rejects the US charge | commerce ministry: no structural excess capacity "in any sector" | Mint (both tariff pages, statement quoted) | ET "US to cap India tariff at 17%…" | |
| T6 | some goods are exempt (words) | USTR: "with exemptions for certain goods" | Mint "US proposes extra tariffs…" (USTR quote) | ET "US tariffs may hurt India less than feared…" (electronics, pharma, energy excluded) | sector names are ET-only → not named on screen |
| T7 | Indian IT shares rose on Thursday (words) | Mint: IT up to 4% early; ET: Nifty IT up over 2% | Mint "TCS, Wipro, Infosys to HCL Tech shares: Why are Indian IT stocks skyrocketing…" 26 Nov 11:44 | ET market live blog 26 Nov (standfirst, updated 12:34) | live % differ → words only |
| C1 | Brent fell below $90 earlier this week | below $90 | Mint "Nifty recovers…" ("a decline in Brent crude prices to below $90 a barrel") | ET "Oil Price Today (November 26): Brent crude rises to $95…" 07:43 ("briefly fallen below $90 earlier this week") | |
| C2 | back near $95 by 8 am Thursday | $94.66 at ~7:30 am IST; $94.7 at 8:01 am IST | ET "Oil Price Today (November 26)…" | Mint (Reuters) "Indian shares set to extend gains…" 08:40 | later ET readings: $95.34 (+0.77%) in the 10:54 rupee story, "above $95" in the 10:50 bonds story: ET-only, so the slide says "near $95" with the 8 am stamp |
| C3 | attacks on Saudi oil sites | Houthi attack on Saudi Arabia's largest refinery / Ras Tanura export hub | Mint (Reuters) "Indian shares set to extend gains…" | ET "India bonds tumble as Brent tops $95…" 10:50 + ET "Oil Price Today…" | |
| C4 | India buys most of its oil abroad; dearer oil weighs on the rupee and prices | | ET "India bonds tumble…" ("imports most of its crude… downward pressure on the rupee… domestic inflation") | Mint (Reuters) "Indian shares set to extend gains…" ("import-dependent India"); Mint gold live (weaker rupee) | general fact |
| C5 | cheap oil helped Wednesday's rally | softer crude among Wednesday's drivers | Mint "Top stocks to watch today…" 08:21 + Mint outlook 26 Nov | ET "Rupee scales 8-month high…" ("surged on Wednesday… on lower oil prices") | |
| R1 | rupee gained 2.9% in November | +2.9% month to date | Mint (Reuters) "Indian shares set to extend gains…" ("helping lift the rupee 2.9%") | ET (Reuters) "Rupee scales 8-month high…" ("gains in November up to 2.9%") | |
| R2 | (Wednesday close, if used: about 92.2 per dollar) | 92.23 (Reuters) / 92.20 (PTI, interbank) / 92.2337 (Bloomberg) | ET "Rupee scales 8-month high…" (92.23) + ET rupee 10:54 (92.20) | Mint (Reuters) ("$1 = 92.2300 Indian rupees") | not on the planned slides |
| R3 | rupee slipped on Thursday morning (words) | 92.40 early (ET) | ET "Rupee falls 20 paise to 92.40…" 10:54 | Mint gold live 26 Nov ("put the Indian Rupee under pressure during the early morning session") | 92.40 is ET-only → no number |
| G1 | gold below $3,500 an ounce Wednesday, first time since Sept 2025 | spot gold | Mint "With 67% returns in 2026, MCX share price gains 3%…" 09:57 | ET "Gold extends losses as hot US inflation cements Fed hike bets" 07:35 + ET "MCX gold prices jump Rs 2,600/10 gm…" 11:31 | |
| G2 | lowest level in over a year | MCX gold lowest in more than a year; spot gold more-than-one-year low | Mint "MCX gold plunges ₹4,420/10g…" 25 Nov 21:57 | ET "Gold extends losses…" | |
| G3 | US rate rise next month looks likely | hot US inflation (PCE 3.8% in Oct) → December hike priced in | Mint gold live + Mint MCX-share story + Mint "MCX gold plunges…" | ET "Gold extends losses…" + ET "MCX gold prices jump…" (CME FedWatch: December hike fully priced) | |
| G4 | MCX gold touched ₹1,23,673 for 10 grams (Thursday morning) | Dec futures | Mint gold live ("intraday high of ₹1,23,673 within a few minutes of the Opening Bell") | ET "MCX gold prices jump Rs 2,600/10 gm…" ("gained Rs 2,600 to Rs 1,23,673 per 10 grams") | a morning high, not a close: the slide says "touched" and "Thursday morning" |
| G5 | MCX silver touched ₹1,48,336 a kilo | Dec futures | Mint gold live (intraday high ₹1,48,336) | ET "MCX gold prices jump…" ("rose by Rs 6,000 to Rs 1,48,336 per kg") | same |
| G6 | silver bounced harder than gold (words) | Mint: ~3.2% vs ~1.2%; Mint 9:13 am: 2.73% vs 1.20%; ET: 4% vs 2% | Mint gold live + Mint MCX-share story | ET gold live blog headline 26 Nov | % differ by time → words only |
| G7 | analysts still call it a bounce, not a turnaround | Ponmudi R (Enrich Money): "The bias remains cautious"; Manoj Kumar Jain (Prithvi Finmart): neither metal "showing clear signs of a trend reversal" | Mint gold live | ET "MCX gold prices jump…" | views, said as theirs; no level calls on screen |
| B1 | LG plans to sell up to 2% of LG Electronics India by 31 Dec; stake 85% → 83% | 13,575,447 shares (Mint: 13.58 million) | Mint "LG Electronics shares to be in focus as promoter to sell 2% stake…" 25 Nov 19:31 | ET "LG Electronics India promoter to sell up to 2% stake…" 25 Nov 17:34 + ET 26 Nov 01:38 + ET 26 Nov 08:55 | both cite the company's 25 Nov exchange filing |
| B2 | the public must hold at least 25% of a listed company | minimum public shareholding 25% | Mint LG story ("typically 25%") | ET 26 Nov 01:38 ("a minimum public shareholding of 25%") | |
| B4 | Schaeffler AG reported to be selling up to 6% of Schaeffler India, about ₹3,188 crore | | Mint "Schaeffler India block deal…" 25 Nov 18:46 + Mint "Top stocks to watch today…" (both citing a CNBC-TV18 report from sources) | ET "Stocks in news…" 26 Nov 06:00 ("reports… up to a 6% stake… reportedly valued at around Rs 3,188 crore") | reported, not a company announcement: the slide must say "reported" |
| B5 | (Wednesday closes, if used) | LGEINDIA ₹1,818.40; SCHAEFFLER ₹3,601.00 | NSE sec_bhavdata_full_25112026.csv | ET LG stories (₹1,818.40 on NSE) / — | Schaeffler close is NSE-only, so keep it off screen |

## Dropped from the 12:22 brief (one source, conflicting, or live)
- Intraday index levels (Sensex 84,076.82, Nifty 25,793.20 at 10:54): ET-only, and ET's live blog headline at the same time said "Nifty tops 25,900". Live and contradictory, so the slides use Wednesday's close.
- FII net buying ₹4,479 crore on Wednesday: ET (exchange data) and Mint/Reuters (44.79 billion rupees) agree, but another Mint page says ₹3,484.9 crore and NSE's FII/DII page refused our request (HTTP 403). Said in words only ("record pace").
- Sensex 1,502 points to 83,938.28: three Mint pages (one outlet), and BSE refused our request (HTTP 403). ET has only the 1.82%. The carousel leads with the Nifty, which is NSE + Mint + ET.
- Rupee 92.40 and the 65-paise jump: ET-only. Said in words.
- Brent $95.34 (+0.77%): ET-only. Shown as "near $95" at 8 am.
- LG floor price ₹1,709.30, ₹2,320.5 crore and a 6% discount: Mint-only. ET's 01:38 story says the filing "did not specify the price". (The 6% arithmetic would hold against NSE's ₹1,818.40 close, but the floor itself has one outlet.)
- Schaeffler floor ₹3,400 and the 5.6% discount, plus both 180-day lock-ups: Mint-only. NSE's ₹3,601 close matches the 5.6% arithmetic, but the floor rests on one outlet.
- Gold and silver % moves (1.2% / 3.2% against 2% / 4%): they depend on the time, so the slide says it in words.
- Enrich Money's ₹1,27,000 level: Mint-only, and it's a level call. Kept off.
- Exempt sector names (electronics, pharma, energy) and Jefferies' 43–45% share: ET-only. The slide says "some goods are exempt".
- US share of India's exports ($87 bn per Mint against $104 bn per ET/Jefferies): the two figures disagree. Dropped.
- Smallcap 250 % (NSE −0.18% against Mint −0.26%): the two disagree. Said in words.
No point needed a swap: all five are two-sourced as above. The candidates I didn't use (SEBI's FPO payout proposal, MCX shares, the Indus Finance bonus) matter less to a trader today.

## Data access and assumptions
- No chart is planned, so there's no prices.json. Yahoo Finance returned HTTP 429 (rate limit) for ^NSEI, ^BSESN, INR=X, BZ=F, LGEINDIA.NS and SCHAEFFLER.NS at about 12:35 IST. If the director adds a price chart, prices.json still needs its NSE + Yahoo checks first.
- NSE archives (nsearchives.nseindia.com) answered: ind_close_all for 31 Dec 2025, 5 Jan, 29–30 Oct, 23 and 25 Nov 2026, plus sec_bhavdata_full_25112026 and block.csv/bulk.csv (still 25 Nov, so today's block deals are not posted yet). NSE's website APIs and BSE's API refused (403).
- "2.1% below its record" uses the intraday record high (26,373.2), as Mint does. The record close is lower and wasn't checked.
- "By 8 am on Thursday… near $95": both readings were taken between 7:30 and 8:01 am IST.
- The gold and silver figures are Thursday-morning highs on MCX December futures. They are not closes.
- The Schaeffler sale is reported by sources. Neither the company nor an exchange has announced it yet.
