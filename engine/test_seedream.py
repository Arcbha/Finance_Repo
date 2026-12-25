import base64
from io import BytesIO
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from PIL import Image

import seedream
import studio_role


class SeedreamTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.directory = self.root / "work"
        self.directory.mkdir()
        self.spec = {"name": "option-a", "target": "cover", "prompt": "Paint a paper model."}

    def image(self):
        out = BytesIO()
        Image.new("RGB", (16, 20), "blue").save(out, format="PNG")
        return out.getvalue()

    def response(self, request, *, timeout, model=seedream.MODEL):
        body = json.loads(request.data)
        self.assertEqual(request.full_url, seedream.ENDPOINT)
        self.assertEqual(request.headers["Authorization"], "Bearer fixture-key")
        self.assertEqual(body["model"], model)
        self.assertEqual(body["response_format"], "url")
        return BytesIO(json.dumps({"data": [{"b64_json": base64.b64encode(self.image()).decode(),
                                              "size": "1280x1600"}],
                                   "usage": {"generated_images": 1, "input_images": len(body.get("image", [])),
                                             "output_tokens": 8000}}).encode())

    def test_a_recorded_leader_photo_is_no_generated_picture_and_any_other_file_still_is_refused(self):
        post = self.root / "studio/carousels/smoke"
        (post / "assets").mkdir(parents=True)
        for name in ("leader-anil-agarwal.jpg", "leader-nobody-known.jpg", "smelter.jpg"):
            (post / "assets" / name).write_bytes(self.image())
        spec = post / "carousel.json"
        name = lambda x: f"studio/carousels/smoke/assets/{x}"  # noqa: E731
        spec.write_text(json.dumps({"slides": [], "leaderFace": {"photo": "assets/leader-anil-agarwal.jpg"}}))
        self.assertTrue(seedream.leader_photo(self.root, name("leader-anil-agarwal.jpg"), post, spec))
        for other in ("leader-nobody-known.jpg", "smelter.jpg", "leader-mukesh-ambani.jpg"):
            self.assertFalse(seedream.leader_photo(self.root, name(other), post, spec), other)
        spec.write_text(json.dumps({"slides": []}))                 # not recorded by engine/leaders.py: refused as before
        self.assertFalse(seedream.leader_photo(self.root, name("leader-anil-agarwal.jpg"), post, spec))

    def test_socket_provenance_and_usage(self):
        source = self.root / "studio/editor-assets/smoke/art.png"
        source.parent.mkdir(parents=True)
        source.write_bytes(self.image())
        self.spec["refs"] = [str(source.relative_to(self.root))]
        socket_path = self.directory / "role.sock"
        with patch.dict(os.environ, {"SEEDANCE_API_KEYS": "fixture-key", "RM_STUDIO_ROLE_SOCKET": str(socket_path)}), \
             patch.object(studio_role, "ROOT", self.root), \
             patch.object(seedream, "urlopen", side_effect=self.response) as api, \
             studio_role.RoleServer(socket_path, "smoke", {}, "revise", True) as server:
            self.assertNotIn("SEEDANCE_API_KEYS", server.env)
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                reply = studio_role.call_role_server("seedream-image", json.dumps(self.spec))
                self.assertNotIn("error", reply, reply)
                self.assertTrue(seedream.verified(self.root / reply["path"]))
                row, = seedream.measurements(self.directory)
                self.assertEqual((row["images"], row["tokens"], row["spend"]), (1, 8000, .028))
                self.assertNotIn("fixture-key", json.dumps(reply))
                reused = studio_role.call_role_server("seedream-image", json.dumps(self.spec))
                self.assertTrue(reused["reused"])
                self.assertEqual(api.call_count, 1)
            finally:
                server.shutdown()
                worker.join()

    def test_cover_only_rejects_slide_when_carousel_exists(self):
        (self.root / "studio/carousels/smoke").mkdir(parents=True)
        self.spec["target"] = "slide"
        with patch.object(studio_role, "ROOT", self.root), studio_role.RoleServer(
            self.directory / "role.sock", "smoke", {}, "revise", True
        ) as server:
            reply = server.run_role("seedream-image", json.dumps(self.spec))
        self.assertIn("slide 1", reply["error"])

    def test_slide_two_and_three_select_different_models(self):
        self.assertEqual(seedream.slide_route({"target": "slide", "name": "slide-2"}), (seedream.MODEL, 2))
        self.assertEqual(seedream.slide_route({"target": "slide", "name": "custom", "slide_number": 3}), (seedream.FLASH, 3))
        self.assertEqual(seedream.slide_route({"target": "slide", "name": "slide-08-ticket"}), (seedream.FLASH, 8))
        self.assertEqual(seedream.slide_route({"target": "slide", "name": "variant", "slide_number": 4,
                                             "refine": "Match the painted texture"}), (seedream.MODEL, 4))
        with self.assertRaisesRegex(seedream.ImageError, "slide-number"):
            seedream.slide_route({"target": "slide", "name": "ambiguous"})

    def test_flash_receipt_and_provenance(self):
        spec = {**self.spec, "target": "slide", "name": "slide-3"}
        with patch.object(seedream, "urlopen", side_effect=lambda request, **kwargs: self.response(
            request, model=seedream.FLASH, **kwargs
        )) as api:
            first = seedream.generate(self.root, self.directory, "fixture-key", "smoke", spec, post_kind="carousel")
            self.assertTrue(seedream.verified(self.root / first["path"]))
            self.assertEqual((first["model"], first["usage"]["slide_number"], first["usage"]["spend"]), (seedream.FLASH, 3, .018))
            reused = seedream.generate(self.root, self.directory, "fixture-key", "smoke", spec, post_kind="carousel")
            self.assertEqual((reused["model"], reused["reused"]), (seedream.FLASH, True))
            self.assertEqual(api.call_count, 1)

    def test_deduplicate_concurrent_workers_and_reject_stale_prompt(self):
        from concurrent.futures import ThreadPoolExecutor
        spec = {**self.spec, "target": "slide", "name": "slide-3"}
        def generate(data):
            return seedream.generate(self.root, self.directory, "fixture-key", "smoke", data, post_kind="carousel")
        with patch.object(seedream, "urlopen", side_effect=lambda request, **kwargs: self.response(
            request, model=seedream.FLASH, **kwargs
        )) as api:
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(generate, [spec, spec]))
            self.assertEqual(sum(bool(x.get("reused")) for x in results), 1)
            with self.assertRaises(seedream.ImageError):
                generate({**spec, "prompt":"Changed subject"})
            with self.assertRaises(seedream.ImageError):
                generate({**spec, "name":"slide-4"})
            self.assertEqual(api.call_count, 1)

    def test_inactive_flash_records_fallback(self):
        spec = {**self.spec, "target": "slide", "name": "slide-4"}
        models = []

        def respond(request, **kwargs):
            model = json.loads(request.data)["model"]
            models.append(model)
            if model == seedream.FLASH:
                raise HTTPError(request.full_url, 404, "Not Found", {}, BytesIO(b'{"error":{"code":"ModelNotOpen"}}'))
            return self.response(request, **kwargs)

        with patch.object(seedream, "urlopen", side_effect=respond):
            reply = seedream.generate(self.root, self.directory, "fixture-key", "smoke", spec, post_kind="carousel")
        self.assertEqual(models, [seedream.FLASH, seedream.MODEL])
        self.assertEqual(reply["usage"]["routing_reason"], "Flash model not activated")
        self.assertEqual(reply["usage"]["spend"], .02)
        self.assertEqual(len(seedream.measurements(self.directory)), 1)

    def test_unwired_provider_stops(self):
        with self.assertRaisesRegex(seedream.ImageError, "SEEDANCE_API_KEYS"):
            seedream.generate(self.root, self.directory, "", "smoke", self.spec, post_kind="poster")

    def test_credit_rates(self):
        self.assertEqual(seedream.estimate(1280 * 1600, 3), .044)
        self.assertEqual(seedream.estimate(2048 ** 2, 3), .059)
        self.assertEqual(seedream.estimate(2048 ** 2, 3, seedream.FLASH), .018)


