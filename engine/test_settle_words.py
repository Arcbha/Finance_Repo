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
