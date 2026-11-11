# eaaa-india-alternatives-q2 — notes (storyteller, Phase A, 2026-11-11)

Source article: read from the editor's screenshots 01–05. Its URL isn't in meta.json and search didn't index the page, so it wasn't fetched. Every fact below is re-sourced from the company's own exchange filings (BSE/NSE, 11 Nov 2026) plus independent outlets. The outlet is never named or shown (T36). Its hero image is AI-generated (captioned as such) and is never used. No headline crop either.

## Brief
- STAKE: the stock listed nine days ago. Its first results came with a "140% dividend" headline, which is really ₹7 on a ₹1,746 share (0.4%). A new shareholder who reads the headline as the payout misses what actually earns the money: a yearly fee on ₹49,164 crore of other people's money, up 28%, with profit growing twice as fast as revenue.
- QUESTION: a 140% dividend sounds huge. What is it really, and what actually makes this company money?
- ANGLE: explainer-with-stakes. "contrast" is inside its cooldown (the last two recorded reels). "advice" was the previous reel's angle (balrampur, not yet in the ledger), so repeating it would be the robotism the ledger exists to stop. "FOMO" would feed exactly the "buy before the record date" trap the editor ruled out. "explainer" was last used 3 recorded reels ago (cooldown 2), so it passes.
- LENS: "Net profit jumps 27%, 140% interim dividend, check record date" is the headline everyone runs. Ours: the 140% is of a ₹5 face value, so it's ₹7 on a ₹1,746 share. The real payout is the yearly fee this company charges on ₹49,164 crore of investors' money, parked in loans, offices and toll roads, and that money grew 28%. The record date becomes a non-event by construction: ₹7 is 0.4% of the price.
- LAST LINE (written first): "So the number to watch isn't the 140%, it's that fee-paying money." It loops into line 1 (the replay starts on "…declared a 140% dividend"). Row 13 returns to the frame-0 framing with the 140% dimmed beside the vault.
- AUDIENCE: a 27-year-old in Pune with a demat account who applied for the IPO and saw "140% dividend, check record date" in his feed.
- CTA: "Save this for the next big dividend headline." It's a save, a CTA form never used in the ledger, and it grows from the last line (a habit of reading the next 140% headline). It's not a buy/sell call.

## Ledger (studio/ledger/storyteller.json; cooldowns angle 2 · hook_open 5 · cta 4 · last_line 4)
- angle "explainer": last used 3 reels back (us-stocks-3-risks, 2026-11-09), passes · hook_open "edelweiss alternatives declared": never used · cta "save this for the next big dividend headline": never used (first save-form CTA) · last_line "so the number": never used.
- `python3 engine/ledger.py check eaaa-india-alternatives-q2` → PASS, 0 repeats.

## Three hooks (kept: A)
- **A, kept:** "Edelweiss Alternatives declared a 140% dividend." It says the plot in one listen (who, plus the headline number every retail feed is showing). The company is the first spoken word (0.35 s) and is on screen from frame 0. The figure lands whole ("140%", 4 characters) at 2.63 s, and the stake word DIVIDEND hits at 3.81 s. The hook sets up its own BUT: the turn ("But that's on a ₹5 face value") is the explainer's first line, so the T47 language switch has a story reason (the giant number shrinks to a ₹5 coin). Trade-off: 4.33 s of voice, not ≤ 3. "Edelweiss Alternatives" alone takes 1.4 s, and a shorter name (EAAA) has no confirmed pronunciation.
- B: "Edelweiss Alternatives listed nine days ago, and profit's already up 27%." This is the company + number + verb slide title the skill bans. It's also ~5 s, and "already" implies a trend from one quarter.
- C: "Got Edelweiss Alternatives in the IPO? Its first results just landed." A direct question to the viewer's money, but there's no figure in the hook, and only 1.08× retail subscription (chittorgarh day-3 snapshot) makes "got it in the IPO" a narrow audience.

