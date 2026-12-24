"""a picture that needs more than ×4 gets a second Real-ESRGAN pass and reaches its size (E-232: a 380×210 editor picture
came out 1520×840 for a 2160 px cover and failed 'Picture resolution'); an older one-pass copy is made again"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import upscale  # noqa: E402


def _fake(monkeypatch):
    calls = []
    monkeypatch.setattr(upscale, "setup", lambda quiet=False: True)
    monkeypatch.setattr(upscale, "esrgan_x4", lambda a: calls.append(a.shape[:2]) or np.repeat(np.repeat(a, 4, 0), 4, 1))
    return calls


def test_past_four_times_a_second_pass_reaches_the_size(tmp_path, monkeypatch):
    calls = _fake(monkeypatch)
    src = tmp_path / "small.png"
    Image.new("RGB", (380, 210), (90, 120, 150)).save(src)
    out = upscale.upscale(src, tmp_path / "big.png", min_short=2160)
    assert min(Image.open(out).size) == 2160
    assert calls == [(210, 380), (540, 977)]           # the second pass lands on a quarter of the target


def test_four_times_or_less_is_one_pass(tmp_path, monkeypatch):
    calls = _fake(monkeypatch)
    src = tmp_path / "small.png"
    Image.new("RGB", (800, 600), (90, 120, 150)).save(src)
    out = upscale.upscale(src, tmp_path / "big.png", min_short=2160)
    assert min(Image.open(out).size) == 2160 and len(calls) == 1


def test_an_older_copy_short_of_the_size_is_made_again(tmp_path, monkeypatch):
    import cover_build
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    src = tmp_path / "art.png"
    Image.new("RGB", (380, 210)).save(src)
    old = tmp_path / "art-x2160.png"
    Image.new("RGB", (1520, 840)).save(old)
    ran = []

    def run(cmd, **_):
        ran.append(cmd)
        Image.new("RGB", (3909, 2160)).save(cmd[cmd.index("-o") + 1])
        return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()
    monkeypatch.setattr(cover_build.subprocess, "run", run)
    assert cover_build.sharpen("art.png", scale=2) == "art-x2160.png" and ran
    assert min(Image.open(old).size) == 2160
