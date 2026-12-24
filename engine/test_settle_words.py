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