## SECTIONS (editor 2026-11-11). Estimated timings: 44.84 s total, voice 0.35–42.64 s, scriptHash 632c0c690e3b
| section | window | AV rows | script line | word marks (est.) |
|---|---|---|---|---|
| **S1 HOOK** | **0.00–4.48 s** | 1 | "Edelweiss Alternatives declared a 140% dividend." | company on screen from frame 0, spoken 0.35–1.76 · "140%" lands whole 2.63–3.75 · stake word DIVIDEND 3.81–4.33 · hold to 4.48 |
| **THE TURN** | **4.48 s** (beat cut) / **4.60 s** ("But") | 2 | "But that's on a ₹5 face value," | switch word for the director: **"But"** at 4.60, and the image turns on "face value" at 6.34 (the 140% shrinks onto a ₹5 coin) |
| **S2 EXPLAINER** | **4.48–12.94 s** | 2–4 | "…so it's ₹7 a share. The stock is about 5% above its IPO price." | "seven" 7.88 (₹7 / SHARE; 0.4% tag) · "5%" 10.98 (+4.9% vs IPO ₹1,665 → ₹1,746) · voice ends 12.42 |
| **S3 INDUSTRY SET PIECE** | **12.94–33.76 s** | 5–12 | the machine: "But the real money is in fees. It raises cash from big investors, puts it into loans, offices and toll roads, and charges them every year." (12.94–23.43) · its payoff: "That fee-paying money grew 28%, but costs grew far slower, so profit rose 27%, twice as fast as revenue." (23.43–33.76) | switch word **"fees"** 14.68 · RAISE "raises" 15.50 · DEPLOY "loans" 18.69 / "offices" 19.20 / "toll roads" 19.98 · FEE METER "every year" 22.18 · ₹49,164 Cr on "twenty-eight" 25.24 · COSTS on "but costs" 26.88 · PROFIT +26.9% on "twenty-seven" 29.97 · MARGIN 45.8% → 49.7% on "twice" 31.55 · voice ends 33.11 |
| after S3 | 33.76–44.84 s | 13–15 | last line 33.88–39.13 · CTA 39.78–42.64 · end hold to 44.84 | |

**Against the editor's targets:** S1 ends at 4.48 s (target ~3 s; the hook runs to its stake word and stays inside the 4.5 s ceiling). The turn lands at 4.48 / 4.60 s (target 2.5–4.5 s; the beat cut is inside, the spoken "But" is 0.1 s past). S2 ends at 12.94 s (target ~10–12 s). S3's mechanism ends at 23.43 s (target ~18–22 s), and its margin payoff (which the editor put inside S3) runs to 33.76 s. If S3 must close by ~23 s, the cut is the [turn] beat (rows 9–12, 10.3 s). It could move after S3 as the explainer's return, or shrink to "So profit rose 27%, twice as fast as revenue." (≈ −4.5 s, but that loses the cost clause and the third "but").

### S3: the machine in plain words (for the director's set piece)
Only an alternative asset manager works like this. It doesn't make money on the price of what it buys. It **raises** money from big investors (institutions and wealthy families, about 50/50) into closed-ended funds. It **deploys** that money into private assets (loans to companies, Grade A offices, toll roads, transmission lines, solar). Years later it **realises** them and hands the money back. While the money sits inside, it charges a **management fee every year** on the fee-paying part (₹49,164 Cr, +28%). The pool can grow much faster than the team that runs it, so costs grow slower than fees and the margin widens (45.8% → 49.7%). Real objects on the platform (company release, as on 30 Sep 2026): 5.7 mn sq ft of offices, 7,700+ lane km of roads, 1,835 circuit km of transmission lines, 1.73 GWp of solar. In the quarter it bought two operating toll roads in Tamil Nadu (NHAI TOT Bundle 19) and a Grade A office about 95% occupied, invested in Cyient Semiconductors (special situations), and listed portfolio company Rentomojo. These are visual vocabulary only. None are spoken, so none is a 4th proof beat.

## Beat chain (BUT / THEREFORE)
1. Edelweiss Alternatives declared a 140% dividend. **BUT**
2. That's on a ₹5 face value, so it's ₹7 a share (0.4% of the price, on screen). **THEREFORE** (the ₹7 is small, so what has the share itself done?)
3. The stock is about 5% above its IPO price. **BUT**
4. The real money is in fees: it raises cash from big investors, puts it into loans, offices and toll roads, and charges them every year. **THEREFORE**
5. That fee-paying money grew 28%, **BUT** costs grew far slower, **THEREFORE** profit rose 27%, twice as fast as revenue. **THEREFORE**
6. So the number to watch isn't the 140%, it's that fee-paying money. (Then the CTA.)
Spoken turns: 3 × "but" (rows 2, 5, 10) and 3 × "so" (rows 3, 11, 13). Zero "and then". Proof beats: 3 (₹7 on ₹5 face value · 5% over IPO · fee money +28% → profit 2× revenue).

