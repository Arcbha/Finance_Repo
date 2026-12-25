"""Two points of the first paid review of evening-2026-12-21-v5 (saved lines): a table whose only amount code took out, and one length of
time told on two slides."""
import clear_copy
import slide_build

HEAD = {"heading": "Bank deposits worth 6.7 trillion rupees come due", "dek": "That’s money bank treasury teams must repay."}


def table(*rows, **top):
    return {**(top or HEAD), "block": "rows", "rows": [dict(zip(("name", "value", "change"), r)) for r in rows]}


def values(s):
    slide_build.heading_echo(s)
    return [r["value"] for r in s["rows"]]


def test_the_other_figure_of_a_row_stays():
    s = table(("Certificates", "maturing", "Dec 21–Mar 31"), ("Total", "6.7 trillion rupees ($72.6 billion)"), ("Paying", "bank treasuries"))
    assert values(s) == ["maturing", "$72.6 billion", "bank treasuries"]


def test_the_last_amount_of_a_table_never_goes():
    s = table(("Certificates", "maturing"), ("Total amount due", "6.7 trillion rupees"), ("Paying", "bank treasuries"))
    assert "6.7 trillion rupees" in values(s)


def test_a_step_of_a_scale_never_goes():
    s = table(("Up to ₹2.5 lakh", "85%"), ("₹2.5–5 lakh", "80%"), ("Above ₹5 lakh", "75%"), heading="RBI caps gold loans at 85%, 80% or 75% of gold's value.")
    assert values(s) == ["85%", "80%", "75%"]


def test_a_repeated_row_beside_another_amount_still_goes():
    s = table(("Nasdaq close", "24,667.68", "down 1.40%"), ("Drop in points", "349.60"), ("Session date", "22 Dec 2026"), heading="Nasdaq Composite falls 349.60 points")
    assert values(s) == ["24,667.68", "22 Dec 2026"]


def test_a_plan_table_of_words_and_dates_becomes_a_sentence():
    pack = {"F01": {"text": "Certificates of deposit (CDs) worth 6.7 trillion rupees ($72.6 billion) are due to mature between December 21 and March 31."}}
    s = {**table(("Repayment window", "December 21 to March 31"), ("Deposits due", "Certificates of deposit")), "cite": "F01", "lockedCopy": HEAD}
    assert slide_build.rows_or_line(s, pack) and s["block"] == "para" and "rows" not in s


def test_a_length_of_time_has_one_home():
    pack = {"F03": {"text": "The RBI injected cash through 14-day and 28-day operations over the past two weeks."},
            "F05": {"text": "Some banks expect two- to three-month cash.", "compare": "the 14-day and 28-day operations already used"}}
    slides = [{"type": "cover"}, {"cite": "F03", "block": "bullets", "heading": "RBI lends", "bullets": ["Repo loans ran 14 and 28 days.", "Banks want two- or three-month cash."]},
              {"cite": "F05", "heading": "Some banks expect two- to three-month loans", "block": "para", "copy": ["Past operations ran 14 and 28 days."]}, {"type": "end"}]
    found = clear_copy.spans_twice(slides[:-1], pack)
    assert "two- or three-month" in str(found[2]) and "14 and 28 days" in str(found[3]) and len(found[2]) == len(found[3]) == 1
    assert "compare" not in clear_copy.told_once(slides, pack)["F05"]
    assert not clear_copy.spans("The 10-year yield rose, and shares hit a 52-week high.")
