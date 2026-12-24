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
