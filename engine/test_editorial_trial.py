from hashlib import sha256
import json
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch

import editorial_trial
import image_trial
import seedream
import slide_build


class Trials(unittest.TestCase):
    def test_blind(self):
        def sample(name):
            return {n: dict(heading=f"{name} {n}", dek="A line", words=70, layout="hidden") for n in range(5)}
        data = [dict(slug=str(i), shipped=sample("old"), deepseek=sample("new")) for i in range(8)]
        page, key = editorial_trial.blind(data, random.Random(4))
        self.assertEqual(len(key), 10)
        self.assertEqual(len({k["slug"] for k in key.values()}), 8)
        self.assertNotIn("hidden", page)
        self.assertEqual(page.count("**A · new"), 5)
        for i, record in key.items():
            self.assertIn(record["deepseek"] + " · new", page.split("## ")[i])

    def test_hybrid(self):
        locked = {"heading": "Keep", "dek": "Also keep"}
        slide = dict(lockedCopy=locked, **locked)
        slide_build.merge({"slides": [slide]}, [1], {"1": {"heading": "Wrong", "dek": "Wrong", "layout": "centered-poster"}})
        self.assertEqual(slide["heading"], "Keep")
        self.assertEqual(slide["dek"], "Also keep")
        self.assertEqual(slide["layout"], "centered-poster")

    def test_image_switch(self):
        spec = dict(target="slide", slide_number=2)
        with patch("post_budget.phase_on", return_value=False):
            self.assertEqual(seedream.slide_route(spec), (seedream.MODEL, 2))
        with patch("post_budget.phase_on", return_value=True):
            self.assertEqual(seedream.slide_route(spec), (seedream.FLASH, 2))
            self.assertEqual(seedream.slide_route(dict(spec, refine="contrast")), (seedream.MODEL, 2))

    def test_verified_echo(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cover = root / "studio/posters/sample-cover"
            asset = cover / "assets/seedream/a.png"
            asset.parent.mkdir(parents=True)
            asset.write_bytes(b"test")
            asset.with_suffix(".seedream.json").write_text(json.dumps(dict(model=seedream.MODEL,
                sha256=sha256(b"test").hexdigest())))
            (cover / "poster.json").write_text(json.dumps({"coverTest": {"base": str(asset.relative_to(root))}}))
            self.assertIsNone(image_trial.echo(root, "sample", 3, {}))
            slide = dict(coverEcho=True)
            self.assertIsNone(image_trial.echo(root, "sample", 2, slide))
            path = image_trial.echo(root, "sample", 3, slide)
            seedream.require_asset(root, path, root / "studio/carousels/sample/assets/seedream")
            asset.write_bytes(b"tampered")
            self.assertIsNone(image_trial.echo(root, "sample", 3, slide))

    def test_rollout_report_counts_failed_attempts(self):
        import rollout_report
        m = {"model": "deepseek", "requests": 3, "refused": 1, "detail": {"output": 1000},
             "per_stage": [{"stage": "repair", "turns": 1}, {"stage": "fix-a", "turns": 2}]}
        row = rollout_report.summarize("test", [{"status": status, "measurements": [m]} for status in ("failed", "done")])
        self.assertEqual((row["repairs"], row["fix_calls"], row["refused"]), (2, 4, 2))
        self.assertIsNone(row["observed_mandatory_checks"])
