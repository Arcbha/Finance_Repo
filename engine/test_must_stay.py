"""E-400: a body that is only too long comes back shorter, not stripped of what the reader needs (saved lines of evening-2026-12-21-v5)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slide_build  # noqa: E402

LONG = {"block": "bullets", "heading": "RBI lends nearly 5 trillion rupees", "dek": "Cash for banks.", "lockedCopy": {"heading": "RBI lends nearly 5 trillion rupees", "dek": "Cash for banks."},
        "cite": "F03", "bullets": ["The RBI lent through variable-rate repo (VRR) over the past two weeks.", "A repo is a short loan against bonds.", "Banks want more of it."]}


def asked(s, why):
    spec = {"slug": "x", "slides": [{"type": "cover"}, s, {"type": "end"}]}
    return slide_build.request(spec, [2], {"F03": {"text": "RBI lent cash."}}, ["place"], {}, {2: [why]}, "x")


def test_what_the_reader_needs_is_named():
    keep = slide_build.must_stay(LONG)
    assert "variable-rate repo (VRR)" in keep[0] and "two weeks" in keep and any("A repo is a short loan" in x for x in keep)


def test_a_plain_body_and_a_bare_use_name_nothing():
    assert slide_build.must_stay({"block": "para", "copy": ["Banks asked for more cash.", "The repo rate is 5.25%."]}) == []


def test_a_length_correction_says_what_must_stay_and_another_does_not():
    said = asked(dict(LONG), "70 words on the slide (≤ 50)")
    assert "must_stay_in_the_body" in said and slide_build.KEEP.strip()[:40] in said and "two weeks" in json.dumps(said)
    assert "must_stay_in_the_body" not in asked(dict(LONG), "the body repeats the heading")


def test_the_request_does_not_contradict_itself():
    assert "brackets" not in " ".join(slide_build.length_note("x", 2, {**LONG, "bullets": [x + " and more words to make this line far too long for its slide" * 2 for x in LONG["bullets"]]}))
    plain = {**LONG, "bullets": ["Banks asked for more cash from the central bank again and again this week, said three people who know." * 2] * 3}
    assert "brackets" in " ".join(slide_build.length_note("x", 2, plain))
    s = {**LONG, "heading": "RBI lends nearly 5 trillion rupees in two weeks"}
    assert "two weeks" not in slide_build.must_stay(s)


def test_a_time_another_slide_tells_is_not_asked_for():
    import clear_copy
    pack = {"F03": {"text": "The RBI used 14-day and 28-day operations."}, "F05": {"text": "Some banks expect longer cash."}}
    slides = [{"type": "cover"}, {"cite": "F03", "block": "para", "heading": "RBI lends", "copy": ["Loans ran 14 days and 28 days."]},
              {"cite": "F05", "block": "para", "heading": "Banks want more", "copy": ["Past loans ran 14 and 28 days."]}]
    away = clear_copy.spans_elsewhere(slides, pack)
    assert list(away) == [3] and slide_build.must_stay(slides[1], away.get(2)) == ["14 days and 28 days"] and slide_build.must_stay(slides[2], away[3]) == []
