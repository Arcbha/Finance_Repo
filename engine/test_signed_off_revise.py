"""A change request that only had the last checks left makes no new cover file; the post it finished is not a failed run (E-226)."""
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_now

SLUG = "premarket-2099-01-05"
START = 4070937600.0                                    # 2099-01-01


@pytest.mark.parametrize("status, updated, found", [
    ("done", "2099-01-02T00:00:00Z", True), ("done", "2098-12-31T00:00:00Z", False), ("blocked", "2099-01-02T00:00:00Z", False)])
def test_a_run_that_only_signs_off(tmp_path, monkeypatch, status, updated, found):
    monkeypatch.setattr(build_now, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels" / SLUG
    (d / "out").mkdir(parents=True)
    (d / "out/01.png").write_bytes(b"x")
    os.utime(d / "out/01.png", (START - 9000, START - 9000))
    (d / "audit.txt").write_text("PASS\n")
    (tmp_path / "studio/jobs").mkdir()
    (tmp_path / "studio/jobs" / f"{SLUG}.json").write_text(json.dumps({"status": status, "updated": updated, "pipeline": "carousel"}))
    assert build_now.output_of("revise", SLUG, START, True)[0] is found
