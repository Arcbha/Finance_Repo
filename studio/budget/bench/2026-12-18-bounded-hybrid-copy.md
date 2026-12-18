# Copy benchmark · 2026-12-18-bounded-hybrid (replayed shipped headlines and deks, DeepSeek body and visual plan)

DeepSeek slide copy (engine/slide_build.py, one tool-free call + re-asks) against the shipped copy, judged by the same
engine checks. Budget $0.25. Billing pending daily reconciliation. Estimated $0.0105.

| edition | calls | tokens in/out | est $ | DeepSeek slides valid | shipped slides valid |
|---|---|---|---|---|---|
| premarket-2026-12-17 | 3 | 5339/1943 | 0.0017 | 6/6 | 3/6 |
| premarket-2026-12-18 | 3 | 6867/2944 | 0.0023 | 5/6 | 6/6 |
| postmarket-2026-12-16 | 3 | 4195/2368 | 0.0016 | 6/6 | 2/6 |
| postmarket-2026-12-17 | 2 | 2431/1322 | 0.0009 | 6/6 | 3/6 |
| midday-2026-12-16 | 2 | 2161/808 | 0.0007 | 4/5 | 3/5 |
| midday-2026-12-17 | 3 | 3416/2064 | 0.0013 | 5/6 | 4/6 |
| evening-2026-12-16 | 2 | 2839/1532 | 0.0011 | 6/6 | 5/6 |
| evening-2026-12-17 | 2 | 2278/1429 | 0.0009 | 6/6 | 2/6 |

47 slides across 8 editions. Counts estimate composed text before rendering.

## premarket-2026-12-17

| slide | shipped heading · dek | DeepSeek heading · dek | DeepSeek checks |
|---|---|---|---|
| 2 | **The Sensex fell a third straight day.** · Wall Street's chipmakers rallied, but Indian investors face a lower open. GIFT Nifty, an early read on India's open, points lower. (49w, stack-top-left, rows) | **The Sensex fell a third straight day.** · Wall Street's chipmakers rallied, but Indian investors face a lower open. GIFT Nifty, an early read on India's open, points lower. (47w, magazine-columns, para) | ✓ |
| 3 | **Chips rallied on a US–China report.** · US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US and China may cooperate on chips. (46w, split-vertical, bullets) | **Chips rallied on a US–China report.** · US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US and China may cooperate on chips. (41w, split-horizontal, para) | ✓ |
| 4 | **Indian IT stocks: Nifty IT up 19%, Asia's IT down 28%.** · Nifty IT's lead over Asia's IT is the widest since 2000. Separately, India signed three trade pacts in six days. (43w, stack-bottom, rows) | **Indian IT stocks: Nifty IT up 19%, Asia's IT down 28%.** · Nifty IT's lead over Asia's IT is the widest since 2000. Separately, India signed three trade pacts in six days. (43w, stack-bottom, bullets) | ✓ |
| 5 | **Tankers reportedly hit near Hormuz; Brent rises.** · For oil importers, tanker attacks near Hormuz are reported. (36w, frame-in-frame, bullets) | **Tankers reportedly hit near Hormuz; Brent rises.** · For oil importers, tanker attacks near Hormuz are reported. (32w, full-bleed-caption, para) | ✓ |
| 6 | **Patanjali Foods approves a buyback.** · For investors, Honasa's block deal and Patanjali's buyback were reported before the open. (58w, inset-zoom, numbered) | **Patanjali Foods approves a buyback.** · For investors, Honasa's block deal and Patanjali's buyback were reported before the open. (43w, annotated-object, numbered) | ✓ |
| 7 | **Today's watch: Accenture's results and India's IT lead.** · For Indian investors, Accenture reports today; its guidance will show demand for Indian IT services. (51w, corner-stack, bullets) | **Today's watch: Accenture's results and India's IT lead.** · For Indian investors, Accenture reports today; its guidance will show demand for Indian IT services. (44w, stack-top-left, numbered) | ✓ |

## premarket-2026-12-18

