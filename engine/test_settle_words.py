"""findings that name their own remedy cost no DeepSeek request (E-231); every line is from a real answer"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clear_copy  # noqa: E402
import settle_words as sw  # noqa: E402


def run(s, checks):
    """settle slide 2; checks(s) → its findings"""
    spec = {"slides": [{}, s, {}]}
    return sw.settle(spec, [2], lambda n: checks(spec["slides"][n - 1]))


def test_a_known_term_gets_its_bracket_once():
    say = "“Brent” is never explained: add “the world oil price” in the sentence that uses it"
    s = {"block": "bullets", "bullets": ["Oil makers gain.", "Brent crude holds above $91"], "dek": "A line."}
    assert run(s, lambda s: [] if "(the world" in str(s) else [say])
    assert s["bullets"] == ["Oil makers gain.", "Brent crude (the world oil price) holds above $91"]
    s = {"block": "para", "copy": ["Brent rose."], "dek": "A line."}               # no room: taken back, the writer is asked
    assert not run(s, lambda s: ["42 words on the slide (≤ 38)"] if "(" in str(s) else [say]) and s["copy"] == ["Brent rose."]


def test_a_source_nobody_knows_leaves_the_sentence():
    say = "“CME” is an abbreviation nobody explains: say what it is in a few words, or leave it out"
    s = {"block": "para", "copy": ["Odds of a January hike stand at 85%, according to CME FedWatch."]}
    assert run(s, lambda s: [say] if "CME" in str(s) else []) and s["copy"] == ["Odds of a January hike stand at 85%."]
    s = {"block": "para", "copy": ["CAPZA sold the company."]}                     # it is the news, not the source
    assert not run(s, lambda s: [say.replace("CME", "CAPZA")]) and s["copy"] == ["CAPZA sold the company."]


def test_a_kicker_of_another_story_takes_the_headlines_name():
    say = "kicker “Acko IPO” belongs to another story: name this slide's own"
    s = {"kicker": "Acko IPO", "heading": "US Trade Representative proposes a higher duty"}
    assert run(s, lambda s: [say] if "Acko" in s["kicker"] else []) and s["kicker"] == "US Trade Representative"


def test_a_figure_in_two_fixed_lines_leaves_the_second():
    """premarket-2026-12-23 slide 3 asked twice for lines the writer may not change"""
    say = "8 % appears in both ‘Advanced Micro Devices falls 8%’ and ‘Indian investors saw’"
    head, dek = "Advanced Micro Devices falls 8% in chip selloff", "Indian investors tracking US tech stocks saw AMD fall 8% on Tuesday as chips sold off."
    s = {"heading": head, "dek": dek, "lockedCopy": {"heading": head, "dek": dek}, "block": "para", "copy": ["Chips fell."]}
    assert run(s, lambda s: [say] if "8%" in s["dek"] else [])
    assert "8%" not in s["dek"] and s["dek"] == s["lockedCopy"]["dek"] and s["heading"] == head and "fall on Tuesday" in s["dek"]


def test_a_move_with_its_months_has_a_period():
    def said(line):
        return [x for x in clear_copy.one(2, {"block": "para", "heading": "Inflation cools", "copy": [line]}, {}) if "no period" in x]
    assert not said("US inflation rose 3.8% in the 12 months through November, after rising 3.9% in October.")
    assert said("US inflation rose 3.8%.")


def test_a_quarter_gets_the_year_its_fact_gives():
    """“which year's second quarter” (evening-2026-12-21-v3, slide 6, E-238)"""
    year = sw.years("F06 | … a manufacturing margin of 13.5% in the second quarter of FY27.")
    assert year == {"2": "FY27"} and sw.years("in the second quarter") == {}
    assert sw.years("up in Q2 FY27 from Q2 FY26") == {}                            # two years: which one is meant is not code's to say
    assert sw.clear("Belrise Industries' profit margin, second quarter", year) == "Belrise Industries' profit margin, second quarter of FY27"
    assert sw.clear("It was 13.5% in Q2.", year) == "It was 13.5% in Q2 of FY27."
    assert sw.clear("Sales in the second quarter of FY26.", year) == "Sales in the second quarter of FY26."
    assert sw.clear("Sales fell in the first quarter.", year) == "Sales fell in the first quarter."


