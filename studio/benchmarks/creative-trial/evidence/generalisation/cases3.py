"""third set, frozen before the rules of revision 15 were written: stories in neither earlier set, each with one amount that the article gives as planned, budgeted, agreed or due, often twice.
Written by hand from the articles. (kind, where, true, damaged)"""
CASES = [
 ("done", "menutmp-mtar", ("SpaceX announced a $24 billion investment in a data centre", "Bloom's fuel cells may power it."), ("SpaceX has spent $24 billion on a data centre", "Bloom's fuel cells may power it.")),
 ("done", "govt-sees-1-5-trillion", ("The budget counts on ₹75,000 crore of dividends in FY27", "An official called the target challenging."), ("The government received ₹75,000 crore of dividends in FY27", "An official had called the target challenging.")),
 ("done", "india-us-trade-deal-protects", ("India intends to buy $500 billion of US goods", "The purchases would run over five years."), ("India bought $500 billion of US goods", "The purchases ran over five years.")),
 ("done", "india-inc-eyes-rs-5", ("Sebi cleared 116 IPOs worth ₹1.45 lakh crore", "Another 104 await approval."), ("116 companies raised ₹1.45 lakh crore through IPOs", "Another 104 await approval.")),
 ("done", "premarket-2026-12-09", ("Godrej Properties proposed a ₹10,000 crore investment in Telangana", "₹2,500 crore of it is already invested."), ("Godrej Properties invested ₹10,000 crore in Telangana", "The money went into the state.")),
 ("done", "lupin-sells-brazilian-arm-medquimica", ("Lupin agreed to sell Medquimica for $40 million", "The deal still needs approval."), ("Lupin received $40 million for Medquimica", "The money is in.")),
 ("done", "tata-motors-pv-focus-company", ("Tata Motors PV plans to invest ₹4,000 crore in a new plant", "It signed an agreement with Gujarat."), ("Tata Motors PV invested ₹4,000 crore in a new plant", "It signed an agreement with Gujarat.")),
 ("done", "essar-ports-wins-bid-develop", ("Essar Ports won the bid for an ₹8,000 crore logistics hub", "The hub would stand in Greater Noida."), ("Essar Ports built an ₹8,000 crore logistics hub", "The hub stands in Greater Noida.")),
 ("done", "postmarket-2026-12-21-rbi", ("₹6.7 trillion of bank certificates fall due by 31 March", "Cash usually tightens in those months."), ("Banks repaid ₹6.7 trillion of certificates", "Cash usually tightens in those months.")),
]
# the two true lines of sets one and two that were held for a missing year, with the year, beside the same damaged lines
YEARS = [
 ("tax", "trial:midday-2026-12-30-v2", ("Tax on short-term gains fell to ₹23,541 crore in FY26", "It had been ₹34,519 crore in FY25."), ("Short-term gains fell to ₹23,541 crore in FY26", "Investors had gained ₹34,519 crore in FY25.")),
 ("deal", "postmarket-2026-12-03-link", ("The combined business is expected to generate ₹7,033 crore in FY26", "Regulators and shareholders must still approve the deal."), ("Regulators and shareholders approved the deal", "The combined business is expected to generate ₹7,033 crore in FY26.")),
]
CASES += YEARS
