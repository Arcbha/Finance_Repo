"""E-263: what sent nearly every saved plan back to Sol for a second paid answer, settled before or without it."""
import editorial_coordinator as ec
import follow
import slide_build


NOTES = """# notes

- `F10` Spot gold rose 0.1% to $3,662.08 an ounce on 21 December 2026.
- `F11` Spot silver fell 2% to $41.10 an ounce on 21 December 2026.
"""


def test_a_price_move_takes_its_facts_level():
    key = lambda n: next(iter(k for k in ec.fact_index(NOTES) if k.endswith(n)))
    plan = {"slides": [{"n": 7, "cite": key("10"), "heading": "Gold rises as the dollar rally cools"},
                       {"n": 6, "cite": key("11"), "heading": "Silver rises as the dollar rally cools"},         # the fact says it fell
                       {"n": 5, "cite": key("10"), "heading": "Silver rises after the Fed meets"},               # the fact is about gold
                       {"n": 4, "cite": key("10"), "heading": "Gold rises 0.1% as the dollar rally cools"}]}     # has its figure
    assert ec.price_headlines(plan, NOTES) == [7]
    assert [s["heading"] for s in plan["slides"]] == ["Gold rises to $3,662.08 as the dollar rally cools", "Silver rises as the dollar rally cools",
                                                      "Silver rises after the Fed meets", "Gold rises 0.1% as the dollar rally cools"]


def test_naming_the_readers_again_is_no_echo():
    assert not follow.similar("Indian retail investors can see what moved shares.", "Indian retail investors can make sense of Nifty each morning.")
    assert follow.similar("Indian investors can keep track of tech and gold.", "Indian investors can keep track of export duties.")
    assert follow.similar("Follow The Rupee Magazine for the next market open", "Follow Rupee Mechanics for the next market story")


def test_a_dek_may_name_the_company_its_headline_names():
    echo = lambda heading, dek, who: [x for x in ec.validate({"slides": [
        {"n": 1}, {"n": 2, "heading": heading, "dek": dek, "who": who}, {"n": 3}, {"n": 4}]}, 4, "") if "dek repeats its headline" in x]
    assert not echo("Vedanta Aluminium buyback opens at ₹460", "Vedanta Aluminium shareholders can offer shares in the buyback.",
                    "Vedanta Aluminium shareholders")
    assert echo("Shipping disruptions push fuel costs higher", "Fuel costs rise with shipping disruptions, Indian drivers find.", "Indian drivers")


def test_a_figure_is_never_cut_out_of_the_middle_of_a_sentence():
    """slide 4 of test 43 printed "November inflation reached of prices measured a year earlier" """
    line = "November inflation reached 6.17% of prices measured a year earlier, above the RBI’s band for a second month."
    s = {"heading": "November inflation hits 6.17%", "dek": "", "block": "para", "copy": [line]}
    slide_build.heading_echo(s)
    assert s["copy"] == ["November inflation was above the RBI’s band for a second month."]          # still a whole sentence (E-254)
    s["copy"] = [line := "November inflation reached 6.17% of prices measured a year earlier, the RBI said."]
    slide_build.heading_echo(s)
    assert s["copy"] == [line]


def test_a_dek_sentence_past_its_words_is_settled_by_code():
    """test 45 (E-264): refused after two Sol calls with "a dek sentence of 19 words" open"""
    def again(p):
        return [f"slide {s['n']}: a dek sentence of {k} words (≤ 16)" for s in p["slides"] for k in
                [max(len(x.split()) for x in s["dek"].split(". "))] if k > 16]
    two = "Lenders earn less when gold falls and borrowers repay early, but the brokerage still expects steady demand for small loans."
    tail = "Gold-loan lenders may have to set aside more money for loans that go bad, as falling gold weakens the security."
    none = "Gold-loan lenders may have to set aside far more money every single quarter for loans that borrowers never pay back."
    plan = {"slides": [{"n": 4, "dek": two}, {"n": 5, "dek": tail}, {"n": 6, "dek": none}]}
    plan, left = ec.short_deks(plan, again(plan), again)
    assert [s["dek"] for s in plan["slides"]] == [
        "Lenders earn less when gold falls and borrowers repay early. The brokerage still expects steady demand for small loans.",
        "Gold-loan lenders may have to set aside more money for loans that go bad.", none]
    assert left == ["slide 6: a dek sentence of 20 words (≤ 16)"]


def test_the_two_long_deks_of_test_50_are_settled_by_code():
    def again(p):
        return [f"slide {s['n']}: a dek sentence of {k} words (≤ 16)" for s in p["slides"] for k in
                [max(len(x.split()) for x in s["dek"].split(". "))] if k > 16]
    plan = {"slides": [{"n": 5, "dek": "In the second half of FY27, gold-loan lenders could face higher costs than in the first half."},
                       {"n": 6, "dek": "Since the quarter began, investors in gold-loan stocks have lost ground while the Nifty gained about 16%."}]}
    plan, left = ec.short_deks(plan, again(plan), again)
    assert left == [] and [s["dek"] for s in plan["slides"]] == [
        "In the second half of FY27, gold-loan lenders could face higher costs than the first.",
        "Investors in gold-loan stocks have lost ground while the Nifty gained about 16%."]


