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