## Facts: every spoken / on-screen figure, two sources each
| claim (screen / voice) | value | source 1 (primary) | source 2 (independent) |
|---|---|---|---|
| "EAAA · EDELWEISS ALTERNATIVES · NSE: EDELALTS" | EAAA India Alternatives Ltd (brand: Edelweiss Alternatives), an Edelweiss Financial Services arm; NSE EDELALTS, BSE 545008 | company filing 11 Nov 2026 (bseindia.com/xml-data/corpfiling/AttachLive/5096e640-47cd-41f5-a6f7-dfc34a12608b.pdf): "EAAA India Alternatives Limited (Edelweiss Alternatives)", "Scrip Symbol: EDELALTS · Scrip Code: 545008" | chittorgarh.com/ipo/eaaa-india-alternatives-ipo/2061 (NSE EDELALTS, BSE 545008) |
| "140%" / "declared a 140% dividend" | ₹7 / ₹5 face value = 140% | press release in the filing: "interim dividend of ₹7 per equity share (140%) of face value ₹5" | hdfcsky.com 2026-11-11 ("second interim dividend of ₹7 per equity share", 140% of ₹5 face value) |
| "₹5 FACE VALUE" / "on a ₹5 face value" | ₹5 | filing (face value ₹5 each) | chittorgarh.com (face value ₹5) |
| "₹7 / SHARE" / "₹7 a share" | second interim dividend, FY2026-27 | filing "Declaration of Interim Dividend and Intimation of Record Date" (bseindia.com/xml-data/corpfiling/AttachLive/1d00774b-a369-41bf-8d2d-8b4573e5434b.pdf) | hdfcsky.com 2026-11-11; multibagg.ai 2026-11-11 |
| "RECORD DATE 17 NOV" (screen tag only) | Tue 17 Nov 2026 | the same record-date filing (Reg. 42) | screener.in/company/EDELALTS/consolidated (announcements: record date 17 Nov 2026) |
| "₹7 = 0.4%" (screen only) | 7 / 1,746.00 = 0.40% | computed: figures:dividend_per_share | computed: prices:EDELALTS 11 Nov (NSE = Yahoo) |
| "IPO ₹1,665" | issue price | filing, results note 2 ("issue price of Rs. 1665 per share … listed … November 2, 2026") | chittorgarh.com; 5paisa.com/blog/eaaa-india-alternatives-ipo-listing |
| "₹1,746" (11 NOV CLOSE) | 1,746.00 | NSE sec_bhavdata_full_11112026.csv EDELALTS EQ CLOSE_PRICE | Yahoo Finance EDELALTS.NS 1746.0 (screener.in also ₹1,746, +2.98%) |
| "+4.9% vs IPO" / "about 5% above its IPO price" | (1,746 − 1,665) / 1,665 = +4.86% | computed: prices:EDELALTS | computed: figures:issue_price |
| "₹49,164 Cr" / "That fee-paying money" | fee-paying AUM, 30 Sep 2026 (₹38,552 Cr a year earlier) | press release in the filing | hdfcsky.com 2026-11-11; multibagg.ai 2026-11-11 |
| "+28% YoY" / "grew 28%" | company-reported 28% (computed 27.5%, which rounds to 28) | press release | hdfcsky.com; multibagg.ai |
| "PROFIT +26.9%" / "profit rose 27%" | consolidated PAT ₹88.10 Cr vs ₹69.43 Cr | filing, consolidated P&L | sahi.com 2026-11-11 (₹88.1 Cr vs ₹69.43 Cr, 26.89%); hdfcsky.com (up 27%) |
| "REVENUE +12.9%" / "twice as fast as revenue" | revenue from operations ₹251.49 Cr vs ₹222.82 Cr = +12.87% (total income ₹279.88 vs ₹245.51 = +14.0%); 26.9 / 12.9 = 2.09×, 26.9 / 14.0 = 1.92× | filing, consolidated P&L | the editor's source article (same figures; never named or shown); total income +14% also hdfcsky.com |
| "but costs grew far slower" | total expenses ₹167.61 Cr vs ₹160.55 Cr = +4.4% (ex finance costs +8.0%), against revenue +12.9% | filing, consolidated P&L (computed) | the source article's EBITDA +22.4% vs revenue +12.9% (a 3.9 pp margin widening means costs grew slower) |
| "MARGIN 45.8% → 49.7%" (screen only) | EBITDA = PBT + finance costs + D&A: ₹125.03 Cr vs ₹102.12 Cr; on revenue from operations | computed from the filing's P&L lines (112.27 + 9.20 + 3.56; 84.96 + 13.89 + 3.27) | the source article (EBITDA ₹125.03 Cr from ₹102.12 Cr; 49.7% vs 45.8%) |
| "loans, offices and toll roads" / "big investors" / "charges them every year" | strategies: Special Situations & Performing Credit, Commercial Real Estate, Infrastructure Yield (85% of FPAUM); investors ~50% institutional / ~50% non-institutional; "recurring management fees" | press release in the filing | 5paisa.com listing blog (private credit, real assets; earns mainly management fees); multibagg.ai 2026-11-11 (toll roads, office acquisitions) |
| "NIFTY 50 +7.7% SINCE 2 NOV" (optional chip, unspoken) | 23,440.80 → 25,255.05 = +7.74% | NSE ind_close_all_02112026 / _11112026 | Yahoo ^NSEI (23,440.80 / 25,255.05) |
Prices: every plotted close (7 sessions × 2 series) agrees exactly (0.00%) on NSE and Yahoo. prices.json holds the points, the checks and the computed figures.