def test_the_follow_slide_does_not_explain_what_the_post_was_about():
    """test 45: "gold-loan lenders" all through the post, and the follow slide's "gold loan" counted as its first use"""
    import editorial
    said = lambda *lines: editorial.jargon_issues([(i, x) for i, x in enumerate(lines, 1)])  # noqa: E731
    assert not said("Gold falls", "Gold-loan lenders lost 7%.", "Follow us as we unpack gold loan costs.")
    assert said("Gold falls", "Lenders lost 7%.", "Follow us as we unpack gold loan costs.")
    assert said("Gold falls", "Shares fell as gold loan demand slowed.", "Follow us.")


def test_declined_is_no_month():
    """test 45 (E-265): "declined 7%" lost its 7 as a date in December, and the post its main fact"""
    import fact_pack
    text = "JPMorgan noted that gold-loan lender shares had declined 7–17% quarter-to-date, underperforming the Nifty's 16% gain."
    assert fact_pack.check([{"text": "Gold-loan stocks fell 7% to 17% quarter-to-date.", "sources": ["S01"]}], {"S01": text}, True)[0]["status"] == "OK"
    assert not fact_pack.NOT_FIGURES.search("declined 7%") and not fact_pack.DATE.search("declined 7%")
    for day in ("7 December", "Dec 7", "9 Sept", "May 4", "4th June"):
        assert fact_pack.NOT_FIGURES.search(day) and fact_pack.DATE.search(day)


def test_a_dek_loses_its_opening_or_its_reason_when_too_long():
    """test 48 (E-267): three deks of 17 and 18 words in one plan"""
    def again(p):
        return [f"slide {s['n']}: a dek sentence of {k} words (≤ 16)" for s in p["slides"] for k in [len(s["dek"].split())] if k > 16]
    plan = {"slides": [
        {"n": 1, "dek": "Shareholders in the aluminium producer could get a new source of demand as funds track a revised index."},
        {"n": 3, "dek": "After the split, shareholders who bought at listing on 15 June 2026 were down 33% by Friday's close."},
        {"n": 6, "dek": "By Friday's close, shareholders who bought near the peak were down around 30% from June's ₹538 high."}]}
    plan, left = ec.short_deks(plan, again(plan), again)
    assert not left and [s["dek"] for s in plan["slides"]] == [
        "Shareholders in the aluminium producer could get a new source of demand.",
        "Shareholders who bought at listing on 15 June 2026 were down 33% by Friday's close.",
        "Shareholders who bought near the peak were down around 30% from June's ₹538 high."]


def test_a_parent_company_keeps_its_own_name():
    """test 48 (E-267): "carved out of Vedanta" became "carved out of Vedanta Aluminium", which is false"""
    import carousel
    line = "The stock was carved out of Vedanta, which split into four companies. Vedanta's demerger took a year. Vedanta fell 4%."
    spec = {"practical": {"companies": ["Vedanta Aluminium Metal"]}, "slides": [{}, {"copy": [line]}, {}]}
    slide_build.whole_names(spec)
    assert spec["slides"][1]["copy"] == [line.replace("Vedanta fell", "Vedanta Aluminium fell")]
    assert not carousel.short_names(["Vedanta Aluminium Metal"], [(2, line.replace(" Vedanta fell 4%.", ""))], "")


def test_no_table_without_figures():
    """test 48 (E-267): the fact's one figure stood in the heading, and the table said "large estimated" """
    pack = {"F05": {"text": "Funds could buy $320 million of shares, the second-largest inflow this month."},
            "F03": {"text": "Shares are 30% below their ₹538 high and touched ₹334.20 in October."}}
    one = {"cite": "F05", "block": "rows", "lockedCopy": {"heading": "Vedanta Aluminium could draw $320 million"}}
    two = {"cite": "F03", "block": "rows", "lockedCopy": {"heading": "Vedanta Aluminium falls below its peak"}}
    assert slide_build.rows_or_line(one, pack) and one["block"] == "para"
    assert not slide_build.rows_or_line(two, pack) and two["block"] == "rows"
    own = {**one, "block": "rows", "rows": [{"name": "Buyers", "value": "Funds copying FTSE indices"}, {"name": "Trigger", "value": "Shares added to index"}]}
    assert slide_build.rows_or_line(own, pack) and own["block"] == "para"        # printed, this table confused the reader of midday-2026-12-19-v2
    own = {**one, "block": "rows", "rows": [{"name": "Buyers", "value": "Funds copying FTSE indices"}, {"name": "June high", "value": "₹538"}]}
    assert not slide_build.rows_or_line(own, pack) and own["rows"]             # the plan's own table with a figure can still stand in


