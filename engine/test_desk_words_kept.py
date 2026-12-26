"""The first paid review of midday-2026-12-25-v2 (Sebi's trading curbs): the desk wrote finished words for five slides, and code refused two of them because
a date told twice on one slide had to go altogether. Also: what made the lines unclear in the first place."""
import json

import clear_copy
import editorial
import repair_round as rr
from test_repair_round import post, read, slide  # noqa: F401

HEAD6 = "Sebi proposes October 1, 2027 for the next batch"
FACT6 = "F05 | The next 1,000 companies will be covered by the extended framework from October 1, 2027, Sebi proposed on 24 December 2026."
LATER = {"heading": HEAD6, "dek": "The wider trading restrictions would take effect later for companies in the next batch.",
         "copy": ["Companies in the next batch join from October 1, 2027, spreading the regulator's wider net in steps."],
         "fact": FACT6, "who": "companies in the next batch", "lockedCopy": {"heading": HEAD6}}
DESK6 = {"slide": 6, "set": {"dek": "These companies come right after the first batch in Sebi's rollout.",
                             "body": ["Sebi proposes that their wider trading pauses start on October 1, 2027."]}}
TOWERS = "Replace the dusk glass towers with a painted queue of company doors, the second group waiting behind a rope."


def sebi(post):
    (post.d / "facts.json").write_text(json.dumps({"facts": [{"id": "F05", "text": FACT6.partition(" | ")[2], "status": "OK"}]}))
    spec = json.loads((post.d / "carousel.json").read_text())
    spec["slides"][1] = slide(**LATER)
    (post.d / "carousel.json").write_text(json.dumps(spec))
    read(post, score=2, repeats=[{"slides": [2, 2], "figure": "October 1, 2027", "why": "The headline and body both say it."}],
         desk={"verdict": "1 fix", "voice": "PASS", "figures": [], "fixes": [], "clearer": [{**DESK6, "slide": 2}]})
    return spec


def test_a_date_told_twice_on_one_slide_keeps_one_telling(post):  # noqa: F811
    spec = sebi(post)
    found = rr.review_findings(post.d, spec)
    twice = [f for f in found if "told twice" in f["what"]]
    assert [(f["slide"], f["drop"], f["once"]) for f in twice] == [(2, [], ["October 1, 2027"])]
    notes, whole = rr.print_reviewer_words(post.d, spec, {2: found})
    assert 2 in whole and "in the review's own words" in notes[2]
    assert spec["slides"][1]["heading"] == HEAD6
    assert spec["slides"][1]["copy"] == ["Sebi proposes that their wider trading pauses start on that date."]


def test_an_answer_that_still_tells_it_twice_is_refused(post):  # noqa: F811
    spec = sebi(post)
    found = rr.review_findings(post.d, spec)
    _, why = rr.one_answer(spec, 2, found, {"copy": ["October 1, 2027 is the day for these companies, Sebi proposed."]}, {}, None)
    assert "still told twice on this slide: October 1, 2027" in why
    assert spec["slides"][1]["copy"] == LATER["copy"]


def test_a_date_is_one_figure():
    assert rr.figure_keys("October 1, 2027") == ["October 1, 2027"]
    assert rr.figure_keys("9% fall and ₹300 on 17 December") == ["17 December", "9", "300"]
    assert rr.times_told({"heading": "From October 1", "dek": "October 1, 2027 it is, not October 12."}, "October 1, 2027") == 2


def test_the_headline_count_leaves_the_dek_only_for_the_same_group():
    s = {"heading": "Sebi proposes a start date for 1,000 companies"}
    said = lambda dek: rr.told_once(s, {"dek": dek}, [])["dek"]  # noqa: E731
    assert said("These are the top 1,000 listed companies outside benchmark indices.") == "These are the top listed companies outside benchmark indices."
    for dek in ("The next 1,000 companies follow.", "The top 1,000 investors decide.", "They paid ₹1,000 each."):
        assert said(dek) == dek


def test_an_order_about_what_the_picture_shows_goes_to_the_picture():
    s = {"heading": HEAD6, "dek": LATER["dek"], "copy": LATER["copy"], "art": "An aerial dusk view of two clusters of modern corporate office towers.",
         "picture": {"subject": "Two groups of listed company office towers at dusk"}}
    assert rr.seen_not_read(s, TOWERS)
    for words in ("Replace the wider net with plain words a newcomer knows.", "Replace the dek with a sentence that names the companies.",
                  "Say which companies are meant and what starts, in plain words."):
        assert not rr.seen_not_read(s, words)
    assert not rr.seen_not_read({**s, "copy": ["The office towers stand for two groups."]}, TOWERS)       # the slide's own words name them


def test_the_next_thousand_are_not_the_top_thousand():
    top, more = "Sebi proposes a start date for 1,000 companies", "The next 1,000 companies follow the first set."
    assert not editorial.post_repeat_issues([(2, [top]), (6, [more])])
    assert editorial.post_repeat_issues([(2, [top]), (6, ["The 1,000 companies follow."])])
    assert editorial.post_repeat_issues([(2, [more]), (6, [more])])
    assert editorial.post_repeat_issues([(2, ["It sold 2,500 crore of shares."]), (6, ["The next 2,500 crore of shares follow."])])


def test_an_announcement_is_not_a_cause():
    text = "The top 1,000 listed companies will come under the extended framework from July 1, 2027. Sebi proposed a phased rollout of the extended framework after index constituents."
    row = {"id": "F04", "text": "The top 1,000 listed companies will come under the wider rules from July 1, 2027.", "cited": ["S01"],
           "why": "Sebi proposed a phased rollout of the extended framework after index constituents."}
    got = clear_copy.own_reason(dict(row), {"S01": text})
    assert "why" not in got and got["background"] == row["why"]
    for why in ("Sebi proposed the freeze to prevent insider trading.", "Shareholders approved the conversion ahead of a planned IPO.",
                "Tax outflows drove the liquidity deficit."):
        assert not (clear_copy.ANNOUNCED.search(why) and not clear_copy.PURPOSE.search(why))


def test_terms_the_reader_did_not_know_are_asked_for_before_the_review():
    lines = {2: ["Listed companies outside benchmark indices start first."], 4: ["Sebi wants to block insider trading linked to UPSI events."]}
    slides = [{"heading": "x", "block": "para", "copy": lines.get(n, ["Nothing here."])} for n in range(1, 6)]
    found = clear_copy.unexplained(slides)
    assert "benchmark indices" in found[2][0] and "UPSI" in found[4][0]
    assert clear_copy.DECODE.search("the clock runs from its listing quarter") and clear_copy.DECODE.search("spreading the regulator's wider net")


def test_a_fixed_dek_opens_when_the_headline_tells_the_same_date():
    s = slide(**{**LATER, "dek": "They start on October 1, 2027.", "lockedCopy": {"heading": HEAD6, "dek": "They start on October 1, 2027."}})
    twice = {**rr.finding("copy", "October 1, 2027 is told twice on this slide: say it once", 2), "once": ["October 1, 2027"]}
    assert rr.opened(s, [twice]) == {"dek"}
    assert rr.opened({**s, "dek": "They start later."}, [twice]) == set()


def test_an_approval_that_moved_a_price_stays_the_cause():
    text = "Steel shares rose 4% on Friday. The government approved a 12% safeguard duty on steel imports, which is why the shares rose."
    row = {"id": "F01", "text": "Steel shares rose 4% on Friday.", "cited": ["S01"], "why": "The government approved a 12% safeguard duty on steel imports."}
    assert clear_copy.own_reason(dict(row), {"S01": text})["why"] == row["why"]