## Reconciling the source with the data
- **"Listed at 4% premium over IPO price"** (screenshot 05): the listing (opening) price was ₹1,675.50 on NSE (+0.63%) and ₹1,673 on BSE (+0.48%). The ~4% is the listing-day **close**, ₹1,727.80 (+3.77%; NSE bhavcopy 02-Nov, Yahoo). We don't say "listed at 4%". The voice compares only the last close to the issue price.
- **"Interim dividend"**: the board outcome and the record-date filing both say **second** interim dividend for FY2026-27. The script never says "first dividend".
- **Results timing:** the board met 12:15–13:15 IST and the outcome was filed at 13:31 IST, during market hours. On 11 Nov the stock traded up to ₹1,834 (+8.2% on the prior close) and closed at ₹1,746 (+2.98%). The script says nothing about the day's move, since we can't time the high against the filing. The intraday numbers are kept under prices.json `series.EDELALTS.intraday`, not in `checks`.
- **Since listing, the stock lagged the market:** close to close from 2 Nov it's +1.05% (1,727.80 → 1,746.00), while the Nifty 50 is +7.74%. The voice's "about 5% above its IPO price" is true and is the IPO buyer's number. I recommend the director show the Nifty chip, so the critic can't call the price beat flattering. Unspoken either way.
- **No session on Tue 10 Nov 2026:** the NSE bhavcopy URL for 10-11-2026 serves the 9 Nov file, and Yahoo has no 10 Nov bar. The Sun 8 Nov Muhurat session isn't a window endpoint.
- **EBITDA margin:** the source's EBITDA includes other income (₹28.39 Cr vs ₹22.69 Cr) over revenue from operations. Excluding other income, the margin still widens (38.4% vs 35.6%). That's why the voice never says "keeps ₹50 of every ₹100". The screen shows the reported 45.8% → 49.7%, labelled EBITDA MARGIN.

## SEBI / record date (editor: never "buy before the 17th")
- The record date is never spoken. On screen it's one small fact tag ("RECORD DATE 17 NOV") inside the ₹7 row, next to "₹7 = 0.4%". No countdown, no calendar urgency, no "last day", no "eligible if you buy by". The reel's own logic (₹7 is 0.4% of the price; watch the fee money, not the dividend) argues against chasing it, and that's education, not a call. No buy/sell language anywhere. The last line names a metric to watch, not an action.

## Left out (and why)
- H1 FY27 PAT ₹169 Cr +35%, RoE 29.4%, management fees ₹333 Cr +24% (H1): true and two-sourced (filing + hdfcsky), but each would be a 4th proof beat.
- CEO Amit Agarwal's quote ("…further institutionalising our alternative asset management platform through transparency, accountability, and responsibility"): two sources (the filing's press release + the source article). It's corporate boilerplate with no story job, so it's unspoken.
- Total AUM ₹95,345 Cr (June 2026, RHP figures via 5paisa / chittorgarh): it would confuse with FPAUM. Only fee-paying money earns the fee.
- IPO subscription (chittorgarh day-3 snapshot 5.51×; the company says 4.17× final): the sources disagree, and it isn't needed.
- Anchor lock-in ends 27 Nov 2026 (50%): single-source (chittorgarh), and it would read as a price call.

