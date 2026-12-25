"""engine/claims.py: whose figure, what kind of price, what it works out to, what a deal still needs (Archit's brief of 25 December, E-291)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claims  # noqa: E402
import edition  # noqa: E402

MARGIN = "AE Group's estimated EBITDA margin is above 30%, compared with Belrise Industries' manufacturing margin of 13.5% in the second quarter."
CLOSE = "Belrise Industries shares closed at ₹279 on 21 December 2026, up 15.6%."
CHIP = "Shares of Micron fell 5% on 17 December."
PACK = [MARGIN, CLOSE, CHIP]
METAL = ["Acme Metal shares closed at ₹349.80 on the BSE on 18 December 2026.", "Tata Steel closed at ₹150 on 18 December."]
SPAIN = ("The indicative time period for completion of the acquisition is approximately six months, subject to regulatory and contractual approvals, "
         "including foreign investment authorisations from Spain's Ministry of Commerce and Ministry of Defence.")


def test_a_right_number_under_the_wrong_company():
    wrong = lambda t, fact=MARGIN, head="": claims.owner(t, [fact], PACK, head)  # noqa: E731
    assert wrong("Belrise Industries keeps a margin above 30%.") and wrong("AE Group's margin is 13.5%.")
    assert wrong("Micron jumped 15.6%.", CLOSE) and wrong("The stock jumped 15.6%.", CLOSE, "Micron posts a gain")
    assert not wrong("AE Group's margin is above 30%.") and not wrong("Its margin of 13.5% trails AE Group's.", head="Belrise Industries' margin")
    assert not wrong("AE Group est. EBITDA margin above 30%\nBelrise Industries margin 13.5%")
    assert not wrong("The stock jumped 15.6%.", CLOSE, "Belrise Industries posts its biggest gain")


def test_who_only_estimates_a_figure_does_not_own_it():
    fact = "JPMorgan estimates domestic gold prices could decline around 10% during the December quarter."
    assert not claims.owner("Manappuram Finance watches: gold could fall around 10%.", [fact], [fact, "JPMorgan cut Manappuram Finance to Neutral."])


def test_a_second_date_does_not_hide_a_price_of_the_day():
    two = ["Shares traded at ₹306.90 at 10:36 AM on 21 December, after closing at ₹311.40 on 18 December."]
    assert claims.not_close("The stock closed at ₹306.90 on 21 December.", two)
    assert claims.not_close("Shares ended at ₹306.90, below ₹311.40.", two)
    for fine in ("The stock closed at ₹311.40 on 18 December.", "It traded at ₹306.90 by 10:36 AM.", "At ₹306.90 it was below the previous close."):
        assert not claims.not_close(fine, two)
    assert not claims.not_close("The stock closed at ₹306.90.", ["It touched ₹306.90 in early trade and closed at ₹306.90."])


def test_a_distance_is_worked_out_from_its_two_prices():
    said = lambda t: [why for _, why, bad in claims.distance(t, METAL) if bad]  # noqa: E731
    assert not said("Acme Metal is around 35% below its ₹538 high.")
    assert "35% below" in said("Acme Metal is around 30% below its 52-week high of ₹538.")[0]
    assert said("Acme Metal is 35% above its ₹538 high.")
    assert not said("Zenith Foods is 30% below its ₹538 high.")               # no close of that company: nothing to judge it by


def deal():
    return [{"id": "F01", "status": "OK", "verified_in": ["S01"], "text": "Acme agreed to buy 100% of Iberia Parts for €90 million."},
            {"id": "F04", "status": "HOLD", "cited": ["S01"], "text": "Completion is expected in about six months, subject to regulatory approvals."}]


def test_a_deals_condition_is_kept_in_the_sources_words():
    rows = claims.keep_condition(deal(), {"S01": f"# Acme to buy Iberia Parts\n\nShares rose. {SPAIN} The company gave no other date."})
    assert rows[1]["status"] == "OK" and rows[1]["text"] == SPAIN and len(rows) == 2
    # nothing is invented: a source without a condition adds none, and another article's condition is not this deal's
    assert claims.keep_condition(deal(), {"S01": "# Acme to buy Iberia Parts\n\nShares rose 5%."}) == deal()
    assert claims.keep_condition(deal(), {"S01": "# Acme to buy Iberia Parts\n\nShares rose.", "S02": f"# Other deal\n\n{SPAIN}"}) == deal()
    # in a roundup the deal's own fact carries it, so no story is counted twice
    roundup = claims.keep_condition(deal()[:1], {"S01": f"# Acme to buy Iberia Parts\n\n{SPAIN}"}, deep=False)
    assert len(roundup) == 1 and roundup[0]["background"] == SPAIN and roundup[0]["text"] == deal()[0]["text"]


def test_a_slide_says_what_the_deal_still_needs():
    pack = {r["id"]: r for r in claims.keep_condition(deal(), {"S01": f"# Acme to buy Iberia Parts\n\n{SPAIN}"})}
    spec = {"slides": [{"title": "Acme agrees to buy a Spanish maker"}, {"cite": "F01", "heading": "Acme agrees to buy Iberia Parts", "block": "para", "copy": ["It pays cash."]}, {"heading": "Follow"}]}
    assert claims.condition(spec["slides"], pack)
    assert claims.add_condition(spec, pack, lambda n: True) == 2
    assert spec["slides"][1]["copy"][-1] == "The deal is still subject to regulatory and contractual approvals."
    assert not claims.condition(spec["slides"], pack) and claims.add_condition(spec, pack, lambda n: True) == 0
    assert claims.short_condition("It is subject to approval from the Competition Commission of India, it said.") == \
        "The deal is still subject to approval from the Competition Commission of India."
    assert claims.short_condition("The merger is pending shareholder approval.") == "The deal is still waiting for shareholder approval."


def test_the_sign_off_reads_the_same_checks(monkeypatch):
    monkeypatch.setattr(claims, "against", lambda slug, spec: ["slide 2: x"])
    assert "slide 2: x" in edition.problems("midday-2026-12-26", {"slides": [{"type": "end"}]}, "")


def test_the_plans_own_line_is_put_right_by_code():
    dek = "At Friday's close, buyers near the peak were around 30% below June's ₹538 high."
    s = {"heading": "Acme Metal falls below its June peak", "dek": dek, "lockedCopy": {"dek": dek}, "fact": "F03 | Acme Metal is below its high of ₹538 · values ₹538"}
    assert claims.set_right(s, {"F02": {"text": METAL[0]}})
    assert "around 35% below June's ₹538 high" in s["dek"] == s["lockedCopy"]["dek"] and s["fact"].endswith("₹538 35%")
    assert not claims.set_right(s, {"F02": {"text": METAL[0]}})


def test_a_saved_post_is_put_right_before_the_render():
    """midday-2026-12-19-v2 stood at its repair with "30%" in a locked line: the render would have stopped on it first"""
    spec = {"slides": [{"title": "x"}, {"cite": "F03", "heading": "Acme Metal falls", "dek": "It is 30% below its ₹538 high."}, {"heading": "Follow"}]}
    pack = {"F02": {"text": METAL[0]}, "F03": {"text": "Acme Metal is below its high of ₹538."}}
    assert claims.saved(spec, pack, lambda n: True) and "35% below" in spec["slides"][1]["dek"]
    assert not claims.saved(spec, pack, lambda n: True)


def test_a_forecast_is_never_told_as_a_fact():
    rows = [{"text": MARGIN}]
    say = lambda t, r=rows: claims.forecast({"heading": "AE Group's margin", "copy": [t]}, r)  # noqa: E731
    assert "estimated" in say("It stands above 30%.")[0]
    assert not say("It is estimated above 30%.") and not say("It could be above 30%.")
    assert not say("The US central bank wants 2%.", [{"text": "US inflation was 3.8%, well above the Fed's target of 2%."}])
    assert not say("The stock jumped 15.6%.", [{"text": CLOSE}])
    assert not say("Belrise Industries earned 13.5% in the second quarter.")            # a reported figure beside the estimate
    assert not say("The stock closed at ₹279.", [{"text": "The stock closed at ₹279 on 5 May 2026."}])


def test_a_figure_code_worked_out_passes_the_plan_check(tmp_path, monkeypatch):
    """midday-2026-12-19-v2's plan on 25 Dec's engine: code printed 35% for the plan's 30%, then the plan check refused 35% as a number the
    fact does not hold. Two Sol calls were paid and the plan still failed on code's own figure"""
    import editorial_coordinator as ec
    notes = f"| F02 | {METAL[0]} | shareholders | S01 | — | OK |\n| F03 | Acme Metal is around 30% below its high of ₹538. | shareholders | S01 | — | OK |\n"
    s = {"n": 2, "cite": "F03", "block": "para", "who": "shareholders", "heading": "Acme Metal falls below its June peak",
         "dek": "At Friday's close, shareholders near the peak were around 30% below June's ₹538 high."}
    plan = {"slides": [{"n": 1, "heading": "x"}, s, {"n": 3, "heading": "y"}]}
    said = lambda: [p for p in ec.validate(plan, 3, notes) if "numbers not in fact" in p]  # noqa: E731
    table = {k: {"text": claims.bare(v)} for k, v in ec.fact_index(notes).items()}
    assert claims.set_right(s, table) and "35%" in s["dek"] and not said()
    s["dek"] = s["dek"].replace("35%", "41%")                      # a figure nobody worked out is still refused
    assert said()


