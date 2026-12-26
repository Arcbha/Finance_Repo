"""A deep dive is one story: its affected group is named once, where the news reaches it (E-437)."""
import clear_copy
import edition
import editorial_coordinator as ec


def slides(*deks):
    mid = [{"n": i, "who": "Lupin shareholders", "heading": "Lupin sells its Brazil unit", "dek": d, "cite": "F01", "fact": "Lupin sells its Brazil unit."} for i, d in enumerate(deks, 2)]
    return [{"n": 1, "heading": "Lupin sells", "fact": ""}, *mid, {"n": len(deks) + 2, "type": "end", "who": "Lupin shareholders", "heading": "Follow The Rupee Magazine", "fact": ""}]


PLAIN, NAMED = "The buyer is a Brazilian drug maker.", "Its shareholders keep the Indian business."


def asks_for_group(s):
    return [x["n"] for x in s if any("name the affected group" in e for e in edition.copy_errors(x["n"], x))]


def test_the_slide_that_names_the_group_keeps_the_duty():
    s = edition.group_told_once("midday-2026-12-26", slides(PLAIN, PLAIN, NAMED, PLAIN))
    assert [x["n"] for x in s if x.get("whoTold")] == [2, 3, 5, 6]
    assert asks_for_group(s) == []


def test_a_post_that_never_names_it_is_asked_once():
    s = edition.group_told_once("evening-2026-12-26", slides(PLAIN, PLAIN, PLAIN))
    assert asks_for_group(s) == [2]


def test_a_roundup_names_it_on_every_story():
    for slug in ("premarket-2026-12-26", "postmarket-2026-12-26", "", None):
        s = edition.group_told_once(slug, slides(PLAIN, PLAIN, NAMED))
        assert not any(x.get("whoTold") for x in s) and len(asks_for_group(s)) >= 2


def test_the_home_moves_with_the_words():
    s = edition.group_told_once("midday-2026-12-26", slides(NAMED, PLAIN, PLAIN))
    s[1]["dek"], s[2]["dek"] = PLAIN, NAMED
    edition.group_told_once("midday-2026-12-26", s)
    assert [x["n"] for x in s if x.get("whoTold")] == [2, 4, 5]


def test_the_planners_rule_is_the_one_the_check_reads():
    assert ec.EVERY_WHO in ec.RULES                        # the line a deep dive swaps for ONE_WHO


def test_the_writer_is_told_where_the_group_may_stay_away():
    s = slides(PLAIN, NAMED)
    edition.group_told_once("midday-2026-12-26", s)
    said = clear_copy.words_text({"slides": s}, [2, 3], {})
    assert "Slide(s) 2:" in said and "Slide(s) 2, 3" not in said
