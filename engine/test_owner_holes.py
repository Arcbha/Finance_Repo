"""A figure must not pass under another name because both sentences name the same half-year, or the fact opens with "S&P" """
import fact_pack
import fig_meaning

PROFIT = "The company earned ₹201 crore net profit in H1FY27 against a loss of ₹1,684 crore. PhonePe reported ₹201 crore net profit in H1FY27."
SENSEX = "The BSE's Sensex closed at 83,537.32, down 922.59 points."


def backs(fact, source):
    return fig_meaning.backs(fact, source, fact_pack.NOT_FIGURES)


def test_a_half_year_is_no_owner():
    assert backs("PhonePe reported ₹201 crore net profit in H1FY27.", PROFIT)
    assert not backs("Shivalik Bimetal Controls reported ₹201 crore net profit in H1FY27.", PROFIT)


def test_a_fact_that_opens_with_s_and_p_keeps_its_name():
    assert backs("Sensex closed at 83,537.32, down 922.59 points.", SENSEX)
    assert not backs("S&P closed at 83,537.32, down 922.59 points.", "It was India's worst day. The US s and p. " + SENSEX)


def test_one_rupee_is_no_owner():
    assert not backs("Gold is an offer of 50,660,446 shares of Re 1 each.", "PhonePe will sell 50,660,446 shares of Re 1 each.")


def test_a_name_shared_further_along_does_not_carry_the_figure():
    src = "# Honasa stake sale\n\nPeak XV Partners and Sequoia Capital are likely to sell a 9.9% stake in Honasa Consumer."
    assert backs("Peak XV Partners and Sequoia Capital are likely to sell a 9.9% stake in Honasa Consumer.", src)
    assert not backs("Nasdaq and Sequoia Capital are likely to sell a 9.9% stake in Honasa Consumer.", src)


SEBI = ("# SEBI resets SME IPO rules\n\nSEBI has approved a proposal to tighten norms on issue proceeds. It has mandated appointment of a monitoring agency (MA) "
        "for all issuances. Currently, MAs are only appointed when a fund raise via an initial public offering (IPO), qualified institutional placement (QIP) "
        "or a preferential issue is over ₹100 crore. "
        "As per the ANI report, the minimum number of allottees in an SME IPO is increased from 200 to 500.")
OTHER = "Shares of small and medium enterprise (SME) firms rose."                        # another article of the post spells it out


def test_letters_for_common_words_do_not_take_a_rule_from_the_regulator():
    """premarket-2026-12-22 and premarket-2026-12-23-v9: "IPO", "SME" and the agency that passed it on stood as the owners of SEBI's own limits"""
    told = lambda fact: fig_meaning.backs(fact, SEBI, fact_pack.NOT_FIGURES, (SEBI, OTHER))  # noqa: E731
    assert told("SEBI mandated a monitoring agency for all issuances; previously, they were required only for IPOs, QIPs or preferential issues over ₹100 crore.")
    assert told("SEBI raised the minimum number of allottees in an SME IPO from 200 to 500.")
    assert not told("SEBI raised the minimum number of allottees in an SME IPO from 200 to 600.")
    assert not told("Honasa raised the minimum number of allottees in an SME IPO from 200 to 500.")