| slide | shipped heading · dek | DeepSeek heading · dek | DeepSeek checks |
|---|---|---|---|
| 2 | **GIFT Nifty points higher for India's open.** · For retail investors: GIFT Nifty, Nifty futures traded abroad, signals a higher open. (36w, stack-top-left, rows) | **GIFT Nifty points higher for India's open.** · For retail investors: GIFT Nifty, Nifty futures traded abroad, signals a higher open. (24w, split-vertical, rows) | ✓ |
| 3 | **Nvidia rose 11% as chips ran a second day.** · For investors in US tech, Nvidia's run lifted the whole chip index. (29w, split-vertical, rows) | **Nvidia rose 11% as chips ran a second day.** · For investors in US tech, Nvidia's run lifted the whole chip index. (26w, full-bleed-caption, para) | ✓ |
| 4 | **Micron, a memory-chip maker, fell about 8% after the close.** · For memory-chip stock holders, Micron's weak outlook cooled the rally after the close. (30w, stack-bottom, rows) | **Micron, a memory-chip maker, fell about 8% after the close.** · For memory-chip stock holders, Micron's weak outlook cooled the rally after the close. (27w, inset-zoom, para) | ✓ |
| 5 | **Accenture beat revenue estimates; shares rose 7% pre-market.** · For IT investors, its outlook lifted the stock in US pre-market trading. (25w, frame-in-frame, rows) | **Accenture beat revenue estimates; shares rose 7% pre-market.** · For IT investors, its outlook lifted the stock in US pre-market trading. (24w, statement, para) | ✓ |
| 6 | **India signed a free trade agreement with the EU on Wednesday.** · For exporters, almost every product line and nearly all EU-bound trade value is covered. (35w, inset-zoom, rows) | **India signed a free trade agreement with the EU on Wednesday.** · For exporters, almost every product line and nearly all EU-bound trade value is covered. (41w, magazine-columns, rows) | ✗ 41 words exceed the shipped length of 35 |
| 7 | **The rupee at 92.3 and the chip rally set the open.** · For importers and travellers, a weaker rupee makes imports dearer; the chip rally sets the tone. (37w, corner-stack, rows) | **The rupee at 92.3 and the chip rally set the open.** · For importers and travellers, a weaker rupee makes imports dearer; the chip rally sets the tone. (35w, timeline-rail, numbered) | ✓ |

## postmarket-2026-12-16

| slide | shipped heading · dek | DeepSeek heading · dek | DeepSeek checks |
|---|---|---|---|
| 2 | **Every index down, and the fear gauge up.** · Every index closed against investors. Declines outnumbered advances 1,935 to 1,149. (49w, split-horizontal, rows) | **Every index down, and the fear gauge up.** · Every index closed against investors. Declines outnumbered advances 1,935 to 1,149. (35w, statement, rows) | ✓ |
| 3 | **Four reasons, one of them new.** · The India–EU investment pact ended without a deal. US 10-year yields above 4.85% added pressure. (54w, split-vertical, bullets) | **Four reasons, one of them new.** · The India–EU investment pact ended without a deal. US 10-year yields above 4.85% added pressure. (36w, stack-bottom, para) | ✓ |
| 4 | **PSU banks and IT dragged; steel held.** · PSU bank and IT holders fell hard. Steel steadied while state lenders slid 3.6%. (41w, split-horizontal, rows) | **PSU banks and IT dragged; steel held.** · PSU bank and IT holders fell hard. Steel steadied while state lenders slid 3.6%. (30w, magazine-columns, rows) | ✓ |
| 5 | **One lender can fall more than 12% before lunch.** · Bank of Maharashtra shareholders saw a 12% intraday slide, then a close 9.0% lower. (71w, numeral-bleed, numbered) | **One lender can fall more than 12% before lunch.** · Bank of Maharashtra shareholders saw a 12% intraday slide, then a close 9.0% lower. (32w, numeral-bleed, rows) | ✓ |
| 6 | **Five moves worth reading on a red day.** · Deals and a dividend landed while the index fell. Happiest Minds shareholders learn the share swap. (87w, cards-grid, numbered) | **Five moves worth reading on a red day.** · Deals and a dividend landed while the index fell. Happiest Minds shareholders learn the share swap. (42w, split-vertical, numbered) | ✓ |
| 7 | **What has to change on Thursday.** · The same two triggers have to clear for investors. The EU pact leg and the US 10-year yield are the ones to watch. (94w, split-vertical, bullets) | **What has to change on Thursday.** · The same two triggers have to clear for investors. The EU pact leg and the US 10-year yield are the ones to watch. (47w, split-horizontal, bullets) | ✓ |

