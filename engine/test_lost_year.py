"""The two true lines still refused beside the 16 damaged and 12 valid ones (Codex, 1 January 2027): each gives a figure of one year and not the year. Refusing them is right, asking a model again is
not needed: the article ties the figure to one year, and code puts it in. Then paraphrases and stories none of the older sets had, wrong years included."""
import pytest
import story_line as L

TAX = "2026-12-30\n\nTax on short-term capital gains was ₹23,541 crore in FY26, down from ₹34,519 crore in FY25. Long-term gains tax rose to ₹1.81 trillion in FY26 from ₹1.76 trillion in FY25."
DEAL = "2026-12-03\n\nThe combined business is expected to generate ₹7,033 crore in FY26 revenue, with further regulatory and shareholder approvals still required."
CEMENT = "2026-12-20\n\nDeccan Cement sold 41.2 million tonnes in FY26, up from 36.9 million tonnes in FY25. Its revenue was ₹22,410 crore in FY26 against ₹20,875 crore in FY25. Its debt stood at ₹4,300 crore in FY26."
PORT = "2026-12-18\n\nKonkan Port earned ₹1,940 crore in FY25 and ₹1,610 crore in FY24. The port plans to spend ₹3,200 crore on a second terminal."


def spec(h, d, rows=None):
    return {"slides": [{"type": "cover", "title": "x"}, {"heading": h, "dek": d, **({"block": "rows", "rows": [dict(r) for r in rows]} if rows else {})}, {"type": "end", "line": "Follow"}]}


def faults(s, src):
    return [x for _, x in L.faults(s, [src])]


def mended(h, d, src, rows=None):
    s = spec(h, d, rows)
    L.mend(s, [src], None, lambda n: [x for m, x in L.faults(s, [src]) if m == n])
    return s["slides"][1], faults(s, src)


SET = [
 ("the older tax line", TAX, "Tax on short-term gains fell to ₹23,541 crore", "It had been ₹34,519 crore.", ("FY26", "FY25")),
 ("the older deal line", DEAL, "The combined business is expected to generate ₹7,033 crore", "Regulators and shareholders must still approve the deal.", ("FY26",)),
 ("other words", TAX, "The government took ₹23,541 crore from short-term gains", "That compares with ₹34,519 crore.", ("FY26", "FY25")),
 ("the year before, already said", TAX, "Short-term gains tax dropped to ₹23,541 crore", "It was ₹34,519 crore the year before.", ("FY26",)),
 ("another story", CEMENT, "Deccan Cement's revenue reached ₹22,410 crore", "Its debt stood at ₹4,300 crore.", ("FY26",)),
 ("another story, older year", PORT, "Konkan Port earned ₹1,940 crore", "It plans a second terminal.", ("FY25",)),
]


@pytest.mark.parametrize("what,src,h,d,want", SET, ids=[x[0] for x in SET])
def test_the_lost_year_is_put_in_by_code_and_the_line_then_passes(what, src, h, d, want):
    assert any("leaves that out" in x for x in faults(spec(h, d), src))
    s, left = mended(h, d, src)
    line = f"{s['heading']} {s['dek']}"
    assert not left and all(y in line for y in want) and line.count("FY") == len(want), line


WRONG = [("a wrong year", TAX, "Tax on short-term gains fell to ₹23,541 crore in FY25", "It had been more."), ("years changed over", TAX, "Tax on short-term gains was ₹34,519 crore in FY26", "It fell after that."),
         ("another story, wrong year", PORT, "Konkan Port earned ₹1,940 crore in FY24", "It plans a second terminal."), ("the lower year for the higher", CEMENT, "Deccan Cement's revenue was ₹20,875 crore in FY26", "It has debt too.")]


@pytest.mark.parametrize("what,src,h,d", WRONG, ids=[x[0] for x in WRONG])
def test_a_wrong_year_is_never_repaired_into_a_pass_silently(what, src, h, d):
    assert faults(spec(h, d), src)
    s, left = mended(h, d, src)
    assert left, s


RIGHT = [("both years", TAX, "Short-term gains tax fell to ₹23,541 crore in FY26", "It was ₹34,519 crore in FY25."), ("no year in the article", PORT, "Konkan Port plans to spend ₹3,200 crore", "The money is for a second terminal."),
         ("the year before", CEMENT, "Deccan Cement's revenue was ₹22,410 crore in FY26", "A year earlier it was ₹20,875 crore."), ("no figure", DEAL, "The deal still needs approvals", "Regulators and shareholders have to agree.")]


@pytest.mark.parametrize("what,src,h,d", RIGHT, ids=[x[0] for x in RIGHT])
def test_a_line_that_is_whole_is_left_alone(what, src, h, d):
    s, left = mended(h, d, src)
    assert not left and (s["heading"], s["dek"]) == (h, d)
