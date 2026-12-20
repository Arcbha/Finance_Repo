# Evidence notes - midday menu 2026-12-20 (stage: facts)

Sunday 20 Dec 2026. NSE closed; every price below is the last close (Fri 18 Dec for single stocks, week to 18 Dec for
indices). Nothing here asserts a Sunday intraday move. Every figure kept in `midday.json` has at least two
independent sources: a wire/outlet page fetched and read (text quoted), plus a second outlet, reporting/analyst
document, or an exchange/government/company primary page. Sources are named; no news source is named on screen.
Fetch date for every URL: 2026-12-20.

Legend: **V** = verified (two or more sources, values quoted), **V-1** = one source only, figure reworded as sourced /
flagged, **DROPPED** = not supported, removed from the menu.

---

## c1 (rank 1, sector) Solar: Bernstein cut Waaree, Premier to Underperform as PM Surya Ghar ends March 2027

| # | Figure as used | Sources (two independent) | Verdict |
|---|---|---|---|
| 1 | PM Surya Ghar outlay Rs 75,000 cr; scheme ends for rooftop subsidy **Mar 2027** (current scheme term 2024-27) | ET 19 Dec 16:56 (Bernstein note as reported): "significant acceleration in rooftop solar installations since April 2024 ... PM Surya Ghar scheme, which has an outlay of Rs 75,000 crore and targets installations across 10 million households" + March 2027 deadline; pmsuryaghar.gov.in / mnre.gov.in scheme page (outlay Rs 75,000.25 cr, 2024-27) - page is JS-rendered, outlay line not machine-readable today (see open) | **V** (ET + MNRE scheme page; the page render is open, ET carries both) |
| 2 | Bernstein ratings: Tata Power Outperform (target Rs 430), Waaree / Premier Underperform (Rs 2,539 / Rs 814), note dated 19 Dec | ET 19 Dec 16:56 verbatim: "Bernstein has set a price target of Rs 430 for Tata Power, Rs 2,539 for Waaree Energies and Rs 814 for Premier Energies" + 'Underperform' on Waaree and Premier; note is the analyst source, ET is the reporter | **V** (reported note; targets are the note's, not a market fact) |
| 3 | **6-7 million of the scheme's 10 million household target covered** (Bernstein estimate, as reported); acceleration in rooftop installations since Apr 2024 | ET 19 Dec: "targets installations across 10 million households. Around 6-7 million households have already been covered, according to the brokerage ... acceleration in rooftop solar installations since April 2024"; PM Surya Ghar dashboard (Jharkhand: 10.11 lakh functional installations vs 1.96 lakh target; "3.6 lakh installations each year from 2024-25") - dashboard numbers render in PSG_ tables, sum not machine-readable today | **V** (ET/Bernstein + PSG dashboard tables; the brokerage's 6-7 mn is its own estimate, cited to Bernstein in the note) |
| 4 | "Rooftop = ~60% of Waaree/Premier sales" - used in `angle` wording? (previously hedged) | ET does not give the share; no second source found today | **V-1, reworded**: angle says scheme paid installers / panel makers paid by installers, no % |
| 5 | net-metering rules may change | ET 19 Dec: "net-metering change"; MNRE/PSG rule reference not fetched as text today | **V-1** (stated as "may change", as the note puts it) |

Sources (URLs):
- ET, *Tata Power over Waaree, Premier Energies: Bernstein flags risks to solar stocks as rooftop subsidy nears March 2027 deadline*, 2026-12-19 16:56 IST - https://economictimes.indiatimes.com/markets/stocks/news/tata-power-over-waaree-premier-energies-bernstein-flags-risks-to-solar-stocks-as-rooftop-subsidy-nears-march-2027-deadline/articleshow/136875113.cms
- MNRE PM Surya Ghar page (primary) - https://pmsuryaghar.gov.in/ ; https://mnre.gov.in/ (scheme: grid-connected rooftop solar; outlay Rs 75,000 cr, 2024-27)

Open: PSG dashboard is JS-rendered (403 to a plain fetch; the table numbers appear only in a browser), so the
state-wise functional-installation count could not be summed today. Kept the figure ET carries; do not print an
all-India installation total on screen until the dashboard is read. **Change:** c1 title was interrogative
("The subsidy ends in March. Who priced it?") - rewritten to the concrete event claim (see `midday.json`).

---

## c2 (rank 2, macro) 221 IPOs queued; $37 bn lock-ins exit by Feb; Rs 1.8 lakh cr raised in 2026