## postmarket-2026-12-17

| slide | shipped heading · dek | DeepSeek heading · dek | DeepSeek checks |
|---|---|---|---|
| 2 | **Nifty opened at 25,596 and ended roughly flat.** · For investors, the index ended near where it began; the close is not confirmed. (33w, split-horizontal, para) | **Nifty opened at 25,596 and ended roughly flat.** · For investors, the index ended near where it began; the close is not confirmed. (25w, stack-bottom, rows) | ✓ |
| 3 | **Prices rose for a 13th straight month, above the RBI's band.** · For households, November prices were 6.17% above a year earlier, past the RBI's 6% upper limit. (53w, stack-top-left, para) | **Prices rose for a 13th straight month, above the RBI's band.** · For households, November prices were 6.17% above a year earlier, past the RBI's 6% upper limit. (36w, split-vertical, rows) | ✓ |
| 4 | **The rupee slid past 92 to the dollar in early trade.** · For investors and importers, a weaker rupee makes imports costlier; this is early-trade data. (39w, magazine-columns, rows) | **The rupee slid past 92 to the dollar in early trade.** · For investors and importers, a weaker rupee makes imports costlier; this is early-trade data. (30w, inset-zoom, rows) | ✓ |
| 5 | **Patanjali Foods fell about 9% despite a ₹965 crore buyback.** · Shareholders saw a buyback at up to ₹400 a share, yet the stock fell to ₹300. (75w, numeral-bleed, numbered) | **Patanjali Foods fell about 9% despite a ₹965 crore buyback.** · Shareholders saw a buyback at up to ₹400 a share, yet the stock fell to ₹300. (30w, diagonal, rows) | ✓ |
| 6 | **Food prices rose 9.04%, the fastest of the three.** · For households, each figure compares prices with a year earlier. (43w, split-vertical, numbered) | **Food prices rose 9.04%, the fastest of the three.** · For households, each figure compares prices with a year earlier. (26w, centered-poster, numbered) | ✓ |
| 7 | **The rupee, inflation and Patanjali: what to watch.** · For investors, each one shows up in prices or in the share price. (45w, timeline-rail, bullets) | **The rupee, inflation and Patanjali: what to watch.** · For investors, each one shows up in prices or in the share price. (33w, stack-bottom, bullets) | ✓ |

## midday-2026-12-16

| slide | shipped heading · dek | DeepSeek heading · dek | DeepSeek checks |
|---|---|---|---|
| 2 | **A loss on the books, a gain on the screen.** · Rico Auto Industries Ltd closed at ₹103.24 on 16 December, up from ₹98.56 the day before. (61w, stack-top-left, rows) | **A loss on the books, a gain on the screen.** · Rico Auto Industries Ltd closed at ₹103.24 on 16 December, up from ₹98.56 the day before. (35w, statement, para) | ✓ |
| 3 | **Freight burned the profit.** · Ocean transit stretched; Rico Auto Industries Ltd flew parts. (34w, stack-bottom, bullets) | **Freight burned the profit.** · Ocean transit stretched; Rico Auto Industries Ltd flew parts. (25w, split-horizontal, para) | ✓ |
| 4 | **Freight ate the profit.** · Rico Auto Industries Ltd paid this in operating cost. EBITDA — profit before interest, tax and depreciation — fell to ₹5.9 crore. (24w, split-vertical, para) | **Freight ate the profit.** · Rico Auto Industries Ltd paid this in operating cost. EBITDA — profit before interest, tax and depreciation — fell to ₹5.9 crore. (33w, centered-poster, para) | ✗ 33 words exceed the shipped length of 24 |
| 5 | **₹225 crore more revenue, a quarter that still lost money.** · Rico Auto Industries Ltd turned ₹852.4 crore of revenue into a loss. Operating cost rose faster than sales. (68w, numeral-bleed, rows) | **₹225 crore more revenue, a quarter that still lost money.** · Rico Auto Industries Ltd turned ₹852.4 crore of revenue into a loss. Operating cost rose faster than sales. (36w, split-vertical, para) | ✓ |
| 6 | **The cost was temporary. The talks are the test.** · Air freight ends mid-Q3, Rico Auto Industries Ltd says. (34w, corner-stack, bullets) | **The cost was temporary. The talks are the test.** · Air freight ends mid-Q3, Rico Auto Industries Ltd says. (23w, stack-bottom, para) | ✓ |

