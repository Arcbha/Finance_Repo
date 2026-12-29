import concept_check as K

HELD = [{"status": "OK", "text": "DLite Mobile App services were briefly paused over suspicious IPs."},
        {"status": "HOLD", "text": "The application is now working normally."}]


def cover(w=984, y=222, size=96, medium="photograph", **more):
    return {"claim": {"lines": ["a", "b"], "w": w, "y": y, "size": size}, "coverTest": {"language": {"medium": medium, **more}}}


def test_a_picture_may_not_show_a_held_outcome():
    line = "the bars are level with the floor and the customer walks through; it shows access returning"
    assert len(K.claims(line, HELD)) == 2
    assert not K.claims(line, HELD + [{"status": "OK", "text": "The application is now working normally."}])
    assert not K.claims("the approval is not yet given: an empty chamber, approval still to come", [{"status": "OK", "text": "Parliament must give approval."}])


def test_a_real_place_is_never_given_a_photographic_look():
    assert K.real_place("documentary photograph: a passer-by in front of the NSE building")
    assert not K.real_place("fine engraving of the NSE building") and not K.real_place("photograph of a server room")


def test_two_covers_differ_in_two_ways():
    assert K.alike(cover(), cover()) and K.alike(cover(), cover(medium="gouache illustration"))
    assert not K.alike(cover(), cover(w=600, medium="collage")) and not K.alike(cover(view="front"), cover(size=128, view="from above"))


def test_a_borrowed_detail_is_not_influence():
    o = lambda how: {"coverTest": {"artwork": {"taste": {"how": how}}}}
    assert K.lent(o(["composition", "technique"]))["counts"] and not K.lent(o("detail"))["counts"] and not K.lent({})["counts"]


def test_no_caller():
    from pathlib import Path
    assert not [p.name for p in Path(K.__file__).parent.glob("*.py") if "concept_check" in p.read_text() and p.name not in ("concept_check.py", "test_concept_check.py")]
