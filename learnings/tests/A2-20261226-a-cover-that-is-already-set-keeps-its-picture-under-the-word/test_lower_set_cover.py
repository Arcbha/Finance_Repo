"""A cover that is already set has its picture moved below the wordmark too, free (midday-2026-12-25-v2)."""
import json
import subprocess

import autofix
import cover_build as cb
import pytest
from PIL import Image, ImageDraw

SLUG = "x"


@pytest.fixture
def cover(tmp_path, monkeypatch):
    monkeypatch.setattr(cb, "ROOT", tmp_path)
    monkeypatch.setattr(autofix, "ROOT", tmp_path)
    d = tmp_path / "studio/posters/x-cover"
    d.mkdir(parents=True)
    spec = {"options": [{"id": "a", "label": {"x": 60, "y": 700, "size": 28, "text": "25 December"},
                         "claim": {"x": 60, "y": 768, "size": 96, "lines": ["Acme files", "for a sale"]},
                         "dek": {"x": 60, "y": 1090, "size": 44, "lines": ["Buyers wait for the price."]}}]}
    color = {"base": "#FBFCFD", "type": "#17182B", "type_soft": "#4A4C63"}
    monkeypatch.setattr(cb, "load", lambda slug: (d, spec, color))

    def draw(head):
        page = Image.new("RGB", (cb.W, cb.H), (250, 200, 90))
        ImageDraw.Draw(page).rectangle(head, fill=(20, 15, 15))
        page.save(d / "art.png")
        (d / "poster.html").write_text('<img class="art" id="art" src="/studio/posters/x-cover/art.png" alt="">')
        (d / "poster.json").write_text(json.dumps({"chosenOption": "a"}))
        (d / "cover-spec.json").write_text("{}")
    return d, draw


def test_only_a_picture_that_stands_under_the_wordmark_is_set_again(cover, monkeypatch):
    d, draw = cover
    draw((200, 60, 330, 420))
    assert cb.can_lower(SLUG, "a")
    draw((600, 60, 800, 420))
    assert not cb.can_lower(SLUG, "a")                            # beside it
    draw((200, 60, 330, 420))
    (d / "loop.json").write_text('{"ok": true}')
    assert not cb.can_lower(SLUG, "a")                            # its clip was filmed from this very frame


def test_the_page_is_built_again_once_and_buys_nothing(cover, monkeypatch):
    d, draw = cover
    draw((200, 60, 330, 420))
    ran = []

    def run(cmd, **k):
        ran.append(cmd[2:])
        (d / "poster.html").write_text('<img class="art" id="art" src="/studio/posters/x-cover/art.png" alt="" style="top:48px;bottom:auto">')
        return subprocess.CompletedProcess(cmd, 0, "", "")
    monkeypatch.setattr(autofix.subprocess, "run", run)
    assert autofix.lower_cover(SLUG) and ran == [["finish", "x", "a", "--force"]]
    assert not autofix.lower_cover(SLUG) and len(ran) == 1        # it stands lower now: never twice


def test_a_post_without_its_cover_files_is_left_alone(cover):
    assert not autofix.lower_cover(SLUG)
