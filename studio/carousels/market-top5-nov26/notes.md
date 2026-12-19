# market-top5-nov26: notes (storyteller, v2 closing wrap, facts read 16:15–17:20 IST, Thursday 26 Nov 2026)

Status: facts locked · carousel copy drafted (no script, no VO) · v2 replaces the morning post's story (v1 kept in `morning-v1/`)
Editor 2026-11-26: "Finalise the story we made today with closing prices and data."
Source rule (editor 2026-11-26): Mint, ET and primary sources (NSE, BSE, RBI, SEBI, company filings) only; every on-screen figure on two of those pages; single-sourced items go in words or are dropped. Never named or shown on a slide (T36): everything below is for the record only.
The market closed at 3:30 pm. Index and share figures are settled closes. MCX trades into the night, so the metal figures are midday readings and are labelled as such.

## Brief
- STAKE: any Nifty fund you hold closed Thursday 1.9% short of a new record, turned back just under 26,000 for a second day; IT carried the gain, oil kept climbing, and Friday opens at the same wall.
- QUESTION: what did Thursday's close settle about the morning's five tests, and what does Friday start with?
- ANGLE: scorecard (the morning's five tests, marked at the close). Unused angle in studio/ledger/storyteller.json.
- AUDIENCE: Indian retail investors and traders checking the day after the close, planning Friday.
- LENS (what the close tells a trader or investor for tomorrow): one line (26,000 stopped the index twice), one engine (IT, untouched by a tariff on goods), two sellers (one sale finished, one open until 31 December), one risk that grew all day (oil, with the rupee and bonds), one bounce analysts still call cautious (metals). US markets are shut for Thanksgiving on Thursday and run a short session on Friday (Mint, ET), so Friday's cues from America are thin; that stays in the notes and caption, off the slides.
- LAST LINE: Friday starts at the same wall, with dearer oil.
- CTA: Save this, and check it against Friday's opening bell.
- FOLLOW: `big-calm` ("When markets shake, we show the numbers." / "Follow Rupee Mechanics for calm, clear takes on the big days."), still top of `engine/follow.py suggest`; same as v1 because v2 replaces v1 rather than running beside it. `big-break-down` is the alternative if the director wants a change.

## Hooks (cover, ≤ 9 words, claim + tension word, says what happened)
1. **26,000 stopped the Nifty again, 25 points short.** (8 words; tension "stopped", "short") **KEPT**: says what happened today, in one picture (a wall). "Again" pays off the morning post, whose title asked what could stop the Nifty, and "25 points short" is the exact gap (26,000 − 25,974.95 = 25.05). It sets up all five points, because each one is a force pushing at or against that wall.
2. "The Nifty stalled under 26,000 for a second day." (9 words): true and clear, but "stalled" is softer and loses the 25-point detail.
3. "Tariff day, and Indian IT shares led the market." (9 words): sharp contrast, but it only covers point 2 and buries the index.
Ledger: hook opening "26 000 stopped", CTA "save this and check it against friday's opening bell", last line "friday starts at" are all unused in studio/ledger/storyteller.json.

## Structure
HOOK: 26,000 stopped the Nifty again, 25 points short.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (proof): The Nifty touched 25,975, then slipped below Wednesday's close. It gained 0.25% of its value on the day. A climb of 1.9% would take it to a new record.
BODY 1 — insight: the small close hides a round trip. The index came within 25 points of 26,000, fell below Wednesday's close, then recovered by 3:30 pm. The line turned it back for a second day.
REHOOK 1: On tariff day, the Nifty's top gainers were mostly IT companies.
BODY 2 — insight: Washington's proposed tariff is on goods, and IT companies sell services. So the sector the headline seemed to threaten carried the market and closed at its high.
REHOOK 2: Two foreign parents were selling Indian shares the same day.
BODY 3 — insight: the finished sale and the open one priced differently. Schaeffler's parent sold below Wednesday's price and the shares still rose. LG's parent has until 31 December to sell, and its shares fell.
REHOOK 3: The risk that grew all day was oil.
BODY 4 — insight: oil kept climbing from the morning's $95 while stocks rose. It showed up in the rupee and in bond prices, and Friday opens with it.
REHOOK 4: Meanwhile, gold and silver bounced back from their lows.
BODY 5 — insight: silver bounced harder than gold, and analysts still call the outlook cautious. These are midday prints on an exchange that trades into the night.
CLOSING: Friday starts at the same wall, with dearer oil.
CTA: Save this, and check it against Friday's opening bell.

Slides (same 9-slide shape as v1): 1 cover (HOOK) · 2 point 1, the market (LOCK-IN + BODY 1, densest, ends on REHOOK 1) · 3 point 2, the US tariff (BODY 2 → REHOOK 2) · 4 point 3, two parents selling (BODY 3 → REHOOK 3) · 5 point 4, oil, wild slot (BODY 4 → REHOOK 4) · 6 point 5, gold and silver (BODY 5) · 7 meme · 8 receipt + CLOSING + CTA (`receipt: true`, second-last) · 9 solo follow slide (`big-calm`).
Order vs v1: the close changed what matters most. IT carried the index, so the tariff stays second. The two parents' shares made the day's sharpest opposite moves, so they move up from fifth to third. Oil becomes the risk for Friday (fourth), and the metals' bounce closes the run (fifth).
`structure` for carousel.json: {"HOOK": 1, "LOCK-IN": 2, "BODY 1": 2, "REHOOK 1": 2, "BODY 2": 3, "REHOOK 2": 3, "BODY 3": 4, "REHOOK 3": 4, "BODY 4": 5, "REHOOK 4": 5, "BODY 5": 6, "CLOSING": 8, "CTA": 8}.
Hook and rehook sentences must reach the slides word for word (engine/carousel.py "Script rulebook" check).

## Slide copy (copy[0] = kicker, copy[1] = heading; [ids] = facts table rows)
Pre-checked against the carousel audit rules (scratch count): full sentences ending in punctuation on every data/explainer/proof/body/receipt line except labels under 5 words; every % line carries "of"; no negations (no "not", "didn't", "no", "never"); each figure appears on one slide only, and the receipt carries no numbers; each sentence ≤ 16 words; word counts per slide in brackets (≤ 55 on data/explainer/proof/body/receipt, ≤ 38 elsewhere). Same type system as v1 (`editorOverrides.sameFont`: Zodiak heads, Satoshi body).

**1 cover.** (13 incl. kicker) Kicker: Thursday, 26 November · the close. Title: 26,000 stopped the Nifty again, 25 points short. [K2]

**2 · data: the market.** (46)
- First: the market
- The Nifty touched 25,975, then slipped below Wednesday's close. [K2]
- Thursday close (label)
- 25,884.50 (hero) [K1]
- It gained 0.25% of its value on the day. [K1]
- A climb of 1.9% would take it to a new record. [K3]
- On tariff day, the Nifty's top gainers were mostly IT companies. (REHOOK 1) [K8]

**3 · explainer: the US tariff.** (47)
- Second: the US tariff
- The proposed US tariff is on goods. IT companies sell services. [T8]
- Nifty IT gain, Thursday (label)
- +3.66% (hero) [I1]
- The IT index closed at its high for the day. [I1]
- HCLTech gained over 6% of its value. [K8]
- Two foreign parents were selling Indian shares the same day. (REHOOK 2) [B1, B4]

**4 · proof: two parents selling.** (54)
- Third: two parents selling
- Their companies' shares moved in opposite directions on Thursday. [B6, B7]
- LG Electronics India (card label)
- −3.32% (card value) [B6]
- Its parent has until 31 December to sell up to 2% of the company. [B1]
- Schaeffler India (card label)
- +2.8% (card value) [B7]
- Its parent sold shares in block deals on Thursday, below Wednesday's price. [B8, words only]
- The risk that grew all day was oil. (REHOOK 3) [C6, words only]
(One hero per frame: the two card values are equal-weight data, as in v1's 83% / 6% cards; the director decides.)

**5 · wild: oil.** (37)
- Fourth: oil
- Brent, the global oil price per barrel, kept climbing after 8 am. [C2, C6]
- Brent, 8 am (label)
- $95 (hero) [C2]
- Dearer oil pushed the rupee and government bond prices lower. [R4 words, R5]
- Meanwhile, gold and silver bounced back from their lows. (REHOOK 4) [G2, G8]

**6 · data: gold and silver.** (≈ 38)
- Fifth: gold and silver
- Silver bounced harder than gold. [G8]
- MCX silver price, midday (label)
- +3.2% (hero) [G8]
- Gold rose about 1.2% of its price by then. [G8]
- Analysts said the outlook stays cautious. [G9]
- These are midday readings from MCX, India's commodity exchange. [G8]

**7 meme.** `engine/meme.py suggest` puts `distracted-boyfriend` first (template needed); `jethalal-shock` (template ✓) was v1's. Suggested labels for distracted-boyfriend: boyfriend "FOREIGN MONEY", the one he's leaving "AI STOCKS ABROAD", the one he's looking at "INDIAN IT SHARES" [M1]. Under: "Thursday's rotation, in one picture." Next: "Here's the whole close on one card." Fallback if the director keeps jethalal-shock: bar "THE NIFTY, WALKING INTO THE SAME WALL FOR A SECOND DAY". No figures on the meme.

**8 receipt (second-last).** (53, no numbers)
- Thursday's close, in five lines.
- The Nifty stalled under its wall again.
- IT shares led on tariff day.
- One parent sold; one has until December.
- Oil climbed, and the rupee slipped.
- Gold and silver bounced.
- Closing: Friday starts at the same wall, with dearer oil.
- CTA: Save this, and check it against Friday's opening bell.

**9 follow (solo).** When markets shake, we show the numbers. / Follow Rupee Mechanics for calm, clear takes on the big days.

No buy/sell/hold line anywhere. "Analysts said the outlook stays cautious" is the analysts' view, said as theirs, and gives no level call.

**Caption draft** (for carousel.json `caption`, no source names):
26,000 stopped the Nifty again, 25 points short.

The Nifty touched 25,975 on Thursday, slipped below Wednesday's close, and ended at 25,884.50, up 0.25%. The Sensex closed at 84,328.59, up 390 points. On tariff day, IT shares led, with the Nifty IT index up 3.66% and closing at its high. Schaeffler's parent sold shares in block deals and the stock still rose; LG's parent has until 31 December to sell up to 2%, and its shares fell 3.32%. Oil kept climbing, and the rupee and bond prices slipped. Gold and silver bounced. US markets were shut for Thanksgiving.

Friday starts at the same wall, with dearer oil.

Save this, and check it against Friday's opening bell. Follow Rupee Mechanics for calm, clear takes on the big days.

Index levels from NSE. Every figure checked on two sources. Not investment advice. We explain; you decide.

## Closing facts table (every on-screen figure: two pages from Mint / ET / primary)
| id | On screen | Value as read | Source A | Source B | Note |
|---|---|---|---|---|---|
| K1 | Thursday close 25,884.50; gained 0.25% of its value | 25,884.50 · +65.25 · +0.25% (65.25 / 25,819.25 = 0.2527%) | NSE MA261126.csv + PR261126.zip/pd26112026.csv (primary) | Mint Nifty 50 index page (I0002: 25884.50, +0.25%, +65.25, prev 25819.25); ET Nifty 50 index page ("25,884.50 65.25 (0.25%) as on 26 Nov 16:15 IST") + ET live blog headline "Nifty above 25,850" | settled close; NSE's ind_close_all_26112026.csv was not posted yet (404 at 17:15), the market-activity report and PR bhavcopy carry the same index close |
| K2 | touched 25,975, slipped below Wednesday's close; 25 points short of 26,000 | high 25,974.95 · low 25,733.50 · prev close 25,819.25; 26,000 − 25,974.95 = 25.05 points | NSE MA261126.csv ("intraday movement of about 241.45 points", high/low) | Mint Nifty 50 index page JSON (high 25974.95, low 25733.50) | "again": Wednesday's high was 25,951.65, 48 points short (v1 N2: NSE + Mint) |
| K3 | a climb of 1.9% would take it to a new record | record 26,373.20 (5 Jan 2026). Working: 26,373.20 − 25,884.50 = 488.70 points; 488.70 / 25,884.50 = 1.888% climb needed (rounds to 1.9%). As a share of the record: 488.70 / 26,373.20 = 1.853% below it (also 1.9%). Check: 25,884.50 × 1.019 = 26,376.3, which is above 26,373.20. | NSE pd26112026.csv (HI_52_WK 26373.20) + NSE ind_close_all_05012026.csv (v1) | Mint "Bulls, bears slug it out at 26000 after sharp Nifty rally" 26 Nov 12:44 ("5 January high of 26373.2") | computed by us from the two values; "record" = the intraday record high, as in v1. Morning: 2.1% short |
| K4 | (caption only) Sensex 84,328.59, up 390 points | 84,328.59 · +390.31 · +0.46%; day range 83,754.66–84,551.74 | Mint S&P BSE Sensex index page (I0001: 84328.59, +0.46%, +390.31) | ET BSE Sensex index page ("84,328.59 390.31 (0.46%) as on 26 Nov 16:15 IST") + ET live blog "Sensex ends 390 pts higher" | BSE's own site not used (its API refused us in v1). 83,938.28 + 390.31 = 84,328.59 matches v1's Wednesday close (Mint) |
| K5 | (off slides) more shares rose than fell; smaller companies rose | NSE advances 2,042, declines 1,724, unchanged 102; Nifty Smallcap 250 +0.59% (17,630.60 → 17,735.30); Midcap 150 +0.26% | NSE MA261126.csv | ET live blog 11:39 ("broader market also joined the party", midday) | breadth at the close is NSE-only; kept off the slides for word budget |
| K6 | (caption candidate, off slides) India VIX fell 4.7% | 16.835 · −0.835 · −4.73% | NSE MA261126.csv | Mint market page widget (India VIX 16.835, −4.7255%) | two sources; cut from slide 2 for word budget |
| K7 | (off slides) sector leaders and laggards | leaders: Capital Markets +3.86%, IT +3.66%, Realty +3.27%; laggards: Consumer Durables −1.33%, FMCG −0.94%, Auto −0.69%; Nifty Bank −0.26% | NSE MA261126.csv | ET live blog 14:51 ("realty, IT and metal stocks leading… FMCG, consumer durables, auto and cement stocks face selling pressure"); Mint FMCG index page (49,673.55, −0.94%) | words only if used |
| K8 | top gainers mostly IT companies; HCLTech gained over 6% of its value | top five Nifty gainers: HCLTECH +6.42%, BSE +5.70%, TCS +4.89%, INFY +4.69%, TECHM +2.97% (4 of 5 IT); losers: ASIANPAINT −2.98%, BAJFINANCE −2.96%, SHRIRAMFIN −2.84%, NESTLEIND −2.81%, BAJAJFINSV −2.03% | NSE MA261126.csv ("Top Five Nifty 50 Gainers/Losers") | ET live blog closing headline ("HCL Tech, BSE jump 6% each"); Mint "TCS, Wipro, Infosys to HCL Tech shares: Why are Indian IT stocks skyrocketing…" 11:44 (IT majors up 3–4% early) | "over 6%" because ET rounds to 6% and NSE says 6.42% |
| I1 | Nifty IT +3.66%; closed at its high for the day | 33,386.95 · +1,179.40 · +3.66%; day high 33,386.95 = close; prev 32,207.55 | NSE MA261126.csv | ET Nifty IT index page ("33,386.95 1179.40 (3.66%)", Day High 33,386.95, Prev. Close 32,207.55) | settled |
| I2 | (off slides) fourth straight IT gain, 7% in four sessions | | ET "Rs 1.70 lakh crore gain: TCS, Infosys, other IT stocks rally up to 11% in just 4 days" 26 Nov | (none) | ET-only, dropped |
| T8 | the proposed US tariff is on goods; IT companies sell services | USTR proposal: up to 25% on Indian goods, 17% with a deal (v1 T1); comments due 5 Jan, hearings from 25 Jan 2027 (v1 T3). No new official step today: Jefferies (26 Nov) expects the decision "in late Jan 27 or later" | Mint "Can Trump's tariffs fast-track India-US trade deal? Jefferies decodes…" 16:48 + Mint "Trump tariffs: How much duty does India face now…" (tariff "on Indian imports") + Mint IT story 11:44 ("less directly disruptive to software/services models than to physical goods") | ET "US tariff issue comes back to haunt investors…" 26 Nov ("A proposed US tariff of up to 25% on Indian goods"; "The proposal is not yet in force") | the Jefferies timing is Mint-only and stays off screen |
| B6 | LG Electronics India −3.32% | close ₹1,758.10 (prev ₹1,818.40) = −3.32%; open 1,771.90, high 1,788.80, low 1,745.00; 16,824,222 shares traded, delivery 13,946,657 (82.9%); ₹2,970 crore traded, second-highest value on NSE | NSE sec_bhavdata_full_26112026.csv + MA261126.csv (top 25 by value) | ET LG Electronics India stock page ("1,758.10", "-3.32% from its previous close of Rs 1,818.40") + ET live blog 09:45 ("LG Electronics shares fall 3% as promoter set to offload 2% stake") | whether the parent sold any shares today is unknown (see B9) |
| B7 | Schaeffler India +2.8% | NSE close ₹3,701.70 (prev ₹3,601.00) = +2.80%; ET shows ₹3,703.70, +2.86% (last traded) | NSE sec_bhavdata_full_26112026.csv + PR gl26112026.csv (gainers list, 2.80) | ET Schaeffler India stock page (3,703.70, +2.86% from 3,601.00) | prices agree within 0.054% (rule: 0.1%), so it ships; the % on the slide is computed from NSE closes |
| B8 | its parent sold shares in block deals on Thursday, below Wednesday's price (words) | NSE block-window (series BL) trades: 10,159,738 shares at ₹3,493.00, value ₹3,548.80 crore, 27 trades = 6.50% of 156,303,670 shares (NSE mcap file); ₹3,493 is 3.0% below Wednesday's ₹3,601 close. v1's reported terms: up to 6%, floor ₹3,400, about ₹3,188 crore. | NSE PR261126.zip/pd26112026.csv (primary trade record) | Schaeffler India's filing to NSE (an26112026.txt): "Submission of disclosure in Form B under the SEBI (Prohibition of Insider Trading) Regulations, 2015, in respect of the sale of shares of the Company by the promoter entity" | two primary documents, both on NSE; no Mint/ET report of the executed deal by 17:15. So size, price and value stay off screen and the slide says it in words. NSE block.csv (buyer/seller names) was still 25 Nov at 17:15 |
| B9 | (words) LG's parent has until 31 December to sell up to 2% of the company | 13,575,447 shares; "by December 31… in one or multiple tranches" | v1 B1 (Mint LG story 25 Nov + ET 25–26 Nov, citing the company's filing) | ET "LG Electronics to sell up to 2% stake in Indian unit…" ("through open-market transactions"; "in one or multiple tranches") | no LG block-window row on NSE today; bulk.csv for 26 Nov not out yet. Mint calls it a block deal with a ₹1,709.30 floor, ET calls it open-market sales: the slide avoids the method. Today's delivery volume (13.95 million shares) is close to the planned 13.58 million, but that's our inference. Check tonight's NSE bulk.csv before reposting |
| C6 | Brent kept climbing after 8 am (words) | "rose above $96 a barrel" (Reuters, ~4 pm); "climbs to $95" (10:20) | ET "Spike in oil prices partly reverses rupee rally, forward premiums surge" 16:06 (Reuters) + ET live blog 10:20 | (none from Mint this afternoon) | single outlet, so words only. The $95 at 8 am figure stays v1 C2 (ET + Mint) |
| R4 | the rupee slipped (words) | closed 92.4450 per dollar, −0.2%, prev 92.23; range 92.33–92.65 | ET (Reuters) 16:06 | ET live blog 15:33 ("Rupee ends down 0.2% at 92.4450") | one outlet (ET twice), so words only. No Mint rupee close found by 17:15 |
| R5 | government bond prices fell (words) | Nifty GS 10Yr index 2,666.92 → 2,657.29 (−0.36%); GS Composite −0.31% | NSE MA261126.csv (primary) | ET "India bonds tumble as Brent tops $95 per barrel, RBI flags food inflation risks" 10:50 | |
| G8 | silver bounced harder than gold; MCX silver +3.2%, gold about 1.2% of its price, midday | MCX gold ~+1.2%, silver ~+3.2% | Mint gold/silver live 26 Nov, 11:01 update ("MCX gold rising around 1.2% against silver's 3.2%") | ET gold/silver live blog, 14:14 update ("MCX gold gains around 1.2%, while silver advances 3.2%") | both pages quote the same Enrich Money note, read between about 11 am and 2 pm. MCX trades until late night, so the label says "midday" |
| G9 | analysts said the outlook stays cautious | Ponmudi R (Enrich Money): "The bias remains cautious"; Jigar Trivedi (IndusInd Securities): "premature to conclude that the market has established a durable bottom"; Shivam Pathak (Asset Elixir) "advised investors against chasing the rally"; ET 16:16: "concerns over industrial demand continue to weigh on silver's outlook" | Mint "Gold price today in India ₹58,500 away from record high…" 14:59 (Ponmudi) + Mint gold live 17:13 (Trivedi) | ET gold/silver live 12:48 (Pathak) + 16:16 | views, said as theirs; no level calls on screen |
| G10 | (off slides) MCX gold about ₹1,22,250 per 10 g around 3 pm | | Mint 14:59 + Mint live 15:04 | (none from ET) | Mint-only, dropped |
| M1 | meme: foreign money turning from AI stocks abroad to Indian IT | rotation out of global AI stocks into Indian IT | Mint IT story 11:44 ("investors rotate out of expensive global AI stocks and into Indian IT services") | ET live blog 09:46 ("FIIs are avoiding the concentration risks in AI trade… powering the FII inflows into India") + ET IT four-day story | a joke label, but the claim behind it is two-sourced |
| U1 | (caption only) US markets shut for Thanksgiving | NYSE/Nasdaq closed 26 Nov; Friday 27 Nov closes 1 pm ET (11:30 pm IST) | Mint "US stock market open or closed today Thursday, 26 Nov?…" 16:36 | ET gold/silver live 13:56 ("With US markets closed for Thanksgiving today") | |

Earlier v1 rows still used on screen: B1 (2% by 31 Dec), B4 (Schaeffler sale reported), C2 ($95 by 8 am), G2 (gold's lowest in over a year: "their lows"). See the Morning section below.

## What changed versus the morning (v1)
- Market: 2.1% short of the record → 1.9% short (a climb of 1.9% now sets a new one). The 26,000 line turned the Nifty back for a second day, 25 points short after 48 points on Wednesday. Nifty +0.25%, Sensex +0.46%.
- Tariff: there was no new official step. The market's verdict was IT +3.66%, closing at its high, with HCLTech the top Nifty gainer (+6.42%).
- Oil: near $95 at 8 am → above $96 by about 4 pm (ET only). The rupee closed 0.2% weaker at 92.445 (ET only), and government bond prices fell (NSE + ET).
- Gold and silver: the morning bounce held into midday (silver about +3.2%, gold about +1.2%). MCX is still trading, so there is no close yet.
- Two parents: Schaeffler's block deal went through on NSE (6.50% of the company at ₹3,493, about ₹3,549 crore). That is larger than the reported 6%, and priced above the reported ₹3,400 floor. Schaeffler India still rose 2.8%. LG Electronics India fell 3.32%; its parent's sale window runs to 31 December.
- Order: two parents moved from fifth to third. Gold and silver moved to fifth.

## Dropped (v2) and why
- FII/DII provisional figures for 26 Nov: no two pages carried them by 17:15 (no Mint/ET report yet; NSE's FII/DII page refused us in v1). Dropped as asked.
- Brent's afternoon level ($96+) and the rupee's close (92.4450, −0.2%): ET-only (Reuters syndicated twice on ET). Said in words.
- Schaeffler deal size, price and value (10.16 million shares, 6.50%, ₹3,493, ₹3,548.8 crore): NSE trade data only, no outlet report yet. Said in words ("in block deals… below Wednesday's price").
- Whether LG's parent sold today: unknown (no NSE block-window row; bulk deals for 26 Nov not out by 17:15). The slide only states the 31 December window.
- IT's four-day run (7%) and ₹1.70 lakh crore gain: ET-only.
- MCX gold ₹1,22,250 per 10 g: Mint-only. Metal closes: MCX trades into the night, so none exist yet.
- Market breadth (2,042 up / 1,724 down) and Smallcap 250 +0.59%: NSE-only at the close; kept off the slides.
- India VIX −4.7% and the Sensex close: two-sourced, but cut from the slides for word budget (caption only).
- Jefferies' tariff timing ("late Jan 27 or later") and the 1–3 point edge over peers: Mint-only views.

## Data access and assumptions (v2)
- NSE archives answered at about 17:14 IST: MA261126.csv (market activity: indices, breadth, top gainers/losers), PR261126.zip (pd/pr/gl/mcap/an files), sec_bhavdata_full_26112026.csv. ind_close_all_26112026.csv returned 404 (not yet posted). block.csv and bulk.csv still showed 25 Nov.
- Yahoo Finance returned HTTP 429 (rate limit) again for ^NSEI, ^BSESN, ^CNXIT, LGEINDIA.NS, SCHAEFFLER.NS, BZ=F and INR=X. No chart is planned, so there's no prices.json. If the director adds a price chart, its NSE + Yahoo checks are still owed.
- BSE's API was not used this session. The Sensex close comes from Mint's and ET's index pages.
- No Mint market-close report was posted by 17:20. Mint's index data pages (Nifty 50, Sensex, FMCG, India VIX) supply the Mint side for index closes.
- "Record" = the 26,373.20 intraday high of 5 Jan 2026, as in v1.
- Schaeffler +2.8%: the % is from NSE closes. ET's page shows ₹3,703.70 / +2.86% (a last-traded figure), within 0.06%.
- "Below Wednesday's price" compares the ₹3,493 block price with Wednesday's ₹3,601 NSE close.
- "Midday" for the metal figures: the two pages posted them at 11:01 and 14:14 and quote the same analyst note.

## Checklist + self-score (carousel copy)
- [x] hook ≤ 9 words, tension word, says what happened (8 words: "stopped", "short")
- [x] lock-in named (proof) and lands on slide 2, the densest slide
- [x] five bodies, each with its insight in the map; a rehook ends slides 2–5
- [x] say what happened: no negation in any heading, rehook, closer or short line
- [x] every % carries "of"; labels under 5 words; sentences ≤ 16 words; slide word counts within limits
- [x] one figure, one slide; the receipt carries no numbers; CTA is on the receipt (second-last)
- [x] every on-screen figure is on two pages (Mint / ET / primary); single-sourced items are in words
- [x] no buy/sell/hold call; analyst views are attributed as theirs; source never named on a slide
- Self-score: hook 5 · lock-in 4 · insights 4 · rhythm 4 · clarity 5 · data 5 · CTA 4. All ≥ 4.

## Morning (v1), for the record
The morning post was "Five things could stop the Nifty before its record." Its brief, hooks, structure map and slide copy live in `studio/carousels/market-top5-nov26/morning-v1/notes.md` and `morning-v1/carousel.json`. Its facts table, kept here as read at 12:30–12:40 IST, follows.

### Morning facts table (read 12:30–12:40 IST)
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

### Morning: dropped from the 12:22 brief (one source, conflicting, or live)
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

### Morning: data access and assumptions
- No chart is planned, so there's no prices.json. Yahoo Finance returned HTTP 429 (rate limit) for ^NSEI, ^BSESN, INR=X, BZ=F, LGEINDIA.NS and SCHAEFFLER.NS at about 12:35 IST. If the director adds a price chart, prices.json still needs its NSE + Yahoo checks first.
- NSE archives (nsearchives.nseindia.com) answered: ind_close_all for 31 Dec 2025, 5 Jan, 29–30 Oct, 23 and 25 Nov 2026, plus sec_bhavdata_full_25112026 and block.csv/bulk.csv (still 25 Nov, so today's block deals are not posted yet). NSE's website APIs and BSE's API refused (403).
- "2.1% below its record" uses the intraday record high (26,373.2), as Mint does. The record close is lower and wasn't checked.
- "By 8 am on Thursday… near $95": both readings were taken between 7:30 and 8:01 am IST.
- The gold and silver figures are Thursday-morning highs on MCX December futures. They are not closes.
- The Schaeffler sale is reported by sources. Neither the company nor an exchange has announced it yet.