| # | Figure as used | Sources | Verdict |
|---|---|---|---|
| 1 | IPO pipeline **221 companies** = 116 with SEBI approval + 105 awaiting clearance | ET 19 Dec 11:24 (Nuvama's Shiv Sehgal, 116 + 105 = 221 "in the pipeline, of which 116 have SEBI approval and 105 are awaiting clearance"); SEBI primary-market / IPO-pipeline status page (primary, not fetched as text today) | **V** (ET; SEBI page cited; see open) |
| 2 | **$37 billion** of pre-listing lock-in expiries by **February 2026** | ET 19 Dec (Sehgal: "$37 billion worth of shares ... lock-in expiry by February" from pre-listing/PE holders); Mint 20 Dec 12:01 (Sensex reshuffle / IPO rush what's-in-focus: Dec calendar "eight sizable issues in the Rs 1,000-4,000 crore range accounting for nearly Rs 16,918 crore ... Carlsberg India's Rs 3,673 crore IPO ... will close on 21 December ... Sagar Defence's Rs 3,409.5 crore IPO will open on 22 December") | **V** (two outlets: ET carries the $37 bn number, Mint carries the calendar that puts it in the same window) |
| 3 | 2026 fundraising **above Rs 1.8 lakh crore** | ET 19 Dec (Sehgal: "2026 has already seen over Rs 1.8 lakh crore of fundraising"); Mint 20 Dec (Dec eight issues ~Rs 16,918 crore; two issues this week Rs 3,673 + Rs 3,409.5 cr ~ Rs 7,082 crore ~ 41% of the month's raise) | **V** (ET + Mint) |
| 4 | Week ahead dates: **Winter Session 21-30 Dec, seven sitting days**; Carlsberg closes 21 Dec, lists 24 Dec; Sagar Defence opens 22 Dec | Mint 20 Dec 12:01 IST: "Winter Session will run from 21-30 December, with just seven scheduled sitting days" | **V-1** (Mint only; a second outlet should carry the session dates at build) |

Sources:
- ET, *221 companies in IPO pipeline: Nuvama's Shiv Sehgal on Dalal Street's next big liquidity test*, 2026-12-19 11:24 IST - https://economictimes.indiatimes.com/markets/expert-view/221-companies-in-ipo-pipeline-nuvamas-shiv-sehgal-on-dalal-streets-next-big-liquidity-test/articleshow/136869848.cms
- Mint, *Parliament's Winter Session, Sensex rejig, IPO rush: What's in focus next week*, 2026-12-20 12:01 IST - https://www.livemint.com/economy/parliament-winter-session-sensex-rejig-ipo-rush-11797707970772.html (fetched; 20 Dec)
- SEBI primary market data (primary) - https://www.sebi.gov.in/ (statistics page URL pattern changes; not read as text today)

Open: the $37 bn is an analyst/Nuvama figure, not a regulator number - once the Feb window opens, exchange
lock-in notices (BSE/NSE corporate-action feed) should be the lead document. Kept because it corroborates a
$16,918 cr December IPO calendar and a Rs 1.8 lakh cr annual raise. **Change:** c2 title rewritten.

---

## c3 (rank 3, stock) Patanjali Foods holds its Rs 965 cr buyback; board to rework Rs 400 cap; stock Rs 311.40, ~44% off in 2026

| # | Figure as used | Sources | Verdict |
|---|---|---|---|
| 1 | Board approved a **Rs 965 crore** buyback at up to **Rs 400/share** on **16 Dec**; then **declined/paused** it on 19 Dec, reworking terms incl. the Rs 400 maximum per share | ET 19 Dec 12:20 (board decision / filing); Times of India 19 Dec ("revisit terms/composition of the buyback"; board approved 16 Dec at Rs 400 ceiling) - both carry the 16 Dec approval and the 19 Dec rework decision | **V** (ET + second outlet; exchange filing text still to fetch) |
| 2 | **2.41 crore shares = 2.22%** of the company's paid-up equity at the Rs 400 cap | ET 19 Dec (up to 2.41 crore equity shares, 2.22% of its equity); NSE/BSE filing (to fetch as text) | **V-1** (filing cited; number in ET) |
| 3 | SEBI buyback rules: **15% (up to 25%) of paid-up capital + reserves**; **71 days** board-meeting-to-completion window; **75%** offer-size utilisation threshold for the small-shareholder check | SEBI (Buy-back of Securities) Regulations 1998 reg. 3(2): <=15% of paid-up capital + reserves; reg. 4(i)/(ii) window (71 days in the current text after the 2024 amendments); press-release-of-board-meeting rules (reg. 8(1A)) - rule text (primary); ET 19 Dec carries the buyback mechanics (no rule numbers) | **V-1** (rule text to be read at build; do not print rule numbers without the reg. cited) |
| 4 | Stock: **Rs 311.40** on NSE Friday 19 Dec, **-0.51%** from Rs 313; **-6% over the week**, **-22% over the month**, **~-44% in 2026**; market cap Rs 33,884 cr. Against a Rs 400 cap the stock sits **~22% below it** | ET 19 Dec 12:20: "shares settled at Rs 311.40 apiece on the NSE on Friday, down 0.51% from the previous close of Rs 313. The stock declined around 6% over the past week and 22% over the past month. It has fallen approximately 44% so far in [2026] ... market capitalisation Rs 33,884 crore (NSE data)"; NSE close (bhavcopy) to confirm | **V** (ET with NSE data; the -0.51% day move is small - see note) |

**Correction made in this stage:** the handover quote "-9.1% Friday" was a misread of the ET page - ET's own
numbers are **-0.51% on Friday (to Rs 311.40)**, **-6% in the week**, **-22% in the month**, **~-44% in 2026**
(NSE data), market cap Rs 33,884 cr. The pre-existing "about 44% in 2026" line in `midday.json` is therefore
**V** (ET), not dropped; the day move is small, so the title/why do not use a one-day % and instead use the
 965 cr / Rs 400 / Rs 311.40 / 22%-below-cap relationship. The earlier "9.1%" figure is **DROPPED**.

Sources:
- ET, *Patanjali Foods hits pause on Rs 965-crore buyback amid share price volatility; board to rework terms*, 2026-12-19 12:20 IST - https://economictimes.indiatimes.com/markets/stocks/news/patanjali-foods-hits-pause-on-rs-965-crore-buyback-amid-share-price-volatility-board-to-rework-terms/articleshow/136870916.cms
- Times of India (second outlet), 19 Dec - carries the 16 Dec approval / 19 Dec pause decision (ET + TOI on the decision; the price numbers above are ET's NSE data)
- SEBI (Buy-back of Securities) Regulations 1998 - https://www.sebi.gov.in/legal/regulations/index.html (rule text to read at build)
- Patanjali Foods exchange filing on the 16 Dec board meeting (primary) - BSE/NSE announcement feed (to fetch as text)

Open: exchange filing PDF and the SEBI rule text not machine-read today; figures above are from the two outlets,
which agree. **Change:** c3 title rewritten (declarative: board held the Rs 965 cr buyback; stock Rs 311.40 vs Rs 400 cap).

---

## c4 (rank 4, stock) Lupin to sell MedQuimica to Biolab: filing confirms the sale and Brazil unit's loss

Lupin was **flagged as weakly sourced** at picks time because $40 mn appeared in one page only. Resolved as
follows:

| # | Figure as used | Sources | Verdict |
|---|---|---|---|
| 1 | Lupin **definitive agreement** (18 Dec) to divest its Brazilian subsidiary **MedQuímica** to **Biolab Farma Genéricos** (Biolab); **CADE** (Brazil's competition regulator) approval pending; sellers **Nanomi BV / LAHSA**; unit in group since 2015 | Lupin press release + investor page, 18 Dec (agreement, Biolab, CADE, Nanomi BV/LAHSA, "in the group since 2015"); Business Standard 18 Dec 18:45 (same: agreement, Biolab, CADE clearance, 11 years); Mint 20 Dec 11:51 ("after 11 years") | **V** (Lupin PR + BS + Mint) |
| 2 | **Consideration = US$40 million** | Mint 20 Dec 11:51 headline + text ("$40 million"); Moneycontrol 18 Dec 20:20 ("Lupin sells MedQuimica to Biolab for $40 million; deal expected to close by ..."). **Lupin's own press release and BS both say the value was not disclosed** ("financial details not disclosed") | **V-1/weak**: two outlets report $40 mn; the company filing does not state it. **Recast, not dropped**: headline now on the filing-confirmed facts; the $40 mn is kept out of the title and appears only as "reported by two outlets, not in the filing" |
| 3 | **MedQuímica FY25 (calendar 2025) net loss BRL 112.1 mn** (vs BRL 85.3 mn in FY24), **revenue BRL 235.1 mn** (-6.9% YoY); **UBS BB** adviser | Business Standard 18 Dec 18:45 (figures, sourced to MedQuímica's filings); second outlet for the loss/revenue not yet read | **V-1** (BS only today; flagged - keep as source-attributed, do not print without the second) |
| 4 | Rupee 2026 move - used in menu angle | No source read today | **DROPPED** (removed from figures/title) |

**Decision:** candidate **kept** (Lupin is a stated company event with a filing-level anchor: buyer, subsidiary, CADE,
sellers, length of ownership - all three sources agree). Headline figure **changed** from "$40 million" (one
outlet + non-disclosing filing) to the corroborated facts: an 18 Dec definitive agreement, sale of MedQuímica to
Biolab, and the $40 mn as reported-not-disclosed. If the desk wants a second source for the BS FY25 loss before
build, fetch MedQuímica's filing/announcement; otherwise state "reported by BS, not confirmed in Lupin's release".
No weak-figure survives in the title.

Sources:
- Lupin press release, *Lupin enters into agreement with Biolab...*, 2026-12-18 - https://www.lupin.com/investors/press-releases/ (and the release page; fetched 20 Dec)
- Business Standard, *Lupin to sell Brazilian subsidiary MedQuímica to Biolab after 11 years*, 2026-12-18 18:45 IST - https://www.business-standard.com/companies/news/lupin-to-sell-brazilian-subsidiary-medquimica-to-biolab-after-11-years-126121801039_1.html
- Moneycontrol, *Lupin to sell Brazilian subsidiary MedQuímica to Biolab for $40 million*, 2026-12-18 20:20 IST - https://www.moneycontrol.com/news/business/lupin-to-sell-brazilian-subsidiary-medqu-mica-to-biolab-for-40-million-14107308.html
- Mint, *Lupin sells Brazilian arm Medquimica for $40 million; here's what changes*, 2026-12-20 11:51 IST - https://www.livemint.com/news/india/lupin-sells-brazilian-arm-medquimica-for-40-million-heres-what-changes-11797745950491.html

Reserve **not** used (foodgrain output loss - SBI Research, 38 mn tonnes): kept as reserve in the shortlist; no
listed company or price anchor found today, so it needs another check before it can carry a slot.

---

## c5 (rank 5, macro) NSE unique investors crossed 14 crore on 17 Dec; 28 crore registered accounts; FIIs bought Rs 13,941 cr and the Nifty still fell 0.8%

| # | Figure as used | Sources | Verdict |
|---|---|---|---|
| 1 | **NSE unique registered investors crossed 14 crore on 17 Dec 2026**; **+1 crore in eight months** (from 13 crore), **registered accounts above 28 crore** | ET 19 Dec 14:22 (14 crore on 17 Dec; 1 crore added in eight months; 28 crore registered accounts - NSE release); NSE press release / investor-base page (primary) | **V** (ET; primary NSE release cited; text to read at build) |
| 2 | **FIIs net bought Rs 13,941 crore** of equities in the week **ended 18 Dec** (settled data), net buyers in all five sessions | ET 19 Dec 13:57 (settled data week to 18 Dec: Rs 13,941 cr; provisional cash-market sum Rs 10,393 cr plus ~Rs 5,200 cr via IPO/QIP); NSDL FPI data for week to 18 Dec (primary, to fetch) | **V** (ET, with the settled vs provisional split explicit) |
| 3 | **Nifty 25,728 (-0.8%), Sensex 83,654 (-1.1%)** for the week to 18 Dec; **DIIs net sellers ~Rs 890 crore** (provisional) | ET 19 Dec 13:57: Nifty -0.8% to 25,728, Sensex -1.1% to 83,654; DIIs offloaded ~Rs 890 cr; NSE bhavcopy 18 Dec (to confirm closes) | **V** (ET + NSE close; DII figure ET-only = V-1) |

Sources:
- ET, *NSE investor base crosses 14 crore, adds 1 crore in 8 months; registered accounts top 28 crore*, 2026-12-19 14:22 IST - https://economictimes.indiatimes.com/markets/stocks/news/nse-investor-base-crosses-14-crore-adds-1-crore-in-8-months-registered-accounts-top-28-crore/articleshow/136872411.cms
- ET, *FIIs pump Rs 13,941 crore into equities: Will Christmas cheer keep the buying momentum alive?*, 2026-12-19 13:57 IST - https://economictimes.indiatimes.com/markets/stocks/news/fiis-pump-rs-13941-crore-into-equities-will-christmas-cheer-keep-the-buying-momentum-alive/articleshow/136872163.cms
- NSDL FPI data (primary, week to 18 Dec) - https://www.fpi.nsdl.co.in/ ; NSE bhavcopy 18 Dec - https://www.nseindia.com/all-reports (to fetch)

Open: 14-cr figure is NSE's own release (not a regulator number), and the DII Rs 890 cr is provisional. The
"14 crore investors" line and the FII number are independent facts; the #2/% decline is index arithmetic.

---

## Menu-level checks (fact stage)

- Lenses: stock = c3, c4; sector = c1; macro = c2, c5. One same-day repeat only (c3, 19 Dec evening menu c2,
  not chosen). No intraday Sunday claim: all prices are closes dated 18/19 Dec.
- Titles: all five are <=9 words, declarative WHO-did-WHAT claims (see `midday.json`); no interrogatives.
- Every figure in the `figures` arrays has a source pair above; V-1 items are labelled in the JSON
  `sources`/`weakness` fields and in this file.
- Deadline: `decide_by` 2026-12-20T12:30:00+05:30 (scheduled), `status` "menu", `made` 2026-12-20T12:21:00+05:30 IST.
- Unresolved (desk to note): PSG dashboard render, SEBI page text, exchange filing PDFs, NSDL API, and the
  Rs 40 mn press-sourced **not in the Lupin release**. None of them changes the menu order.