## Assets (for the director)
- Never the source's hero image (AI-generated), never a headline crop, no masthead.
- Wanted: the EAAA / Edelweiss Alternatives mark (eaaa.in, small, full colour), and real photos for rows 7 and 13: a highway toll plaza (ideally a Tamil Nadu NH toll plaza), a Grade A office tower, optionally solar or transmission lines. The director fetches them via engine/assets.py and records every URL. No third-party marks on the end card.

## Every-time checklist
- [x] LENS written (common → ours)
- [x] Last line written first. It's shareable alone and loops to line 1 (140% → 140%; row 13 reuses the frame-0 framing)
- [x] Beats one per line with BUT / THEREFORE: 3 "but" turns, 3 "so", zero "and then"
- [~] Jagged edge: sentence lengths 7 · 12 · 9 · 7 · 18 · 19 · 13 · 8, with builders of 18 and 19 and never 3 alike in a row. There's no sentence ≤ 4 words, because law 7's full-sentence rule won over the punch fragment
- [x] Voice-note test: plain Indian English, "it's", no listicle, no journalese, no press-release words
- [x] Hook names the subject (Edelweiss Alternatives) and the plot (a 140% dividend) in one listen, and frame 0 shows the company and the number
- [x] Full spoken sentences, no telegram fragments
- [x] Stakes (T15), 3 proof beats, two-source facts, no buy/sell call, record date neutralised
- [x] One CTA grown from the last line (a save)

## Self-score
| criterion | 1–5 |
|---|---|
| Hook: would a muted thumb stop in 1 s? | 4 (the company from frame 0, "140%" whole by 2.6 s; the voice runs 4.3 s, not 3) |
| Stake: the viewer's money, said plainly | 4 (₹7 vs the 140% headline and 5% over IPO are the new shareholder's numbers) |
| Specific: every line has this story's noun or number | 5 |
| Flow: each line earns the next | 4 (2→3 is the softest link) |
| Spoken: voice note to a friend | 4 |
| Dance: BUT / THEREFORE | 4 |
| Rhythm: jagged, one long builder | 4 |
| Lens: a category of one | 5 (face value vs price, then the fee machine. Nobody else will turn the dividend headline into the business model) |
| Last line: shareable alone, loops to line 1 | 4 |
| Slop-free | 4 |
| Payoff closes the QUESTION | 4 (the 140% is ₹7; the money is the yearly fee on ₹49,164 Cr) |
| One natural CTA | 4 |

