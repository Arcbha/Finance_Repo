"""E-444 and E-445: two stops of old builds that no answer could have put right."""
import carousel
import slide_build


def asked(line):
    return [x for x in carousel.english_problems({"slot": "data", "type": "clip"}, [line]) if x.startswith("% of what")]


def test_a_target_range_needs_no_base():
    for line in ("On December 9 the Fed, the US central bank, set its target range at 4% to 4.25%.",
                 "On December 9 the US Fed, the American central bank, lifted its rate to a 4% to 4.25% range.",
                 "The bank cut rates from 5% this week."):
        assert not asked(line), line
    assert asked("The company moved 12% into a new fund.")
    assert asked("The change came to 4% after the meeting.")


def test_a_repeated_layout_is_changed_by_code():
    a, b = slide_build.layouts()[:2] if isinstance(slide_build.layouts(), list) else sorted(slide_build.layouts())[:2]
    sl = [{}, {"layout": a, "block": "para"}, {"layout": b, "block": "para"}, {"layout": b, "block": "para"}, {}]
    slide_build.merge({"slides": sl}, [3], {"3": {"copy": ["Gold rose to a new high."]}})
    assert sl[2]["layout"] not in (a, b)
    sl[2].update(layout=b, lockedFields=["layout"])
    slide_build.merge({"slides": sl}, [3], {"3": {"copy": ["Gold rose to a new high."]}})
    assert sl[2]["layout"] == b


def test_a_saved_picture_order_is_cleaned():
    art = "A trading screen displaying the Nifty 50 index level. Glowing numbers on a dark background."
    s = {"layout": "x", "block": "para", "art": art}
    slide_build.merge({"slides": [{}, s, {}]}, [2], {"2": {"copy": ["The index ended flat."]}})
    assert not slide_build.asks_for_text(s["art"])
    s.update(art=art, seedreamAssets=[{"src": "a.png"}])
    slide_build.merge({"slides": [{}, s, {}]}, [2], {"2": {"copy": ["The index ended flat."]}})
    assert s["art"] == art
