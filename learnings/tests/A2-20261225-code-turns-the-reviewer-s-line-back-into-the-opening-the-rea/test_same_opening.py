"""The reader stops at code's own "What matters to <group>:"; the review's next "For <group>, …" must not bring it back."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repair_round as rr  # noqa: E402

FACT = "Patanjali Foods shares settled at ₹311.40 apiece on the NSE on Friday, 18 December 2026, down 0.51% from the previous close of ₹313."
OLD = "What matters to shareholders: Friday, 18 December brought a 0.51% fall from Thursday’s ₹313 close."
DESK = "For shareholders, the stock slipped 0.51% on Friday, 18 December, from Thursday’s ₹313 close."


def post(dek):
    slide = {"type": "still", "cite": "F06", "who": "shareholders", "heading": "Patanjali Foods closed at ₹311.40 on Friday", "dek": dek, "block": "para",
             "copy": ["Friday’s closing price was below the highest price proposed for the buyback."], "fact": FACT}
    return {"slug": "evening-2026-12-19-v2", "slides": [{"type": "cover"}, slide]}


def words(tmp_path, monkeypatch, dek, given):
    import slide_build
    monkeypatch.setattr(slide_build, "facts", lambda slug: {"F06": {"id": "F06", "text": FACT, "status": "OK"}})
    monkeypatch.setattr(rr, "words_owner", lambda d, spec, n: "copy")
    d = tmp_path / "evening-2026-12-19-v2"
    d.mkdir()
    (d / "cold-read.json").write_text(json.dumps({"desk": {"verdict": "FIX", "fixes": [{"slide": 2, "change": "Replace the unclear dek.", "set": {"dek": given}}]}}))
    spec, per = post(dek), {2: [rr.finding("copy", "desk: Replace the unclear dek.", 2)]}
    notes, whole = rr.print_reviewer_words(d, spec, per)
    return spec["slides"][1]["dek"], whole, per[2][0]["what"]


def test_the_refused_opening_does_not_come_back(tmp_path, monkeypatch):
    dek, whole, what = words(tmp_path, monkeypatch, OLD, DESK)
    assert dek == OLD and not whole                     # not called settled: no paid look at it
    assert "opens with 'What matters to" in what        # and the writer is told why


def test_a_true_sentence_is_printed(tmp_path, monkeypatch):
    new = "Shareholders saw the stock slip 0.51% on Friday, 18 December, from Thursday’s ₹313 close."
    dek, whole, _ = words(tmp_path, monkeypatch, OLD, new)
    assert dek == new and whole == {2}


def test_the_first_time_is_as_before(tmp_path, monkeypatch):
    dek, whole, _ = words(tmp_path, monkeypatch, "Shares fell 0.51% from the previous close of ₹313, a loss for shareholders.", DESK)
    assert dek.startswith("What matters to shareholders: ") and whole == {2}
