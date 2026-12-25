"""fig_meaning: rounding, aliases and sentence-level owners (2026-12-18 discovery bench: 0 of 9 facts verified)."""
import unittest
import fig_meaning as fm


class Backs(unittest.TestCase):
    def test_rounded_figure_is_the_same_figure(self):
        self.assertTrue(fm.backs("Nasdaq jumped 4.1%", "The Nasdaq Composite rose 4.14% to 24,420.18."))
        self.assertFalse(fm.backs("Nasdaq jumped 4.2%", "The Nasdaq Composite rose 4.14% to 24,420.18."))
        self.assertFalse(fm.backs("Nasdaq jumped 4.14%", "The Nasdaq Composite rose 4.1% to 24,420."))   # never invents digits

    def test_alias_names(self):
        self.assertTrue(fm.backs("FIIs sold ₹3,000 crore", "Foreign portfolio investors sold shares worth ₹3,000 crore."))
        self.assertTrue(fm.backs("Nifty fell 0.4%", "The Nifty50 fell 0.4% to end at 25,800."))

    def test_owner_named_a_clause_away(self):
        self.assertTrue(fm.backs("FIIs sold ₹3,000 crore", "Foreign investors were net sellers, offloading ₹3,000 crore on Tuesday."))

    def test_meaning_still_guarded(self):
        self.assertFalse(fm.backs("Micron rose 5%", "Micron fell 5% after results."))
        self.assertFalse(fm.backs("Micron fell 5%", "Micron fell 3% while Nvidia fell 5%."))
        self.assertTrue(fm.backs("Nifty fell 5%", "Nifty fell 5.4%"))     # 5.4 rounds to 5
        self.assertFalse(fm.backs("Nifty fell 5%", "Nifty fell 5.6%"))


if __name__ == "__main__":
    unittest.main()


GOLD = """# Gold rates fluctuations impact: lenders' shares - JPMorgan warns of worst quarter in 20 yrs
2026-12-17

Global investment firm JPMorgan has warned that the correction could weigh on loan growth. The US Federal Reserve may act in January.
The brokerage estimates that domestic gold prices could decline around 10% quarter-on-quarter during the December quarter.

JPMorgan noted that gold-loan lender shares had declined 7–17% quarter-to-date. Infosys expects revenue to grow 4%."""


def test_a_broker_only_reports_the_figure():
    """rehearsal of the gold-loan story, 2026-12-24 (E-220)"""
    import fact_pack
    ok = lambda t: fm.backs(t, GOLD, fact_pack.NOT_FIGURES)  # noqa: E731
    assert ok("JPMorgan estimates domestic gold prices could decline around 10% quarter-on-quarter")
    assert not ok("JPMorgan estimates domestic gold prices could rise around 10% quarter-on-quarter")
    assert not ok("TCS expects revenue to grow 4%")


def test_both_ends_of_a_range_are_figures():
    import fact_pack
    assert fm.ranges("shares fell 7–17% and paid ₹7-8 crore in 2025-26") == "shares fell 7% to 17% and paid ₹7 crore to ₹8 crore in 2025-26"
    assert fact_pack.norm_figs("up 5-7%") == {("5", "%"), ("7", "%")}
    assert [f["dir"] for f in fm.read("The stock rose 5-7%")] == ["+", "+"]
    assert fact_pack.plain_rows([{"text": "Lender shares fell 7-17%"}])[0]["text"] == "Lender shares fell 7% to 17%"


def test_a_sentence_about_the_articles_company_need_not_name_it():
    import fact_pack
    src = "# Rico Auto Industries stock in fast lane\n2026-12-16\n\nShipments are likely to return to normal sea-freight mode from the middle of Q3."
    assert fact_pack.stated("Rico Auto Industries shipments are likely to return to normal sea-freight mode from the middle of Q3", src)
    assert not fact_pack.stated("Rico Auto Industries shipments are likely to stay on air freight until the middle of next year", src)


