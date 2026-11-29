# evening-2026-11-29-2 — facts + case plan (storyteller, 2026-11-29)

Evening deep dive · `Lens: sector` (IPO market structure) · pilot 1 of the story shapes.
Story input: news/inbox/evening-2026-11-29-2/article.md (never named or shown on screen, T36).

**Stake:** before an IPO lists, its price is already set off any exchange, by deals with no guarantee; SEBI now wants that trade inside an exchange.

## Facts (two named sources each)

| F# | fact | source 1 | source 2 | note |
|---|---|---|---|---|
| F1 | SEBI chairman Tuhin Kanta Pandey said on Sat 28 Nov 2026 SEBI is considering "a separate exchange, a trading exchange, for pre-IPO shares" and will issue a consultation paper soon; no timeline given | Investing.com India, https://in.investing.com/news/stock-market-news/indias-sebi-weighs-exchange-platform-for-preipo-shares-5728923 | Marketcalls, https://www.marketcalls.in/ipo/sebi-working-on-a-separate-pre-ipo-exchange.html | also the story input; Bloomberg 2026-11-28 headline https://www.bloomberg.com/news/articles/2026-11-28/india-s-sebi-weighs-exchange-platform-for-pre-ipo-shares |
| F2 | Scope: only companies preparing an IPO, not the wider unlisted market (lakhs of companies); investor safeguards and extra disclosure being worked on | Investing.com India (F1 URL) | Marketcalls (F1 URL) | |
| F3 | SEBI advisory PR No. 75/2026, dated Mon **23 Nov 2026**: GMP figures are "unofficial, unverified, and unregulated"; publication "may be discontinued across the securities market"; SEBI-registered intermediaries "advised to refrain from publishing" GMP | SEBI primary, https://www.sebi.gov.in/sebi_data/attachdocs/nov-2026/1795441481174.pdf (read in full) | Corplawupdates, https://www.corplawupdates.in/updates/sebi-gmp-advisory-grey-market-premium-ipos-2026 · Marketcalls, https://www.marketcalls.in/market-regulations/sebi-asks-registered-intermediaries-stop-publishing-ipo-gmp.html | date verified: Monday 23 Nov (not 24). It is an advisory ("may be discontinued", "advised to refrain"), not a legal ban on deals: say "asked to stop", never "banned" |
| F4 | SEBI on how GMP trades work: "executed outside the exchange framework, are not subject to regulatory oversight, carry no settlement guarantee or investor protection, and follow no formal price-discovery process"; in a dispute, no exchange grievance redressal or smartodr.in | SEBI primary PDF (F3) | Corplawupdates (F3 URL) | SEBI's own words |
| F5 | SEBI, 17 Jun 2026: platforms trading unlisted shares are "neither authorized nor recognized by SEBI"; only recognised stock exchanges may provide a platform for trading "to-be-listed" and listed companies' securities | Business Today, https://businesstoday.in/markets/stocks/story/sebi-warns-investors-against-trading-unlisted-shares-on-unauthorised-platforms-537513-2026-06-17 | Republic World, https://www.republicworld.com/business/sebi-warns-investors-unauthorized-unlisted-stock-platforms-2026-06-17-128744 | PR No. 32/2026 per search; paraphrase on screen |
| F6 | First floated: 21 Aug 2025, FICCI event, Pandey: "on a pilot basis for a regulated venue where pre-IPO companies can choose to trade subject to certain disclosures" | Free Press Journal, https://www.freepressjournal.in/business/sebi-may-introduce-regulated-platform-for-pre-ipo-companies | DT Next, https://www.dtnext.in/news/business/sebi-chairman-hints-at-introducing-regulated-platform-for-pre-ipo-companies-844050 | history line ("15 months ago"); both reporters (not Pandey) wrote it "may replace" the grey market: attribute as reports if used |
| F7 | National Stock Exchange of India IPO: price ₹1,785 (top of ₹1,700–1,785 band), retail minimum 8 shares = ₹14,280, issue ₹22,562 crore all offer for sale; listed **on BSE** on 24 Sep 2026, opened ₹1,800 | Outlook Money, https://www.outlookmoney.com/invest/nse-ipo-listing-share-price-market-cap-gmp-subscription-details | Chittorgarh, https://www.chittorgarh.com/ipo/nse-ipo/3151/ | issue size: ₹22,561.57 cr (Outlook) vs ₹22,562.71 cr (Chittorgarh): show "₹22,562 crore" or "₹22,500+ crore" |
| F8 | Before its IPO, National Stock Exchange of India shares were quoted off-exchange (unlisted market) at about ₹2,000: ₹1,900–2,100 (1 Sep 2026); ₹2,025–2,040 (early Sep 2026) | Outlook Money, https://www.outlookmoney.com/invest/ahead-of-nses-mega-ipo-unlisted-share-frenzy-heats-up-smart-move-or-risky-bet | Invest with Mithun, https://investwithmithun.com/nse-ipo/ | say "about ₹2,000"; both say pre-IPO shares are locked in six months after listing |
| F9 | 2025 was an all-time high: 365+ IPOs raised ₹1.95 lakh crore; 106 mainboard IPOs raised ₹1.83 lakh crore (Motilal Oswal data) | Business Today, https://www.businesstoday.in/markets/ipo-corner/story/335-ipos-raised-rs-195-lakh-crore-in-2025-ew-age-sectors-young-firms-drive-ipo-boom-508201-2025-12-26 | Deccan Chronicle, https://deccanchronicle.com/business/indias-ipo-market-raises-record-rs-195-lakh-crore-in-cy-2025-1926297 | Business Standard (373 issues, ₹1.95 trn) agrees on the amount; counts differ (335/365/373): show the ₹ figure, not the count of all IPOs. 2026 year-to-date totals conflict (₹1.10 trn Sep AIBI, ₹1.43 / ₹1.77 lakh cr): **not used** |
| F10 | Pandey: the proposal is one of several steps being looked at because India's IPO market grew fast over the past three to four years | story input (article.md) | Investing.com India (F1 URL) | |
| F11 | Not yet known: operator, timeline, rulebook, eligibility | Marketcalls (F1 URL) | Investing.com India (F1 URL: "not yet approved", no implementation date) | |

