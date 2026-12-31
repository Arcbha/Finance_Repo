"""lines written by hand from saved articles outside the 50 tuning posts: a true one and a damaged one of each. Frozen before the rules they test were written.
(kind, where, true, damaged). A line is (heading, dek) or (heading, dek, rows)."""
FRAUD, TAX, BAS = "trial:evening-2026-12-29-v4", "trial:midday-2026-12-30-v2", "trial:evening-2026-12-29-v2"
CASES = [
 # pending or approved
 ("deal", "merger-news-itc-infotech-acquires", ("ITC Infotech plans to merge with Happiest Minds", "The merger still needs shareholders, regulators and the company law tribunal to approve it."),
                                               ("ITC Infotech and Happiest Minds have merged", "The two companies now work as one.")),
 ("deal", "merger-news-itc-infotech-acquires", ("ITC Infotech has acquired 1.67 crore Happiest Minds shares", "The merger itself still needs approvals."),
                                               ("Regulators approved the Happiest Minds merger", "Shareholders of both companies cleared it too.")),
 ("deal", "hfcl-board-approves-demerger-epc", ("HFCL's board approved the demerger", "New shares would list on the exchanges, subject to approvals."),
                                              ("The exchanges approved HCSL's listing", "Its shares now trade on BSE and NSE.")),
 ("deal", "tips-films-jump-4-promoters", ("Tips Films seeks shareholders' approval to delist", "Promoters have proposed to buy the public shares at ₹400 each."),
                                         ("Shareholders approved the Tips Films delisting", "Promoters bought the public shares at ₹400 each.")),
 ("deal", "pm-lead-4", ("Tata Steel plans to buy 16.47% of APL Apollo", "Approvals from regulators and shareholders are still to come."),
                       ("Tata Steel has bought 16.47% of APL Apollo", "Regulators have approved the purchase.")),
 # reported or happened
 ("fraud", FRAUD, ("Banks reported frauds of ₹48,379 crore in FY26", "Some of these cases are years old."), ("Frauds of ₹48,379 crore happened in FY26", "Banks lost more than the year before.")),
 ("fraud", FRAUD, ("Reported fraud cases fell to 10,085 in FY26", "Banks had reported 23,707 a year earlier."), ("Only 10,085 bank frauds took place in FY26", "There were 23,707 the year before.")),
 ("fraud", FRAUD, ("Frauds that occurred in FY26 involved ₹8,562 crore", "The figure is for those reported by September 2026."), ("Frauds reported in FY26 involved ₹8,562 crore", "That is less than older frauds.")),
 # tax or what is taxed
 ("tax", TAX, ("Long-term gains tax brought in ₹1.81 trillion in FY26", "Collections were ₹1.76 trillion a year earlier."), ("Investors made ₹1.81 trillion of long-term gains in FY26", "Their gains were ₹1.76 trillion a year earlier.")),
 ("tax", TAX, ("Tax on short-term gains fell to ₹23,541 crore", "It had been ₹34,519 crore."), ("Short-term gains fell to ₹23,541 crore", "Investors had gained ₹34,519 crore the year before.")),
 ("tax", "menutmp-gst", ("GST collections reached ₹16.94 lakh crore in eight months", "That is 14.8% more than a year earlier."), ("Indians spent ₹16.94 lakh crore in eight months", "Their spending rose 14.8% from a year earlier.")),
 ("tax", "menutmp-gst", ("Net GST was ₹1,77,682 crore in November", "That is after refunds."), ("Sales of goods and services were ₹1,77,682 crore in November", "Shops sold more than a year earlier.")),
 # forecast or fact
 ("forecast", BAS, ("Basmati export revenue may rise 18% to 20% this fiscal", "The forecast rests on higher prices."), ("Basmati export revenue rose 18% to 20% this fiscal", "Higher prices did it.")),
 ("forecast", BAS, ("Basmati exporters' margins are projected at 8.5% to 8.75%", "They had been lower last fiscal."), ("Basmati exporters earn margins of 8.5% to 8.75%", "They were lower last fiscal.")),
 ("forecast", BAS, ("Basmati export sales were ₹50,138 crore last fiscal", "They were ₹50,312 crore in FY25."), ("Basmati export sales will be ₹50,138 crore", "They were ₹50,312 crore in FY25.")),
 ("forecast", "msedcl-ipo-mc", ("MSEDCL expects to save ₹66,000 crore on power", "The estimate covers the next five years."), ("MSEDCL saved ₹66,000 crore on power", "It bought cheaper power for five years.")),
 ("forecast", "postmarket-2026-12-16-lead5", ("BofA expects India's tariff rate to ease to 8-9% by early 2027", "It was 11.6% in September."), ("India's tariff rate has eased to 8-9%", "It was 11.6% in September.")),
 ("forecast", "india-bonds-ride-treasury-rally", ("Economists expect inflation of 6.30%", "It was 6.09% in October."), ("Inflation rose to 6.30%", "It was 6.09% in October.")),
 ("forecast", "menu-cand-batsmart-2026-12-21", ("Electric vehicles could be 30-35% of sales by FY31", "They were 15-20% in FY26."), ("Electric vehicles are 30-35% of sales", "They were 15-20% in FY26.")),
]