def test_a_measure_is_no_company_and_never_another_measure():
    """a correct fact lost its company to one called EBITDA (E-236)"""
    src = ("# Belrise buys AE Group\n\nAE Group delivered a revenue of €31.27 million in 2025.\n\nFor the financial year 2027, it estimates "
           "revenue of €43 million, EBITDA of €14 million and margin of 32.6%.")
    assert fm.backs("For financial year 2027, AE Group estimates revenue of €43 million, EBITDA of €14 million and a margin of 32.6%.", src)
    assert not fm.backs("AE Group estimates revenue of €14 million.", src)
    assert not fm.backs("AE Group estimates EBITDA of €43 million.", src)


def backed(fact, src):
    import fact_pack
    return fm.backs(fact, src, fact_pack.NOT_FIGURES)


def test_a_financial_year_is_neither_a_figure_nor_an_owner():
    """two correct TCS facts of premarket-2026-12-24 were dropped over the "27" of FY2026-27 (E-237)"""
    import fact_pack
    assert fact_pack.norm_figs("a third interim dividend for FY2026-27") == set() == fact_pack.norm_figs("the financial year 2026-27")
    assert fact_pack.norm_figs("inflation advanced 3.8% in the 12 months through November") == {("3.8", "%")}
    src = "# IT firms report\n\nInfosys reported a profit of ₹731 crore in FY27."
    assert backed("Infosys reported a profit of ₹731 crore in FY27", src)
    assert not backed("Wipro reported a profit of ₹731 crore in FY27", src)          # FY27 backed any company before


def test_respectively_gives_each_its_own_figure():
    src = "# Wall Street gains\n\nThe Dow climbed 200 points, while the S&P 500 and Nasdaq Composite advanced 1.2% and 1.5%, respectively."
    assert backed("The S&P 500 advanced 1.2%", src) and backed("The Nasdaq Composite advanced 1.5%", src)
    assert not backed("The Nasdaq Composite advanced 1.2%", src)                    # the old reading


def test_a_country_and_a_joined_name_are_the_same_owner():
    assert backed("Swiss gold exports rose 16% in November", "# Gold\n\nMeanwhile, gold exports from Switzerland rose 16% in November.")
    src = ("# Honasa order\n\nHonasaConsumer's September quarter performanceThe company, which owns The Derma Co., reported a consolidated "
           "profit of ₹73.24 crore for the September quarter of FY27.")
    assert backed("Honasa Consumer reported a consolidated profit of ₹73.24 crore for the September quarter of FY27", src)
    assert backed("Battery Smart's revenue increased by 33%", "# Battery Smart raises funds\n\nFinancially, the company's revenue increased by 33%.")


def test_a_clause_without_a_name_is_about_the_headlines_subject():
    """postmarket-2026-12-21-v2, 2026-12-24 (E-262): India's inflation was dropped because its sentence says only "retail inflation" """
    art = "# India bonds tread water as traders weigh inflation\n2026-12-21\n\nRetail inflation accelerated to 6.17% in November."
    assert fm.backs("India's retail inflation accelerated to 6.17%", art)
    assert not fm.backs("Japan's retail inflation accelerated to 6.17%", art)


def test_the_seller_does_not_take_the_price_over():
    art = ("# Belrise jumps on Spanish deal\n2026-12-21\n\nBelrise Industries said it had agreed to acquire AE Group, a Spanish maker "
           "of parts, from private equity firm CAPZA for approximately ₹900 crore.")
    assert fm.backs("Belrise Industries agreed to buy AE Group for ₹900 crore", art)
    assert not fm.backs("Infosys agreed to buy a rival for ₹900 crore", art)


