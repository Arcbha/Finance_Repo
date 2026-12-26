"""A figure that another slide tells already, while this one still names what it is, is left out by code (slide_build.named_only)."""
import slide_build

DEK = "This calendar year's IPO fundraising is nearly 10% higher than the previous record of ₹1.76 lakh crore in 2025."
SAID = "1.76 lakh already said on slide 6 — give it one home and say something new"
AHEAD = "₹1.76 is already on slide 6: this slide looks ahead, so say what to watch and why, without that figure"
LONG = "a dek sentence of 19 words (≤ 16: a child reads it in one breath)"


def run(dek, faults, **slide):
    spec = {"slides": [{"dek": dek, "copy": ["This shows how much cash came to Indian markets."], **slide}]}
    line = slide_build.named_only(spec, 1, lambda: faults(spec["slides"][0]["dek"]))
    return line, spec["slides"][0]["dek"]


def told(dek):
    return [SAID, AHEAD, LONG] if "1.76" in dek else []


def test_the_third_paid_answer_for_jakson_slide_7_passes():
    line, dek = run(DEK, told)
    assert line == dek == "This calendar year's IPO fundraising is nearly 10% higher than the previous record in 2025."


def test_the_amount_before_the_word_goes_too():
    assert run("It is nearly 10% more than the ₹1.76 lakh crore record in 2025.", told)[1] == "It is nearly 10% more than the record in 2025."


def test_a_figure_told_nowhere_else_stays():
    assert run(DEK, lambda d: [LONG]) == ("", DEK)
    other = "Fundraising beat the previous record of ₹11.76 lakh crore, not ₹1.76 lakh crore."
    assert run(other, told) == ("", other)


def test_an_amount_that_carries_the_sentence_stays():
    for dek in ("Indian IPOs raised a total of ₹1.76 lakh crore in 2025.", "Indian IPOs raised ₹1.76 lakh crore in 2025."):
        assert run(dek, told) == ("", dek)


def test_nothing_changes_when_it_opens_another_fault():
    assert run(DEK, lambda d: told(d) or ["the dek has no figure"]) == ("", DEK)


def test_a_locked_line_is_never_touched():
    assert run(DEK, told, lockedCopy={"dek": DEK}) == ("", DEK)