Rupee maths check (F7, F8): 8 × ₹2,000 = ₹16,000; 8 × ₹1,785 = ₹14,280; gap ₹1,720. 8 × ₹1,800 (BSE open) = ₹14,400.

## Shape block

- `Shape: case-file` — shapeWhy: the exchange that runs India's market had its own shares priced outside any exchange; that looks wrong, so the post solves it clue by clue.
- **Puzzle (cover):** "SEBI hid the IPO price tag. Why build a market?" (9 words). Alternative: "Before an IPO lists, who sets its price?"
- `Insight:` (slide 2) pre-IPO shares already trade; the grey market is an exchange with no guarantee. SEBI is choosing to bring that trade inside a regulated exchange, not only to silence its number. Holds on F3–F5 + F1 (SEBI's own words: off-exchange, no guarantee; only exchanges may run such trading; now "a trading exchange for pre-IPO shares").
- `Dinner number:` National Stock Exchange of India shares traded at about ₹2,000 outside any exchange; its IPO price was ₹1,785, and it listed on BSE (F7, F8). On slide 2.
- `Rupee maths:` (slide 4) For example: 8 shares of National Stock Exchange of India bought off-exchange at ₹2,000 = ₹16,000. The same 8 shares in the IPO = ₹14,280. ₹1,720 more, and locked in for six months (F7, F8).
- History line: first floated 21 Aug 2025 as a pilot (F6).
- Practical: **National Stock Exchange of India** (listed on BSE since 24 Sep 2026) and **BSE** are listed exchange operators; SEBI says only recognised exchanges may run trading in to-be-listed shares (F5); SEBI has not said who runs the new venue (F11). The post says that, never more. Brokers, CDSL, KFin Technologies: no two-source tie found, so not named.

## Case plan (8 slides)

| # | slot | kind | clue | heading (≤ 8) | body (≤ 25) | openLine → next pays | artFact | cites |
|---|---|---|---|---|---|---|---|---|
| 1 | signature | cover | the puzzle | SEBI hid the IPO price tag. Why build a market? | (cover: date "29 November" not needed; deep dive) | "Why build a market?" → 2 shows a market already exists | a price tag on an IPO share, taped over, while a doorway marked EXCHANGE is being built behind it | F1, F3 |
| 2 | data | number | the market already exists | NSE's own shares traded off any exchange | Unlisted shares are not on any exchange. Before its IPO, National Stock Exchange of India traded there near ₹2,000. IPO price: ₹1,785. | "Who said that price was fine?" → 3: nobody; SEBI calls it unregulated | ₹2,000 tag hanging above the ₹1,785 line, the gap shaded | F7, F8 |
| 3 | signature-follow | document | SEBI's 23 Nov advisory | SEBI asks everyone to stop quoting GMP | GMP, grey market premium, is the extra price IPO shares fetch before listing. SEBI, 23 Nov: "unofficial, unverified, and unregulated." + Follow Rupee Mechanics | "So how does that trade even happen?" → 4 walks the trade | the advisory typeset as a stamped page over the taped-over price tag (cover echo: the tag again, new pose) | F3 |
| 4 | explainer | steps | how a grey-market deal works | A grey market deal runs on trust | Grey market means deals outside any exchange. No settlement guarantee: nobody makes sure shares and money swap. Dispute? No exchange helps. For example: ₹16,000 vs ₹14,280. | "Now picture this trade on a real exchange." → 5: the chairman says exactly that | three steps on a handshake chain; the third link drawn open (no guarantee) | F4, F7, F8 |
| 5 | wild | quote | the reveal: the price-setter moves inside | "A trading exchange, for pre-IPO shares" | SEBI chairman Tuhin Kanta Pandey, 28 Nov. Only companies preparing an IPO. A consultation paper (a draft the public can comment on) comes first. | "Why now?" → 6: the money size | real photo of Tuhin Kanta Pandey, the quote beside it; grey alley light spilling into an exchange door | F1, F2 |
| 6 | data | data-art | the money behind it | IPOs raised ₹1.95 lakh crore in 2025 | An all-time high. SEBI says IPOs grew fast for three to four years. It first floated a pilot venue in August 2025. | "But the rulebook is still blank." → 7: what we don't know | the ₹1.95 lakh crore drawn as a river through an IPO gate, the 2025 bar towering; an Aug 2025 marker | F9, F10, F6 |
| 7 | explainer + cta | versus | what changes / what's unknown | Grey market now vs an exchange later | Now: no guarantee, no redress. Later: rules and disclosure. Unknown: who runs it, when. Only exchanges like BSE may run such trading. | CTA (comment-pick): "NSE, BSE or a new exchange: who should run it? Comment your pick." | split: dark alley handshake vs lit trading floor; the operator's chair empty with a "?" | F4, F5, F11, F1 |
| 8 | end + follow | — | solo follow | — | — | — | — | — |

Kinds: number · document · steps · quote · data-art · versus (6, no neighbours share). Reveal (who sets the price → soon, a regulated exchange) lands on slide 5. No outline kickers; no count-list headlines.

Word notes for the builder: on slide 7 the body uses "BSE" (a listed company by its full listed name, "BSE"); slide 2 heading uses "NSE" as the short form after the body gives "National Stock Exchange of India" — if the full-name gate reads headings, switch the heading to "India's biggest exchange traded off any exchange".

- **Screenshot slide:** 2 — the claim, the dinner number and our wordmark stand alone on WhatsApp.
- **ctaKind:** `comment-pick` (not save-question).
- Jargon first-use: unlisted (2), GMP + grey market premium (3), grey market + settlement guarantee (4), consultation paper (5), lock-in (4, "locked in for six months" if the rupee line carries it). Added to studio/glossary.json.

## Photo
- Tuhin Kanta Pandey, Wikimedia Commons, 1080×1080: https://commons.wikimedia.org/wiki/File:Tuhin_Kanta_Pandey.jpg (file https://upload.wikimedia.org/wikipedia/commons/5/52/Tuhin_Kanta_Pandey.jpg) → slide 5. Downloaded 2026-11-29 → assets/tuhin-kanta-pandey.jpg (no watermark).
- Backup: SEBI Bhavan, Mumbai, Commons 2048×1536: https://commons.wikimedia.org/wiki/File:SEBI_Bhavan.jpg (file https://upload.wikimedia.org/wikipedia/commons/c/cc/SEBI_Bhavan.jpg).
- NOT downloaded: upload.wikimedia.org returned HTTP 429 (too many requests) on 2026-11-29 04:19 UTC; the retry was blocked by the session's permission check. Download later into assets/ as `tuhin-kanta-pandey.jpg` / `sebi-bhavan.jpg`.

## Single-source / not used
- Pandey: "IPO prices must be decided by investors; a regulator can't say if a price is right" — Marketcalls only: not used.
- NSE's GMP ₹38 on listing morning — Outlook Money only: not used.
- SBI Funds Management: unlisted ₹790–865 vs listing ₹613 (−29 %) — Outlook Money only: not used.
- A 2026 IPO where GMP and listing diverged sharply: only small tracker sites (ipoguru, dev.to, ipomarket) with no second reputable source — not used; NSE (F7/F8) replaces it as the divergence case (off-exchange price vs IPO price).
- 2026 year-to-date IPO totals: sources conflict — not used.
- Depositories discussed in Aug 2025 (DT Next only) — not used.

## Structure
HOOK: SEBI hid the pre-IPO price. Why build a market?
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (proof): National Stock Exchange of India's shares traded off any exchange at about ₹2,000; its IPO price was ₹1,785 and its first trade ₹1,800. (slide 2)
BODY 1 — insight: SEBI's 23 Nov advisory calls GMP "unofficial, unverified, and unregulated"; a grey market deal runs on a dealer's word, with no settlement guarantee: 8 shares cost ₹16,000 off-exchange vs ₹14,280 in the IPO. (slides 3–4)
REHOOK 1: A trading exchange, for pre-IPO shares.
BODY 2 — insight: 2025 was India's biggest IPO year (₹1.95 lakh crore); SEBI floated a pilot venue in August 2025. (slide 6)
REHOOK 2: But the rulebook is still blank.
CLOSING: Grey market now, an exchange later: who runs it and when is still open. (slide 7)
CTA: National Stock Exchange of India, BSE or a new exchange: who should run it? Comment your pick.