def test_an_inflation_rate_is_a_rate():
    line = "US inflation rose 3.8% in the 12 months through November, after rising 3.9% in October."
    assert sw.clear(line, {}) == "US inflation was 3.8% in the 12 months through November, after 3.9% in October."
    assert sw.clear("Inflation rose to 3.8% in November.", {}) == "Inflation rose to 3.8% in November."
    assert sw.clear("The UK arm is wholly owned through other group companies.", {}) == "The UK arm is wholly owned."


def test_an_empty_row_leaves_a_table_that_can_spare_it():
    row = lambda *v: [{"name": f"Row {i}", "value": x} for i, x in enumerate(v)]  # noqa: E731
    spec = {"slides": [{}, {"block": "rows", "rows": row("Cash", "Can change under the agreement", "€90.82 million")}, {}]}
    assert sw.tidy(spec, [2], lambda n: []) and [r["value"] for r in spec["slides"][1]["rows"]] == ["Cash", "€90.82 million"]
    spec = {"slides": [{}, {"block": "rows", "rows": row("Cash", "Can change under the agreement")}, {}]}
    assert not sw.tidy(spec, [2], lambda n: []) and len(spec["slides"][1]["rows"]) == 2                     # two rows: the writer's
    assert any("tells the reader nothing" in x for x in clear_copy.one(2, spec["slides"][1], {}))


def test_what_readers_had_to_decode_goes_back_once():
    def said(line, heading="Belrise Industries buys AE Group"):
        return [x for x in clear_copy.one(2, {"block": "para", "heading": heading, "copy": [line]}, {}) if "figure of speech" in x or "more than one" in x]
    assert said("That brings aircraft manufacturing into view for its shareholders.") and said("The group would buy 100% of Audeline.")
    assert not said("The group would buy 100% of Audeline.", "Belrise Industries signs") and not said("Belrise Industries would buy its first plant.")


def test_a_table_takes_a_term_in_its_dek_and_never_crashes():
    """premarket-2026-12-24-v2 stopped on it: a table has no "copy", "bullets" or "items" (test 41, E-250)"""
    say = "“PCE” is never explained: add “the inflation gauge the US central bank watches” in the sentence that uses it"
    s = {"block": "rows", "rows": [{"name": "PCE inflation", "value": "3.8%"}], "dek": "Lower energy costs cooled inflation."}
    assert not run(s, lambda s: [say])
    s["dek"] = "PCE rose."
    assert run(s, lambda s: [] if "(the" in s["dek"] else [say]) and s["dek"].startswith("PCE (the inflation gauge")
    for block in (None, "", "para", "bullets", "numbered", "rows"):                  # any shape of slide, with nothing in it
        assert not run({"block": block}, lambda s: [say]) and not sw.tidy({"slides": [{}, {"block": block}, {}]}, [2], lambda n: [])


def test_up_from_a_higher_figure_claims_no_direction():
    row = lambda v, c: sw.right_way({"value": v, "change": c})["change"]  # noqa: E731
    assert row("3.8%", "up from 3.9% in October 2026") == "vs 3.9% in October 2026"
    assert row("86%", "up from 83% before the inflation data") == "up from 83% before the inflation data"
    assert row("₹4,889 crore", "Down from ₹3,914 crore") == "vs ₹3,914 crore"
    assert row("₹201 crore", "up from 83%") == "up from 83%" and row("Above 30%", "down from 40%") == "down from 40%"