FED = "Traders see an 83% chance of a US rate rise at the Federal Reserve's January meeting."
SALES = "AE Group revenue increased to €31.27 million in 2025 from €25.74 million in 2024."


def test_a_kind_of_business_is_no_company():
    """the saved gold-loan plan stopped after two Sol calls: "Gold-loan" opened a sentence and was read as the company the 83% belonged to"""
    pack = [FED, "Gold-loan lenders saw loans grow 3%.", "State-run banks fell 2%.", "Rate-sensitive shares fell 1%."]
    for who in ("Gold-loan lenders", "State-run banks", "Rate-sensitive shares"):
        assert not claims.owner(f"{who} face an 83% chance of a rate rise there.", [FED], pack, f"{who} wait"), who
    ipo = ["INDO-MIM shares rose 12%.", "Hewlett-Packard shares rose 7%."]            # a company's hyphen has a capital after it
    assert claims.owner("Hewlett-Packard rose 12%.", [ipo[0]], ipo)


def test_a_business_the_line_leaves_unnamed_keeps_its_figure():
    pack = [SALES, "Belrise Industries reported revenue of €90.5 million in 2025.", "Belrise Industries agreed to acquire AE Group."]
    said = lambda t, head: claims.owner(t, [SALES], pack, head)  # noqa: E731
    line = "Belrise Industries is buying a business that sold €25.74 million a year."
    assert not said(line, "Belrise Industries gets AE Group")
    assert said(line, "Belrise Industries hits a record")                             # nobody on the slide says whose figure it is
    assert said("Belrise Industries sold €25.74 million a year.", "Belrise Industries gets AE Group")


def test_a_range_reads_the_same_in_the_plan_and_in_its_fact():
    import editorial_coordinator as ec
    notes = "| F02 | Gold-loan demand grew 15% to 20% in the September quarter. | borrowers | S01 | — | OK |\n"
    s = {"n": 2, "cite": "F02", "block": "para", "who": "borrowers", "heading": "Gold-loan demand grows", "dek": "Borrowers took 15-20% more in the September quarter."}
    said = lambda: [p for p in ec.validate({"slides": [{"n": 1, "heading": "x"}, s, {"n": 3, "heading": "y"}]}, 3, notes) if "numbers not in fact" in p]  # noqa: E731
    assert not said()
    s["dek"] = s["dek"].replace("15-20%", "15-25%")
    assert said()
