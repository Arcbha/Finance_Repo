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