## Assumptions / single-source items
- Revenue from operations (+12.9%), EBITDA (₹125.03 / ₹102.12 Cr) and the margin (49.7% / 45.8%): the primary source is the company's filed P&L, which I recomputed and which matches exactly. The only independent outlet carrying them is the editor's source article (never named or shown). No other outlet had indexed them on 11 Nov.
- "Costs grew far slower": computed from the filing (total expenses +4.4%, opex ex-finance +8.0%, against revenue +12.9%). No outlet states it in words.
- "big investors" simplifies "institutional and non-institutional (HNI / family office) AIF investors, ~50/50".
- "charges them every year" simplifies the management fee charged on fee-paying AUM. Fee rates aren't disclosed in what we read, and variable / performance income also exists (not spoken).
- "loans" stands for the Special Situations & Performing Credit strategies (private credit / distressed). "offices" = Commercial Real Estate. "toll roads" = Infrastructure Yield (which also holds transmission and solar).
- Voice says "Edelweiss Alternatives" (the company's own brand in its release). The screen carries "EAAA" plus "NSE: EDELALTS". The voice never attempts "EAAA" (pronunciation unconfirmed).
- Timings are the free estimate. The paid take (not run) will move every mark, so re-check the S1 / turn windows after it.

## Sections — editor's call applied (2026-11-11, Claude Code)
| section | window (estimate) | rows | owner |
|---|---|---|---|
| S1 HOOK | 0 → 4.48 s (turn on "But", beat cut at 4.48) | 1 | hook-director |
| S2 EXPLAINER | 4.48 → 12.94 s | 2–4 | explainer-director |
| S3 INDUSTRY SET PIECE | 12.94 → 23.43 s (the fee machine: "But the real money is in fees … charges them every year.") | 5–8 | setpiece-director |
| S4 (after review) | 23.43 → | 9–15 | director |
Rows 9–12 (₹49,164 Cr +28 %, costs, profit vs revenue, margin) move to S4 so S3 closes near the ~22 s guide. Render for review: `--until 23.43`.

## S1 hook (hook-director, 2026-11-11)
**Design language first (HOOKS §0): `shadow-theatre`, new, added to studio/design-languages.json.** Off the table: generative-data (balrampur, the last hook), and ui-world · editorial-swiss · collage-zine · kinetic-type (the last 3 registered hooks: pinghook, gridcover, amd-c). Fabrication (balrampur's explainer, the previous reel) was skipped so we don't echo the print bed. Object-film was open, but a coin object would hand the explainer its own material (T47: "the hook's material carried on is the same language"). Why this one: the story's lens is "the 140% is far bigger than the thing behind it". A shadow is literally that: an object held toward the lamp throws a shadow bigger than itself. The display face follows from it: Fraunces Black, cut as leather puppets (a sturdy optical size, so no hairlines drop out in the penumbra), with Inter for the billing. The hero carrier is the shadow on a lit cloth. Root: Indian leather shadow puppetry (tholu bommalata / tholpavakoothu: pierced perforations, riveted joints, sticks). From "never tried yet": shadow play plus fabric/cloth.

## S1 hook concepts
| | A · ShadowShow (BUILT) | B · NeonNight | C · Rangoli |
|---|---|---|---|
| language | shadow-theatre (new) | cinematic-photo | illustration |
| leader | focus pull in a shadow theatre: each word is a leather puppet carried from the lamp to the cloth, its shadow shrinking from a vast soft haze to a hard edge as it touches; nothing travels across the frame | tube bending: each word is a neon tube bent into shape over a gas flame, the word exists only as far as it has been bent | one continuous hand-drawn chalk line on a dark courtyard floor seen from above writes EAAA, then the figure, never lifting |
| impact | cloth-slap: DIVIDEND smacked flat against the cloth from behind; the cloth bellies, rings of lamplight run out through the weave, every shadow on the cloth shivers, the 140% jolts | ignition: DIVIDEND hums on whole, the gas lights in one go with a buzz shudder, the wet street takes its colour | marigold petals rain onto DIVIDEND as it closes; the word blooms orange as they land |
| ground | backlit marigold cloth in a petrol-black theatre, one oil lamp behind (cream core → amber → petrol corners), the flame flickering ~10×/s, soft audience heads in front | a real night photo of Mumbai's financial district graded petrol/marigold, parallax between towers and road | top-down petrol courtyard stone, diyas at the corners, powder dust |
| exit | lamp draws back: every shadow tightens toward true size, the hot core opens into an even pale wash, the theatre sinks to black; the 140% is left sharp over DIVIDEND | power cut: the sign buzzes off tube by tube until only 140% is lit | a bare foot scuffs the line; the camera rises off the floor |
| type | Fraunces Black leather puppets: pierced lamp-holes along each stroke, riveted joints (EAAA's A's and the % swing), sticks on the cloth | neon script over DM Serif Display credits | Unbounded drawn as a powder line |
| verdict | **kept**: it is the story's own metaphor (a shadow bigger than its object), and it gives the turn a physical reason. Families clear in every slot (hook_check), no reference motif | dropped: neon on a photo is a known look. The photo's subject (towers) doesn't match "Edelweiss declared", and the impact sits close to a light switch-on | dropped: its pour leader is too close to balrampur's gravity pour (the last hook), and a petal rain is decoration, not the stake |

Family check (hook-motifs `_families` against hook-registry + the last 2 shot lists): A has 0 clashes in leader / impact / ground / exit. B's first wording ("glass-free tube") hit `glass`; it was reworded before it was dropped.

**Moves as built (shotlist opener.moves):** see shotlist.json. Clock (estimated timings): frame 0 shows EAAA already being pressed onto the cloth (m 1.2 → 1.0, sharp by 0.4 s, the 0.2–0.5 s accent). The billing EDELWEISS ALTERNATIVES / NSE: EDELALTS is in by 0.24 / 0.36 s. On "Edelweiss" (0.35) the puppet sways. On "Alternatives" (1.01) the three A's nod on their pins, 0.08 s apart. On "declared" (1.86) EAAA is drawn back into a soft giant behind. 140% comes out of the lamp's haze (m 3.1 → 1) and lands whole on "one" (2.63), then swells toward the lamp to m 1.22 through "forty percent" (the hype; its % swings). DIVIDEND is smacked on at 3.81 (in 0.07 s, cloth belly + rings, shiver, a camera step from 1.045 to 1.072). Read hold from 3.95 to 4.20. The lamp draws back over 4.20 → 4.50. Flame steps every 0.07–0.13 s (seeded) keep a change on screen at every moment. The camera only pushes in, 1.0 → 1.085.

**S1 exit pose:** at 4.478 s (beat cut; spoken "But" 4.598) the cloth screen (x 40–1040, y 352–1214) is an even pale marigold wash in a theatre gone near-black, with the company billing dimmed above it. The **140% shadow is sharp and alone, upper-middle**: centre ≈ (480, 600), width ≈ 750 px (m ≈ 1.13 of its 660 px rest size), Fraunces 900, colour #020A0B, two sticks running down to the cloth's foot. DIVIDEND (780 px) is sharp below it, centre (478, 940). The explainer can take the 140% live: `ctx.prev.mod.el140` is its canvas element (inside the screen box) and `ctx.prev.mod.pose140(t)` returns {cx, cy, w, h, scale, blur, opacity, font, color} for any t. The shadow physics also offer a motivated shrink: "the lamp moves away and the shadow drops to its true size". So "But that's on a ₹5 face value" can carry on the shrink the exit began, down onto the coin. The pale even wash is a bridge toward the explainer's light ground (sage ledger paper); the marigold carries the thread. The hook layer's window runs to N + 0.4 s, so the explainer may overlap it.

Learned from: ig-DfEBI1SFOQS (motion/spec.md timing only: the whole word lit on the first frame it exists, an impact in ~0.13 s with ~2% overshoot (impact-pop), a ~0.3 s still read after the peak, no gap over ~0.7 s without a change; none of its motifs: no particle leader, splat, slam or flash).
Rules applied: T41 (company on screen at 0.0 s), T42 (every word declared with a purpose), T43 (grammar: hero ≥ 60% width, one emissive accent = the colorist's marigold, build → one whole-word peak → exit, a change every 0.07–0.13 s, real depth: lamp falloff, penumbra, foreground heads), T44 (no reference move), T47 (a hook-language exit the explainer can transform), HOOKS §0 (language first), HOOKS §4 (frame 0 in motion, the stake readable muted), HOOKS §6 (whole figure, stake word impact).
Theme: shotlist `theme` is **paper**, not color.json's ember. The director ledger fails ember (amd-google-epyc-rally-c used it 1 reel ago, cooldown 2), and noir was the previous reel (balrampur, P8). Paper's marigold marker sits next to the hook's #FFB627 and suits the explainer's light paper. The hook itself draws only color.json hook tokens. Colorist: please confirm or re-pick.
Assets (setup): `assets/logo-eaaa.png` is the Edelweiss Alternatives mark from the company's own record-date filing (bseindia.com/xml-data/corpfiling/AttachLive/1d00774b-a369-41bf-8d2d-8b4573e5434b.pdf, letterhead via pdfimages, white keyed to alpha). eaaa.in refuses scripted fetches (Akamai 403). The mark is 702 px wide, under the 800 px logo floor, so it is used small only, and it is blue/teal, so it stays out of the petrol hook. Photos: see assets.json (`tollplaza`, `office`) and assets/sources.json.
Asset blocker (2026-11-11): Wikimedia (api. + upload.) returned HTTP 429 on 5 runs over ~40 min, so the photos tollplaza / office in assets.json are NOT on disk yet. Only logo-eaaa.png is fetched, so the ≥ 2 real assets rule is still open. Re-run `python3 engine/assets.py eaaa-india-alternatives-q2` once the rate limit clears. The hook uses neither photo.

## S2 explainer concepts (explainer-director, 2026-11-11)
**Language first: `ledger-book`, new, added to studio/design-languages.json** (EXPLAINER "never tried yet": a ledger world for a results story; the hook's object becomes the explainer's instrument). The explainer-director ledger is empty, so there's no cooldown. Fabrication (balrampur's explainer, the previous reel) was skipped.

| | A · LedgerPost (BUILT) | B · MarketPage |
|---|---|---|
| language | ledger-book: sage ruled account paper, posted entries, struck coins | newsprint-tables: a salmon market page, stock tables, a halftone chart |
| turn ("But") | coin iris mint: a brass rim irises in on the hook's last frame and shrinks the lit cloth (140% over DIVIDEND) into a small coin; outside the rim, ledger paper | the cloth is torn down like a poster, and the market page is behind it |
| facts | coin struck ₹5 · coral 140% lifts into a × row · double rule · ₹7 coin struck 1.4× the ₹5 coin's diameter · RECORD DATE rubber stamp · page turn → the ₹7 coin is the pen drawing IPO → last close · +4.9% stamped · NIFTY note · coin squashed to ₹7 in chart rupees (0.4%) | tables with the row highlighted, ₹7 in the dividend column, a chart cut from the page |
| verdict | **kept**: the story's own sum (₹5 × 140% = ₹7) made physical, and the marigold thread literally becomes the money. Dark → light flip through a physical opening | dropped: it's word-heavy (T23), a newspaper page brushes T36 (never show the source), and a tear-down is the hook's material (cloth) carrying on |

**Built (shots/LedgerPost.js, one shot 4.478 → 13.06 s):** "But" 4.60 iris (0.26 s: the rim closes to the hook's 140% and DIVIDEND, then mints them, with the hook layer scaled inside the hole) → the coin lands big, clinks, and the paper is ruled in (4.86–5.4) → "five" 5.62: ₹5 is struck, and the 140% shrinks to the rim in coral → "face" 6.34: FACE VALUE is written in → "so" 7.43: the coin is posted to its row, the coral 140% follows 0.08 s later into "× 140%", and the double rule is drawn → "seven" 7.88: the ₹7 coin is struck (R = R₅ × 7/5); DIVIDEND / SHARE is written in; posted entries go to pencil → 8.61: RECORD DATE 17 NOV is rubber-stamped (a fact; no countdown) → "The" 9.75: the page turns at the spine (0.42 s) while the ₹7 coin lifts off → "stock" 10.01: the coin rolls as the pen from IPO ₹1,665 through the 7 closes (dotted IPO → listing segment) → "5%" 10.98: +4.9% stamped whole, plus a measuring bracket → "IPO" 11.81: NIFTY +7.7% is clipped on as a note → "price" 12.07: the coin is squashed to its true height on the chart (₹7 in rupee px); ₹7 = 0.4% is written; ₹1,746 / IPO go to pencil → 12.80: the coin pops round and teeters. Every figure is computed (VS = last / issue − 1; 0.4% = 7 / last; NIFTY = prices pct). `engine/compile.py` now also passes each series' `points` (the plotted closes), so the chart draws from prices.json.
Word budget (DOM + canvas, by hand): ≤ 6 at every beat (beat B: DIVIDEND / SHARE + RECORD DATE 17 NOV, the posted entries dimmed below 0.6; beat C: +4.9% · NIFTY +7.7% · ₹7 = 0.4%, IPO / ₹1,746 dimmed). Labels: Inter 600 40 px (cap ≈ 29 px). Struck numerals: Archivo condensed 800 on canvas. Captions: the hook's dark span is cut to N + 0.22 (4.70 s), and the paper theme's light ink takes over on the sage.
Flag for the caption owner (V10 spirit; the audit's ≥ 2-digit check won't catch it): the cues "on a ₹5" and "so it's ₹7" repeat the struck coin's figure while it's on screen.

**S2 exit pose:** at 12.94–13.06 s, on the graph-ruled sage ledger page (camera creeping in, zoom ≈ 1.04 around (486, 850)), the **₹7 coin** (marigold brass, ink ₹7, r ≈ 40 px) stands on edge on the **end of the price line**: world line end (770, 709), coin centre ≈ (770, 669), screen ≈ (775, 672). It teeters toward the right edge, ready to roll off. Above it: +4.9% (right, y 400–560) and the NIFTY note (top-left). `ctx.prev.mod.coinPose(t)` returns {x, y, r, rot, state, lineEnd}, and `ctx.prev.mod.elCoin` is its canvas. Jump suggestion: by scale, the coin rolls off into the vault.
Learned from: ig-DfWHoQrDbSZ (curve by role: land / heavy / whip; lead plus uneven reactions, e.g. the coral 140% trails the coin's post by 0.08 s; motion grammar only, none of its look).
Rules applied: T47 (a different language: ground flip, carrier, composition, face, motion; related by the marigold, the 140% and the hole motif; on the word "But"), T46 (the chart is the world it lands in), T23 / T25 (≤ 6 words, labels as headings), V10, T38 (posted entries dim, nothing thrown away until the page turns), T42, HOOKS §6½, HOOKS §7.
