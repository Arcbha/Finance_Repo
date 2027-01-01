"""E-294: a move is never printed from a previous close that is not the last one."""
import json

import carousel
import editorial
import gift_nifty

PRE = "premarket-2026-12-24-v9"


def row(value, at, close="25488.00", **more):
    return {"value": value, "previousClose": close, "change": "-15.50", "pct": "-0.06%", "at": at, "source": "Groww", **more}


def post(root, slug, r):
    d = root / "studio/carousels" / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "gift-nifty.json").write_text(json.dumps(r))
    (d / "notes.md").write_text("| F01 | Gold fell. | savers | S01 | — | OK |\n")
    return d


def test_the_same_close_over_a_later_close_is_an_old_one(tmp_path, monkeypatch):
    monkeypatch.setattr(gift_nifty, "ROOT", tmp_path)
    now = row("25472.50", "24-Dec-2026 07:50")
    assert gift_nifty.old_close(now) == ""                                          # nothing to compare with
    post(tmp_path, "premarket-2026-12-23", row("25560.50", "23-Dec-2026 17:31"))
    assert gift_nifty.old_close(now) == ""                                          # read after the last close: the same one is right
    post(tmp_path, "premarket-2026-12-22", row("25478.00", "23-Dec-2026 07:38"))
    assert "23-Dec-2026 07:38" in gift_nifty.old_close(now)
    assert gift_nifty.old_close(row("25472.50", "24-Dec-2026 07:50", "25499.00")) == ""
    post(tmp_path, "premarket-2026-12-22", {"value": "25478.00", "oldClose": "25488.00", "at": "23-Dec-2026 07:38"})
    assert gift_nifty.old_close(now)                                                # a reading already put right still tells


def test_slide_two_prints_the_level_alone(tmp_path, monkeypatch):
    monkeypatch.setattr(gift_nifty, "ROOT", tmp_path)
    post(tmp_path, "premarket-2026-12-23", row("25478.00", "23-Dec-2026 07:38"))
    d = post(tmp_path, PRE, row("25472.50", "24-Dec-2026 07:50"))
    slides = [{"type": "cover"}, {"cite": "F01", "copy": [], "fact": "F01 | Gold fell."}, {}, {"type": "end"}]
    assert gift_nifty.apply(PRE, slides)
    s = slides[1]
    assert s["copy"] == ["An early signal for Indian shares: GIFT Nifty (overnight Nifty futures) was at 25,472.50 at 7:50 am IST."]
    assert "25,488" not in s["fact"] + (d / "notes.md").read_text() and "0.06" not in s["fact"] + (d / "notes.md").read_text()
    assert editorial.market_issues(PRE, s, s["copy"]) == []
    assert not carousel.allcaps(s["copy"][0])
    assert editorial.market_issues(PRE, s, ["GIFT Nifty was flat."])
    was = json.dumps(slides)
    gift_nifty.apply(PRE, slides)
    assert json.dumps(slides) == was


def test_a_rendered_slide_keeps_what_it_prints(tmp_path, monkeypatch):
    monkeypatch.setattr(gift_nifty, "ROOT", tmp_path)
    post(tmp_path, "premarket-2026-12-23", row("25478.00", "23-Dec-2026 07:38"))
    r = row("25472.50", "24-Dec-2026 07:50")
    d = post(tmp_path, PRE, r)
    (d / "out").mkdir()
    (d / "out/02.png").write_bytes(b"x")
    assert gift_nifty.lasting(PRE, r) == r
