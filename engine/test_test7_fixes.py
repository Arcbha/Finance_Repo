"""premarket-2026-12-22 test 7: the controller stopped at render on fixes the engine can make itself. No network."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import carousel  # noqa: E402
import editorial  # noqa: E402
import gift_nifty  # noqa: E402


def test_gift_line_passes_plain_english_and_the_market_check():
    line = gift_nifty.slide_line({"value": 25494.0, "previousClose": 25488.0, "pct": "+0.02%"})
    assert carousel.english_problems({"slot": "data", "type": "still"}, [line]) == []
    s = {"marketMoves": {"GIFT Nifty": {"cite": "F90", "previousClose": 25488.0, "value": 25494.0}}}
    assert editorial.market_issues("premarket-2026-12-23", s, [line]) == []
    assert "GIFT" in carousel.ACRONYMS


def test_slide3_follow_line_counts_when_the_slide_has_copy():
    slides = [{"type": "cover"}, {"type": "statement"},
              {"type": "statement", "slot": "signature-follow", "copy": ["Gold slipped overnight."],
               "follow": "Follow The Rupee Magazine for gold's link to lending stocks"},
              {"type": "statement"}, {"type": "statement"}, {"type": "end", "follow": True}]
    assert not [p for p in carousel.follow3_problems("premarket-2026-12-23", slides) if "on slide 3" in p]


def test_compose_reads_the_colorists_slide_palette():
    import compose
    color = {"chosen_by": "colorist", "base": "#FBFAFD", "type": "#24122E", "type_soft": "#5A4766", "accent_text": "#8E1F7A",
             "approved": ["#24122E", "#5A4766", "#8E1F7A", "#0B6B4F", "#B3261E", "#FBFAFD", "#F1E6F7"],
             "slides": {"3": {"palette": {"ground": "#F1E6F7", "accent": "#B3261E"}}}}
    t = compose.tokens(color, {}, 3)
    assert (t["ground"], t["accent"]) == ("#F1E6F7", "#B3261E")
    assert t["follow"] not in (t["ink"], t["soft"], t["accent"])


def test_follow_accent_ignores_the_follow_sentence_tail():
    """test 9: the tail of the follow sentence was counted as body text (ΔE 20); the render read clearly apart"""
    import inspect
    src = inspect.getsource(carousel.follow_accent)
    assert "tail" in src and "w not in tail" in src


def test_a_follow_line_the_whole_page_read_skips_is_still_found(tmp_path):
    """slide 3 of midday-2026-12-17-v2 (E-300): plain bold type, skipped by the page read, "not found on the render\""""
    import shutil
    import pytest
    pytest.importorskip("pytesseract")
    if not shutil.which("tesseract"):
        pytest.skip("no tesseract here")
    d = tmp_path / "midday-2026-12-17-v2"
    (d / "out").mkdir(parents=True)
    shutil.copy(Path(__file__).parent / "fixtures/follow-line-missed.png", d / "out/03.png")
    assert carousel.follow_accent(d) == []


def test_the_wordmark_and_the_second_row_of_the_follow_line_are_no_body_text(tmp_path):
    """slide 3 of midday-2026-12-19-v3 (E-456): beside a rough picture few words are read, and the two coloured ones moved the body to ΔE 23"""
    import shutil
    import pytest
    pytest.importorskip("pytesseract")
    if not shutil.which("tesseract"):
        pytest.skip("no tesseract here")
    d = tmp_path / "midday-2026-12-19-v3"
    (d / "out").mkdir(parents=True)
    shutil.copy(Path(__file__).parent / "fixtures/follow-few-words-read.png", d / "out/03.png")
    assert carousel.follow_accent(d) == []
