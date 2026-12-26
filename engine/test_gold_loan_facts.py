"""The gold loan story, tried for free before its build (midday-2026-12-26-v8): right facts of the article that were held back or dropped"""
import fact_pack

RBI = ("# Gold prices slide, lenders feel the heat: Why RBI is weighing relief for gold loan NBFCs, borrowers\n2026-12-26T17:55:32+05:30\n\n"
       "The Reserve Bank of India (RBI) is exploring possible regulatory relief for gold loan companies.\n\n"
       "The RBI has not committed to introducing any of these changes so far. The discussions come as lenders face pressure.\n\n"
       "Jefferies estimates that gold loan growth could moderate to 25-30% following the price correction.\n\n"
       "This could reduce overall retail credit growth by 250-300 basis points or more.")


def told(text):
    row = fact_pack.plain_rows(fact_pack.check([{"id": "F01", "text": text, "sources": ["S01"]}], {"S01": RBI}, True, dates=True))[0]
    return row["status"], row["text"]


def test_what_has_not_happened_is_a_fact():
    assert told("The RBI has not committed to introducing any of these changes so far.")[0] == "OK"
    assert told("The RBI has not committed to introducing any changes.")[0] == "OK"
    for wrong in ("The RBI has committed to introducing these changes.", "The RBI has not rejected any of these changes so far.",
                  "Jefferies has not committed to introducing any changes.", "The RBI has not committed to lower capital rules."):
        assert told(wrong)[0] != "OK", wrong


def test_slower_is_no_company():
    assert told("Slower gold loan growth could reduce overall retail credit growth by 250-300 basis points or more.") == (
        "OK", "Slower gold loan growth could reduce overall retail credit growth by 2.5-3 percentage points or more.")
    assert told("Slower gold loan growth could reduce overall retail credit growth by 250-300 bps or more.")[0] == "OK"       # the article writes "basis points"
    assert told("Slower gold loan growth could reduce overall retail credit growth by 350 basis points.")[0] != "OK"


def test_both_ends_of_one_change_are_points():
    assert fact_pack.plain_points("a fall by 250 bps to 300 bps") == "a fall by 2.5 percentage points to 3 percentage points"
    assert fact_pack.plain_points("credit costs rise to 150 bps") == "credit costs rise to 1.5%"


def test_who_has_not_done_what_is_the_articles():
    """every word of the fact stands in the sentence, but someone else is denied, or something else"""
    import fact_pack as fp
    assert fp.stated("The RBI has not committed to introducing any changes.", RBI)
    said = "The RBI said lenders have not asked for relief."
    assert not fp.stated("The RBI has not asked lenders for relief.", said)
    assert not fp.stated("The RBI has not committed to the relief.", "The RBI has committed to the relief but has not published the rules.")