def test_a_year_and_a_clock_the_fact_leaves_out_go():
    fact = "F12 | Traders priced in an 86% chance of a US rate hike in January, up from 83% before the inflation data."
    assert sw.clear("US rate hike chance, January 2027", {}, fact) == "US rate hike chance, January"
    assert sw.clear("5,06,60,446 shares", {}, "offer for sale of 50,660,446 shares") == "50,660,446 shares"
    assert sw.clear("12 months through November 2026", {}, "in the 12 months through November … 23 December 2026") == "12 months through November"
    assert sw.clear("The record date is 30 December 2026.", {}, "a record date of 30 December 2026") == "The record date is 30 December 2026."
    assert sw.clear("Spot gold fell 0.2% to $3,615.88 per ounce by 0030 GMT on Thursday.", {}, "F10 | …") == "Spot gold fell 0.2% to $3,615.88 per ounce on Thursday."


def test_a_headlines_first_word_is_no_kicker():
    s = {"kicker": "Gold Split", "heading": "Spot gold slips as US futures rise"}      # "Spot" stood over test 41's slide 4 in the replay
    assert not run(s, lambda s: ["kicker “Gold Split” belongs to another story: name this slide's own"] if s["kicker"] == "Gold Split" else [])


def test_a_smaller_finding_is_no_new_one():
    assert not sw.opened({"53 words on the slide (≤ 50)"}, ["51 words on the slide (≤ 50)"])
    assert sw.opened({"51 words on the slide (≤ 50)"}, ["53 words on the slide (≤ 50)"]) and sw.opened(set(), ["51 words on the slide (≤ 50)"])
    fig = "figure(s) {} are not in this slide's fact rows"
    assert not sw.opened({fig.format(["26", "2027"])}, [fig.format(["26"])]) and sw.opened({fig.format(["26"])}, [fig.format(["2027"])])
    assert sw.opened({"“Fed” is never explained"}, ["“PCE” is never explained"])


def test_last_years_period_is_a_year_earlier():
    fact = "F01 | PhonePe reported a net profit of ₹201 crore in H1FY27, compared with a ₹1,684 crore loss in the same period of the previous financial year."
    assert sw.clear("PhonePe net loss, H1FY26", {}, fact) == "PhonePe net loss, a year earlier"
    assert sw.clear("It lost ₹1,684 crore in H1 FY26.", {}, fact) == "It lost ₹1,684 crore a year earlier."
    assert sw.clear("PhonePe net profit, H1FY27", {}, fact) == "PhonePe net profit, H1FY27"
    assert sw.clear("PhonePe net loss, H1FY26", {}, "a profit in H1FY27") == "PhonePe net loss, H1FY26"          # the fact compares nothing


def test_an_error_in_the_polish_never_stops_a_paid_run(monkeypatch):
    spec = {"slides": [{}, {"block": "para", "copy": ["Brent rose."]}, {}]}

    def broken(spec, nums, found):
        spec["slides"][1]["copy"][0] = "half a change"
        raise TypeError("'NoneType' object is not iterable")
    monkeypatch.setattr(sw, "settle", broken)
    assert "TypeError" in sw.polish(spec, [2], lambda n: [], lambda n: [])[0] and spec["slides"][1]["copy"] == ["Brent rose."]


def test_a_change_with_no_figure_leaves_the_row():
    assert sw.no_bare_move({"name": "October", "value": "3.9%", "change": "rose"}) == {"name": "October", "value": "3.9%"}
    assert sw.no_bare_move({"value": "3.9%", "change": "rose 0.2%"})["change"] == "rose 0.2%"


def test_a_list_line_that_tells_the_heading_again_is_left_out():
    s = {"block": "numbered", "heading": "Patanjali Foods proposes a ₹965 crore buyback cap",
         "items": ["The buyback is capped at ₹965 crore.", "It pays at most ₹400 per share.", "That equals 9.98% of its capital."]}
    assert [new for _, _, new in sw.without(s, "The buyback is capped at ₹965 crore.")] == [s["items"][1:]]
    assert not list(sw.without(s, "It pays at most ₹400 per share."))                       # a figure of its own stays
    assert not list(sw.without({**s, "items": s["items"][:2]}, "The buyback is capped at ₹965 crore."))      # two lines stay two
