"""the gold loan story of midday-2026-12-26-v8, rehearsed for free before it was paid for: right words the checks refused (E-573)"""
import claims
import clear_copy
import creative_director
import editorial
import rehearse
import voice

SOURCE = ["The RBI has not committed to introducing any of these changes so far. Lenders have sought permission to extend gold loan tenures."]


def slide(line, **more):
    return {"block": "para", "heading": "Lenders ask the RBI for relief", "dek": "Nothing is decided.", "copy": [line], **more}


def test_saying_nothing_is_promised_is_no_promise():
    refused = lambda t: [x for x in claims.stronger(slide(t), SOURCE) if "promises more" in x]  # noqa: E731
    assert not refused("No change is promised yet.")
    assert not refused("The RBI has not guaranteed any relief.")
    assert refused("Extra time will always keep the jewellery safe.")
    assert refused("No change is promised, but the jewellery stays safe.")


def test_letters_inside_a_company_name_need_no_words():
    ask = lambda head: clear_copy.unexplained([{"type": "cover"}, slide("It gave no date.", heading=head)]).get(2, [])  # noqa: E731
    assert not any("IIFL" in x for x in ask("IIFL Finance stops all auctions of pledged gold"))
    assert any("IIFL" in x for x in ask("IIFL stops all auctions of pledged gold"))


def test_a_gold_loan_is_explained_by_its_pledged_jewellery():
    ask = lambda t: editorial.jargon_issues([(1, "RBI weighs relief"), (2, "Gold loan boom"), (2, t), (3, "Follow")])  # noqa: E731
    assert not ask("Lenders gave these loans against pledged jewellery.")
    assert not ask("Borrowers pledge jewellery to get the money.")
    assert ask("The business grew fast.")


def test_an_everyday_market_phrase_is_nobodys():
    page = {"p": voice.words("the sharp fall in gold prices is starting to test one lender for the first time in a decade of growth")}
    assert not voice.copied("A sharp fall in gold prices puts borrowers under pressure for the first time", page)
    assert voice.copied("Prices that started to test one lender in a decade of growth", page)


def test_a_fresh_rehearsal_keeps_that_the_group_is_named_elsewhere():
    assert "whoTold" in rehearse.SLIDE_KEYS


def test_a_step_a_regulator_or_a_lender_takes_is_an_event():
    told = creative_director.says_what_changed
    assert all(map(told, ("RBI *weighs* relief for gold loan lenders", "Gold loan lenders *ask* the RBI for relief",
                          "IIFL Finance *suspends* gold auctions", "RBI *considers* help for gold lenders")))
    assert not told("Manappuram Finance lends against a *moving* gold price")
    assert not told("Belrise Industries looks *beyond* car parts")


def test_words_of_a_lender_are_offered_in_the_lenders_sense():
    import json
    first = json.loads((rehearse.ROOT / "studio/glossary.json").read_text())["first_draft"]
    assert "pledged" in first["margin call"] and "not a bank" in first["NBFC"] and "losses first" in first["Tier I capital"]
    assert "profit" in first["margin"]


def test_a_promise_behind_a_no_is_still_a_promise():
    for t in ("Not only does the RBI guarantee relief for every lender.", "There is no doubt the RBI guarantees relief for lenders.",
              "Nothing can stop the guaranteed relief."):
        assert [x for x in claims.stronger(slide(t), SOURCE) if "promises more" in x], t


def test_a_line_that_only_sets_up_a_subject_tells_no_event():
    for t in ("What *weighs* on the Nifty", "Everyone *asks* about gold", "A look at what the RBI *allows*", "Nifty *never* stops"):
        assert not creative_director.says_what_changed(t), t
