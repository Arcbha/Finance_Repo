"""what stopped 14 crore investors after its first look, attempt 4 (midday-2026-12-20-v3, E-405), on its own saved words"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import editorial  # noqa: E402
import repair  # noqa: E402
import repair_round  # noqa: E402
import sameness  # noqa: E402
import slide_build  # noqa: E402

HEAD = "NSE trading accounts cross 28 crore"
BODY = "They rose from 27 crore in September 2026 to 28 crore by December 17, 2026."


def twice(*lines):
    return [x for x in editorial.copy_issues(lines) if "appears in both" in x]


def test_a_comparison_keeps_both_ends_under_a_headline_that_gives_one():
    assert not twice(HEAD, BODY)
    s = {"heading": HEAD, "dek": "Each broker can give a separate code.", "block": "para", "copy": [BODY]}
    slide_build.heading_echo(s)
    assert s["copy"] == [BODY]
    assert not twice("Spot gold climbs to $3,706.70", "Spot gold rose from $3,650.10 to $3,706.70 on Friday evening.")


def test_a_figure_only_told_again_still_counts():
    assert twice(HEAD, "NSE now has 28 crore client codes with its brokers.")
    assert twice(HEAD, "The count rose to 28 crore by December 17, 2026.")
    assert twice("Codes rose from 27 crore in 2025", "The count was 27 crore, NSE said in its note.")


SPEC = {"slides": [{"title": "x"}, {"heading": "y"}, {"type": "end", "line": "Follow The Rupee Magazine"}]}


def fresh(*hits):
    return {"elements": ["a"], "resting_hits": [{"slide": n, "element": e, "instead": "z"} for n, e in hits], "verdict": "FAIL", "why": "w"}


def test_the_closing_slides_house_design_is_no_repeat():
    got = sameness.house_end(fresh((3, "text-only closing slide with logo lockup")), SPEC)
    assert got["verdict"] == "PASS" and got["resting_hits"] == []


def test_every_other_likeness_still_counts():
    both = sameness.house_end(fresh((3, "text-only closing slide with logo lockup"), (2, "dusk tower photo band")), SPEC)
    assert both["verdict"] == "FAIL" and [h["slide"] for h in both["resting_hits"]] == [2]
    for one in (fresh((3, "orange cloth held by a crowd")), fresh((2, "text-only slide with logo")), fresh()):
        assert sameness.house_end(one, SPEC) == one
    assert sameness.house_end(fresh((2, "logo lockup")), {"slides": SPEC["slides"][:2]})["verdict"] == "FAIL"


def test_a_headline_the_review_calls_repeated_may_tell_another_fact():
    found = [{"what": "desk: Replace the repeated cover news with the regional split"}]
    assert any(repair_round.TOLD_BEFORE.search(f["what"]) for f in found)
    assert not repair_round.TOLD_BEFORE.search("desk: Give the exchange's full name in the headline")
    s = {"heading": "NSE adds 1 crore people in eight months", "lockedCopy": {"heading": "NSE adds 1 crore people in eight months"}, "copy": ["More people are joining."]}
    new, src = {"heading": "North India supplied 40% of NSE's latest additions"}, ["North India accounted for 40% of the latest one crore NSE investor additions."]
    assert repair.check_patch(s, new, src, ("heading",), ())[1]
    assert not repair.check_patch(s, new, src, ("heading",), repair.numbers(s["heading"]))[1]


def test_a_body_that_only_says_its_new_headline_again_is_settled():
    s = {"heading": "North India supplied 40% of NSE's latest additions", "dek": "NSE has more than 14 crore investors."}
    both = "adds: 40 % appears in both ‘North India supplied 40% of NSE's latest add’ and ‘North India made up 40% of the 1 crore added’"
    assert repair_round.only_told_above(both, s)
    for other in ("adds: 1 crore appears in both ‘NSE adds’ and ‘North India’", both + "; 52 words on the slide (≤ 50)", "lost figure(s) ['38']", ""):
        assert not repair_round.only_told_above(other, s)


SIEMENS = "As of March 2026, Siemens had a total order book of ₹45,000 crore, of which ₹26,300 crore came from its Mobility business."


def test_its_named_business_owns_the_figure_its_fact_gives_it():
    """the desk's right line was refused on 26 December and Siemens ended needs-repair (midday-2026-12-17-v3)"""
    import claims
    head = "Siemens Limited has ₹45,000 crore in orders"
    assert not claims.owner("Its Mobility business accounted for ₹26,300 crore of that.", [SIEMENS], [SIEMENS], head)
    assert not claims.owner("Mobility business held ₹26,300 crore of that total.", [SIEMENS], [SIEMENS], head)
    assert claims.owner("Its Energy business accounted for ₹26,300 crore of that.", [SIEMENS], [SIEMENS, "Its Energy business grew 5%."], head)


def test_a_figure_of_the_headline_is_dated_in_the_list_and_not_told_twice():
    import settle_words
    head = "Siemens Limited has ₹45,000 crore in orders"
    assert settle_words.dated("As of March 2026, the total order book was ₹45,000 crore.", head) == "The total order book figure is as of March 2026."
    assert settle_words.dated("As of March 2026, pending orders totalled ₹45,000 crore.", head) == "The pending orders figure is as of March 2026."
    for line in ("As of March 2026, the order book was ₹26,300 crore.", "The order book was ₹45,000 crore.", "As of March 2026, the order book rose 8% to ₹45,000 crore."):
        assert settle_words.dated(line, head) == line