def test_a_price_target_never_reaches_the_plan():
    """test 49 (E-268): three facts were brokers' price targets, which the desk refuses (SEBI)"""
    import fact_pack
    text = "JPMorgan cut its price target on Manappuram Finance to ₹300 from ₹395. It retained Muthoot Finance, implying over 27% upside. Loan growth may slow to 3%."
    got = lambda t: fact_pack.check([{"text": t, "sources": ["S01"]}], {"S01": text}, True)[0]  # noqa: E731
    assert (got("JPMorgan cut its price target on Manappuram Finance to ₹300 from ₹395.")["reason"]) == "price_target"
    assert got("Muthoot Finance has over 27% upside.")["status"] != "OK"
    assert got("Loan growth may slow to 3%.")["status"] == "OK"
    assert not fact_pack.TARGET.search("The RBI's inflation target of 4%") and not fact_pack.TARGET.search("The company set a sales target of 5 lakh units")


def test_a_last_plan_with_only_soft_findings_goes_on():
    """test 49 (E-268): 41 words of 38 on a slide whose body the words call writes anew, beside two taste lines, stopped the post"""
    import edition_plan
    plan = {"deep": {}, "slides": [{"n": 7, "heading": "Gold could fall around 10% this quarter",
                                    "dek": "Gold-loan investors can watch December lending terms as prices are forecast to fall from last quarter."}]}
    left = ["slide 7: 41 words on the slide (≤ 38) — shorten the dek or the items", "slide 7: the dek repeats its headline (fall, quarter) — say",
            "house style: deep: a sector or macro post names 2-4 listed companies it hits"]
    assert all(ec.SOFT.search(x) or edition_plan.left_to_words(plan, x) for x in left)


def test_a_refused_plan_that_passes_todays_checks_is_not_bought_again(tmp_path, monkeypatch):
    """evening-2026-12-21-v5 paid 20,485 tokens for a plan the next engine fix accepts; the next attempt would have paid again (E-396)"""
    import json
    import paid_calls
    monkeypatch.delenv("RM_PAID_FRESH", raising=False)
    first, second = {"slides": [{"n": 1}, {"n": 2, "heading": "bad"}]}, {"slides": [{"n": 2, "heading": "good"}]}
    row = lambda at, reply: {"step": "plan", "provider": "sol", "status": "rejected", "at": at, "req": "b1", "attempt": "1", "refused_reply": json.dumps(reply)}  # noqa: E731
    book = {"plan-a": row("2026-12-25T18:45:25+00:00", first), "plan-b": row("2026-12-25T18:46:18+00:00", second)}
    (tmp_path / ".paid-calls.json").write_text(json.dumps(book))
    facts = lambda at: (tmp_path / "facts.json").write_text(json.dumps({"at": at}))  # noqa: E731
    monkeypatch.setattr(ec, "validate", lambda plan, *a, **k: [] if plan["slides"][1]["heading"] == "good" else ["slide 2: cite 'x' is not a verified fact"])
    keys = lambda: [k for k, _ in ec.refused_yet_fine("x", tmp_path, 2, "", None)]  # noqa: E731
    facts("2026-12-26T00:15:23")                                            # India's time, two seconds before the first call
    assert keys() == ["plan-a", "plan-b"]
    monkeypatch.setenv("RM_PAID_FRESH", "1")
    assert keys() == []                                                     # the request asks for a new plan
    monkeypatch.delenv("RM_PAID_FRESH")
    facts("2026-12-26T00:40:00")                                            # new facts since
    assert keys() == []
    facts("2026-12-26T00:15:23")
    monkeypatch.setattr(ec, "validate", lambda *a, **k: ["slide 2: cite 'x' is not a verified fact"])
    assert keys() == []                                                     # still refused: a new call is due
    assert paid_calls.restore(tmp_path, "plan-b") == "plan-b"
    assert paid_calls.load(tmp_path)["plan-b"]["status"] == "answered" and "reply" in paid_calls.load(tmp_path)["plan-b"]


def test_one_sum_in_rupees_two_ways_of_writing_it():
    """"₹6.7 trillion" was refused beside "6.7 trillion rupees" on three slides (evening-2026-12-21-v5, E-395)"""
    notes = "# notes\n\n- `F10` Certificates of deposit worth 6.7 trillion rupees are due by March 31.\n"
    said = lambda h: [x for x in ec.validate({"slides": [{"n": 1}, {"n": 2, "cite": "F10", "heading": h, "dek": "Banks must repay."}, {"n": 3}, {"n": 4}]}, 4, notes)  # noqa: E731
                      if "numbers not in fact" in x]
    assert not said("₹6.7 trillion in deposits comes due") and not said("Deposits of Rs 6.7 trillion come due")
    assert said("₹6.9 trillion in deposits comes due") and said("$6.7 trillion in deposits comes due")