## midday-2026-12-17

| slide | shipped heading · dek | DeepSeek heading · dek | DeepSeek checks |
|---|---|---|---|
| 2 | **Gold is most of the loans at Muthoot and IIFL.** · Gold-loan borrowers depend on gold's price. Gold is 92% of Muthoot's loans and 53% of IIFL's. (32w, split-horizontal, rows) | **Gold is most of the loans at Muthoot and IIFL.** · Gold-loan borrowers depend on gold's price. Gold is 92% of Muthoot's loans and 53% of IIFL's. (28w, split-vertical, rows) | ✓ |
| 3 | **RBI caps gold loans at 85%, 80% or 75% of gold's value.** · Gold-loan borrowers get a lower cap as the loan grows. Bigger loans get the lower cap, and it holds every day. (46w, stack-bottom, rows) | **RBI caps gold loans at 85%, 80% or 75% of gold's value.** · Gold-loan borrowers get a lower cap as the loan grows. Bigger loans get the lower cap, and it holds every day. (42w, numeral-bleed, rows) | ✓ |
| 4 | **A 10% gold fall can push a ₹75 loan past its cap.** · Gold-loan borrowers hold a cushion that a price fall can use up. (55w, stack-top-left, numbered) | **A 10% gold fall can push a ₹75 loan past its cap.** · Gold-loan borrowers hold a cushion that a price fall can use up. (41w, diagonal, numbered) | ✓ |
| 5 | **Muthoot and IIFL carry the risk when gold falls.** · A bigger share of gold backs each loan when gold falls, so lenders' cushion thins. (40w, diagonal, para) | **Muthoot and IIFL carry the risk when gold falls.** · A bigger share of gold backs each loan when gold falls, so lenders' cushion thins. (38w, statement, para) | ✓ |
| 6 | **Muthoot and IIFL grew their gold loans sharply in a year.** · Lenders grew their gold-loan books fast, to 30 September 2026. More loans means more borrowers depending on gold's price. (42w, cards-grid, rows) | **Muthoot and IIFL grew their gold loans sharply in a year.** · Lenders grew their gold-loan books fast, to 30 September 2026. More loans means more borrowers depending on gold's price. (37w, magazine-columns, rows) | ✓ |
| 7 | **Muthoot and IIFL are only as safe as gold's price.** · RBI's cap has applied to lenders since 1 April 2026. (31w, split-vertical, para) | **Muthoot and IIFL are only as safe as gold's price.** · RBI's cap has applied to lenders since 1 April 2026. (33w, statement, para) | ✗ 33 words exceed the shipped length of 31 |

## evening-2026-12-16