if __name__ == "__main__":
    unittest.main()


class LinkAnswerTest(unittest.TestCase):
    """premarket-2026-12-23-v9 (2026-12-23): base64 answers were cut off in transit (IncompleteRead) after the picture was made.
    The answer is a link now; a broken download is retried, and a later run downloads the saved link instead of buying again."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.directory = self.root / "work"
        self.directory.mkdir()
        self.spec = {"name": "option-a", "target": "cover", "prompt": "Paint a paper model."}
        out = BytesIO()
        Image.new("RGB", (16, 20), "blue").save(out, format="PNG")
        self.png = out.getvalue()

    def test_broken_download_is_retried_and_saved_link_is_reused(self):
        from http.client import IncompleteRead
        calls = {"api": 0, "get": 0}

        def opener(request, timeout=0):
            if getattr(request, "full_url", request) == seedream.ENDPOINT:
                calls["api"] += 1
                return BytesIO(json.dumps({"data": [{"url": "https://img.example/a.png", "size": "1280x1600"}],
                                           "usage": {"generated_images": 1}}).encode())
            calls["get"] += 1
            if calls["get"] <= 4:                       # the whole first run's downloads break
                raise IncompleteRead(b"")
            return BytesIO(self.png)

        with patch.object(seedream, "urlopen", side_effect=opener), patch("time.sleep"):
            with self.assertRaises(seedream.AnswerLost):
                seedream.generate(self.root, self.directory, "k", "smoke", self.spec, post_kind="carousel")
            sent = json.loads(next((self.root / "studio/posters/smoke-cover/assets/seedream").glob("*.seedream-sent.json")).read_text())
            self.assertEqual(sent["url"], "https://img.example/a.png")
            got = seedream.generate(self.root, self.directory, "k", "smoke", self.spec, post_kind="carousel")
        self.assertTrue(got["reused"])                   # so no stage row or cost line counts it as a second purchase
        self.assertEqual(calls["api"], 1)                # bought once, downloaded on the second run
        self.assertTrue((self.root / got["path"]).is_file())
        self.assertFalse(list((self.root / "studio/posters/smoke-cover/assets/seedream").glob("*.seedream-sent.json")))