def test_a_fall_since_listing_is_no_fall_of_the_listing_day():
    """midday-2026-12-19-v2, test 52 (E-304): the repair's own line"""
    fact = ["Vedanta Aluminium Metal shares are down 33% year-to-date in 2026, after listing on 15 June 2026 following the demerger."]
    assert fm.compare("On 15 June 2026, Vedanta Aluminium Metal shareholders were down 33%.", fact)
    assert not fm.compare("Shareholders who bought at listing on 15 June 2026 are down 33%.", fact)
    assert not fm.compare("The shares are down 33% since listing on 15 June 2026.", fact)
    assert not fm.compare("The shares fell 4.19% on 18 December.", ["The shares closed at ₹349.80 on 18 December 2026, down 4.19%."])


def test_per_cent_in_words_is_a_percentage():
    """the free fact check of the Lupin story, 2026-12-25 (E-307)"""
    art = "# Lupin launches an inhaler\n\nThe inhaler is estimated to reduce emissions by over 90 per cent. Lupin's margin rose 12 percentage points."
    assert fm.backs("Lupin's inhaler is estimated to reduce emissions by over 90%", art)
    assert not fm.backs("Lupin's margin rose 12%", art)


def test_it_is_the_company_before_it():
    """Pernod Ricard India's IPO (E-307): the French parent in the same clause took the amount over"""
    art = ("# Pernod Ricard India files IPO papers\n\nThe Pernod subsidiary was preparing to file documents for an IPO and that it might raise "
           "as much as $1 billion entirely through an offer for sale by the French parent.")
    assert fm.backs("Pernod Ricard India might raise as much as $1 billion", art)
    assert not fm.backs("Carlsberg might raise as much as $1 billion", art)


def test_an_abbreviation_of_common_words_owns_no_figure():
    """"variable-rate repo (VRR) operations": the RBI's 28-day operations became VRR's, and the main fact of evening-2026-12-21-v5 was
    dropped as printed nowhere (E-370)"""
    import fact_pack
    import fig_meaning as fm
    said = "The RBI has injected nearly 5 trillion rupees through 14-day and 28-day variable-rate repo (VRR) operations over the past two weeks."
    backs = lambda x: fm.backs(x, said, fact_pack.NOT_FIGURES)  # noqa: E731
    assert backs("The RBI has injected nearly 5 trillion rupees through 14-day and 28-day variable-rate repo operations.")
    assert not backs("The SBI has injected nearly 5 trillion rupees through 14-day and 28-day variable-rate repo operations.")
    assert not backs("The RBI has injected nearly 5 trillion rupees through 14-day and 91-day variable-rate repo operations.")
    assert "RBI" in fm.names("the Reserve Bank of India (RBI) sold bonds") and "GTRI" in fm.names("Global Trade Research Initiative (GTRI) said")
    assert "OFS" not in fm.names("an offer for sale (OFS) by Acme")


def test_a_whole_number_of_trillions_is_a_figure_to_check():
    import fact_pack
    assert ("5", "trillion") in fact_pack.norm_figs("The RBI injected nearly 5 trillion rupees.")


def test_letters_the_article_gives_to_common_words_own_no_figure_in_the_fact_either():
    """midday-2026-12-17-v2: since E-370 the article's own "(NBFCs)" was nobody's name, but the fact's bare "NBFCs" still was, and a fact
    that repeats the article was dropped"""
    source = ("Global investment firm JPMorgan has warned on gold loans. JPMorgan expects gold AUM growth across the non-banking financial "
              "companies (NBFCs) under its coverage to moderate to 3% quarter-on-quarter in Q3 FY27, compared with 10% in the first half.")
    assert fm.backs("JPMorgan expects gold AUM growth across the NBFCs under its coverage to moderate to 3% quarter-on-quarter in Q3 FY27, "
                    "compared with 10% in the first half.", source)
    assert not fm.backs("JPMorgan expects gold AUM growth across the NBFCs under its coverage to moderate to 4% quarter-on-quarter.", source)
    assert not fm.backs("Muthoot expects NBFCs to raise ₹275 crore.", "AGI Infra raised ₹275 crore. Non-banking financial companies (NBFCs) lend.")
    assert fm.plain_short_forms("the Reserve Bank of India (RBI) and foreign portfolio investors (FPIs)") == set()
