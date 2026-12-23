"""a bought cover picture just under the render size is enlarged in seconds, only where the switch is on (test 16, 2026-12-23)"""
import subprocess

import pytest
from PIL import Image

import cover_build
import post_budget


@pytest.mark.parametrize("folder,width,on,fast", [
    ("assets/seedream", 1280, True, True),
    ("assets/seedream", 1280, False, False),
    ("assets/seedream", 800, True, False),      # more than twice its size: the model still does it
    ("assets", 1280, True, False),              # the editor's art and photos keep Real-ESRGAN
])
def test_which_upscaler(tmp_path, monkeypatch, folder, width, on, fast):
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    monkeypatch.setattr(post_budget, "phase_on", lambda name, slug=None: on and name == "14_fast_cover_upscale" and slug == "p")
    src = f"studio/posters/p-cover/{folder}/a.png"
    (tmp_path / src).parent.mkdir(parents=True)
    Image.new("RGB", (width, width * 5 // 4)).save(tmp_path / src)
    seen = []

    def run(cmd, **kw):
        seen.append(cmd)
        Image.new("RGB", (8, 10)).save(cmd[cmd.index("-o") + 1])
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(cover_build.subprocess, "run", run)
    assert cover_build.sharpen(src, slug="p").endswith("-x2160.png")
    assert ("--lanczos" in seen[0]) is fast


def test_on_only_for_the_test_post():
    assert post_budget.phase_on("14_fast_cover_upscale", "premarket-2026-12-22")
    assert not post_budget.phase_on("14_fast_cover_upscale", "premarket-2026-12-23")