| slide | shipped heading · dek | DeepSeek heading · dek | DeepSeek checks |
|---|---|---|---|
| 2 | **A $550 toll on a $1 million trade.** · India's index-futures market pays about $550 per $1m round-trip. America pays $2.08. (43w, numeral-bleed, numbered) | **A $550 toll on a $1 million trade.** · India's index-futures market pays about $550 per $1m round-trip. America pays $2.08. (34w, stack-top-left, para) | ✓ |
| 3 | **After April's tax hike, India's toll is the world's highest.** · A global cost study finds India's index-futures market has the highest toll, after April's STT hike. (48w, stack-bottom, bullets) | **After April's tax hike, India's toll is the world's highest.** · A global cost study finds India's index-futures market has the highest toll, after April's STT hike. (44w, split-horizontal, para) | ✓ |
| 4 | **The toll is a ticket you can't skip.** · Market makers fill India's index-futures orders all day. Each $1 million round-trip costs them about $550. (47w, stack-top-left, para) | **The toll is a ticket you can't skip.** · Market makers fill India's index-futures orders all day. Each $1 million round-trip costs them about $550. (42w, magazine-columns, bullets) | ✓ |
| 5 | **Zerodha's Nithin Kamath calls the market dead.** · Zerodha's Nithin Kamath says India's equity futures market is essentially dead after the tax hike. (39w, quote-portrait, para) | **Zerodha's Nithin Kamath calls the market dead.** · Zerodha's Nithin Kamath says India's equity futures market is essentially dead after the tax hike. (35w, quote-portrait, para) | ✓ |
| 6 | **Twelve times China. Two hundred sixty-five times America.** · India's index-futures market pays 12 times China's toll and about 265 times America's: $46 and $2.08. (50w, magazine-columns, rows) | **Twelve times China. Two hundred sixty-five times America.** · India's index-futures market pays 12 times China's toll and about 265 times America's: $46 and $2.08. (38w, numeral-bleed, para) | ✓ |
| 7 | **Watch the firms that make markets.** · India's index-futures market lands the toll on the firms that supply its liquidity. (38w, cards-grid, bullets) | **Watch the firms that make markets.** · India's index-futures market lands the toll on the firms that supply its liquidity. (34w, cards-grid, para) | ✓ |

## evening-2026-12-17

| slide | shipped heading · dek | DeepSeek heading · dek | DeepSeek checks |
|---|---|---|---|
| 2 | **Once in force, EU cars and wine get much cheaper in India.** · Duties on EU cars, wine and machinery drop once both sides approve the deal. Indian buyers pay less only then. (63w, numeral-bleed, numbered) | **Once in force, EU cars and wine get much cheaper in India.** · Duties on EU cars, wine and machinery drop once both sides approve the deal. Indian buyers pay less only then. (41w, split-horizontal, rows) | ✓ |
| 3 | **Three deals, three dates: 12, 14 and 16 December.** · Indian exporters and buyers now wait for the paperwork. Each deal sits at a different stage. (57w, stack-bottom, bullets) | **Three deals, three dates: 12, 14 and 16 December.** · Indian exporters and buyers now wait for the paperwork. Each deal sits at a different stage. (34w, timeline-rail, rows) | ✓ |
| 4 | **Canada and India concluded talks on 12 Dec; signing is still ahead.** · Indian exporters get no new Canadian duty cuts until the deal is signed. (40w, split-vertical, para) | **Canada and India concluded talks on 12 Dec; signing is still ahead.** · Indian exporters get no new Canadian duty cuts until the deal is signed. (34w, stack-top-left, para) | ✓ |
| 5 | **US first stage: 17% tariff on eligible Indian goods; 1,850 exempt.** · Indian exporters of textiles, leather, toys and other labour-intensive goods are named as gainers. (53w, cards-grid, numbered) | **US first stage: 17% tariff on eligible Indian goods; 1,850 exempt.** · Indian exporters of textiles, leather, toys and other labour-intensive goods are named as gainers. (31w, annotated-object, rows) | ✓ |
| 6 | **EU access opens for Indian textiles, apparel, leather, marine and gems.** · Indian exporters in these sectors gain access once the EU deal takes effect. (40w, corner-stack, para) | **EU access opens for Indian textiles, apparel, leather, marine and gems.** · Indian exporters in these sectors gain access once the EU deal takes effect. (34w, cards-grid, bullets) | ✓ |
| 7 | **Until both sides approve, the EU list is only a plan.** · Indian buyers and exporters should watch the approval dates, not the signing headlines. (73w, split-horizontal, bullets) | **Until both sides approve, the EU list is only a plan.** · Indian buyers and exporters should watch the approval dates, not the signing headlines. (44w, full-bleed-caption, para) | ✓ |

Judge: the editor (taste, voice) — the engine numbers say only what is checkable. Cold-reader runs on Claude and is
left out to keep consumption off Claude/GPT (editor 2026-12-18).
