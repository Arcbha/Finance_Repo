"""switch 25_short_cover_answer: the cover call copies no list the engine holds, and a correction sees only what is wrong"""
import json

import creative_director as cd
import post_budget


def answer():
    opt = lambda i: {"id": i, "claim": {"lines": ["Bosch *falls* 6%"], "size": 96}, "coverTest": {"mode": "own", "artwork": {  # noqa: E731
        "chose": None, "why": "none fits", "taste": {"from": "p1", "took": "ink line"}}}}
    return {"color": {"chosen_by": "colorist", "accent": "#2F5BEA", "type": "#121A2E", "accent_hi": "#4B74F5", "signals": {"move": "not #FF0000"},
                      "roles": {"field": {"hex": "#fbe56b"}}, "seeds": {"used": ["p1"]}},
            "cover_spec": {"options": [opt("a"), opt("c")], "chosen": "a"}, "strategy": "The folder is shut."}


def on(monkeypatch, short=True):
    monkeypatch.setattr(post_budget, "phase_on", lambda name, slug=None: name == "13_lean_creative" or short and name == "25_short_cover_answer")


def test_code_writes_the_offered_ids_and_the_approved_colours(monkeypatch):
    monkeypatch.setattr(cd, "offered_art", lambda slug: [{"id": f"up-{n:02}", "note": "", "src": f"studio/artwork/bm-up-{n:02}/01.jpg"} for n in range(50)])
    got = answer()
    cd.offered_ids(got, "s")
    cd.normalize(got)
    assert all(len(o["coverTest"]["artwork"]["offered"]) == 40 for o in got["cover_spec"]["options"])
    assert got["color"]["approved"] == ["#2F5BEA", "#121A2E", "#4B74F5", "#FBE56B"]      # no colour from the prose, none twice
    got["color"]["approved"] = ["#121A2E"]
    cd.normalize(got)
    assert got["color"]["approved"] == ["#121A2E"]                                        # an answer's own list stands


def test_every_offered_picture_can_still_be_named():
    arts = [{"src": f"studio/artwork/bm-20261128-1-shots-{n:02}/01.jpg", "note": ""} for n in (3, 5, 43)] + [
        {"src": "studio/artwork/bm-x/01.jpg", "note": ""}, {"src": "studio/artwork/bm-20261128-1-shots-44/01.jpg", "note": "for gold"}]
    assert cd.art_lines(arts) == ["- studio/artwork/bm-x/01.jpg", "- studio/artwork/bm-20261128-1-shots-44/01.jpg · note: for gold",
                                  "- studio/artwork/bm-20261128-1-shots-NN/01.jpg, NN = 03 05 43"]


def test_a_correction_sees_the_option_its_facts_and_the_palette(monkeypatch):
    ask = cd.patch_prompt(answer(), ["a: cover figure(s) ₹3 match no confirmed fact"], ["- F01: Bosch fell 6%"])
    sent = json.loads(ask.split("YOUR ANSWER:\n")[1])
    assert [o["id"] for o in sent["cover_spec"]["options"]] == ["a"] and "- F01: Bosch fell 6%" in ask
    assert sent["color"] == {"accent": "#2F5BEA", "type": "#121A2E", "accent_hi": "#4B74F5"} and "strategy" not in sent
    assert "artwork" not in sent["cover_spec"]["options"][0]["coverTest"]
    assert cd.asked_parts(answer(), ["a: claim too big", "Seed copied whole · p1"]) == answer()        # a fault of the palette: the whole answer
    assert cd.asked_parts(answer(), ["b: no such option"]) == answer()
    fixed = cd.patched(answer(), {"cover_spec": {"options": [{"id": "a", "claim": {"size": 88}}]}})
    assert fixed["cover_spec"]["options"][0]["claim"] == {"lines": ["Bosch *falls* 6%"], "size": 88} and fixed["color"] == answer()["color"]


def test_the_switch_is_off_until_a_post_is_named(monkeypatch):
    on(monkeypatch, short=False)
    assert not cd.short_answer("midday-2099-01-01")
    on(monkeypatch)
    assert cd.short_answer("midday-2099-01-01")
