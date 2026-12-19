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

import seedance
import seedream
import studio_role


class SeedanceTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.directory = self.root / "work"
        self.directory.mkdir()
        folder = self.root / "studio/posters/smoke-cover"
        folder.mkdir(parents=True)
        Image.new("RGB", (432, 540), "teal").save(folder / "loop-plate.png")
        self.spec = {"poster": "smoke-cover", "name": "loop", "plate": "studio/posters/smoke-cover/loop-plate.png",
                     "action": "The engine idles and the car body shudders slightly while exhaust smoke curls.",
                     "still": "the ground and the canopy"}
        self.created = []

    def api(self, request, *, timeout):
        url = request.full_url
        if url == seedance.TASKS:
            body = json.loads(request.data)
            self.assertEqual(request.headers["Authorization"], "Bearer fixture-key")
            self.created.append(body)
            roles = [item.get("role") for item in body["content"] if item["type"] == "image_url"]
            self.assertEqual(roles, ["first_frame", "last_frame"] if body["model"] in seedance.LAST_FRAME else ["first_frame"])
            self.assertIn("camera is locked", body["content"][0]["text"])
            self.assertIn("never move", body["content"][0]["text"])
            if body["model"] in (seedance.FAST, seedance.PRO):
                self.assertEqual(body["frames"], seedance.FRAMES)
                self.assertTrue(body["camera_fixed"])
            else:
                self.assertFalse(body["generate_audio"])
            return BytesIO(json.dumps({"id": "cgt-123"}).encode())
        if url == f"{seedance.TASKS}/cgt-123":
            return BytesIO(json.dumps({"status": "succeeded", "frames": 97,
                                       "content": {"video_url": "https://cdn.example/v.mp4"},
                                       "usage": {"completion_tokens": 88000}}).encode())
        if url == "https://cdn.example/v.mp4":
            return BytesIO(b"\x00\x00\x00\x18ftypmp42fixture")
        raise AssertionError(url)

    def test_role_server_writes_clip_receipt_and_reuses(self):
        socket_path = self.directory / "role.sock"
        with patch.dict(os.environ, {"SEEDANCE_API_KEYS": "fixture-key", "RM_STUDIO_ROLE_SOCKET": str(socket_path)}), \
             patch.object(studio_role, "ROOT", self.root), \
             patch.object(seedance, "urlopen", side_effect=self.api), \
             studio_role.RoleServer(socket_path, "smoke", {}, "midday") as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                reply = studio_role.call_role_server("seedance-video", json.dumps(self.spec))
                self.assertNotIn("error", reply, reply)
                self.assertEqual(reply["path"], "studio/posters/smoke-cover/assets/seedance/loop.mp4")
                row, = seedream.measurements(self.directory)
                self.assertEqual((row["model"], row["provider_model"], row["tokens"]), ("seedance", seedance.FAST, 88000))
                self.assertAlmostEqual(row["spend"], 0.088, places=3)
                self.assertFalse(reply["usage"] is None)
                again = studio_role.call_role_server("seedance-video", json.dumps(self.spec))
                self.assertTrue(again["reused"])
                # A pre-existing paid take from before the rigidity instruction is still reusable.
                receipt = (self.root / reply["path"]).with_suffix(".seedance.json")
                meta = json.loads(receipt.read_text())
                old_prompt = meta["prompt"].replace(seedance.RIGID_LOCK, "")
                meta["prompt_sha256"] = seedance.sha256(old_prompt.encode()).hexdigest()
                receipt.write_text(json.dumps(meta))
                self.assertTrue(studio_role.call_role_server("seedance-video", json.dumps(self.spec))["reused"])
                self.assertEqual(len(self.created), 1)
            finally:
                server.shutdown()

    def closed(self, *models):
        def api(request, *, timeout):
            if request.full_url == seedance.TASKS and json.loads(request.data)["model"] in models:
                raise HTTPError(request.full_url, 404, "x", {}, BytesIO(b'{"error": {"code": "ModelNotOpen"}}'))
            return self.api(request, timeout=timeout)
        return api

    def test_pro_fast_only_no_silent_fallback(self):
        with patch.object(seedance, "urlopen", side_effect=self.api):
            reply = seedance.generate(self.root, self.directory, "fixture-key", "smoke", {**self.spec, "exact": True, "name": "exact"})
        self.assertEqual(reply["model"], seedance.FAST)
        self.assertFalse(reply["last_frame"])
        with patch.object(seedance, "urlopen", side_effect=self.closed(seedance.FAST)), \
                self.assertRaisesRegex(seedance.ImageError, "not activated"):
            seedance.generate(self.root, self.directory, "fixture-key", "smoke", {**self.spec, "name": "closed"})
        self.assertEqual(len(self.created), 1)

    def test_refuses_another_posts_plate_and_vague_action(self):
        with self.assertRaisesRegex(seedance.ImageError, "own cover"):
            seedance.generate(self.root, self.directory, "k", "other", self.spec)
        with self.assertRaisesRegex(seedance.ImageError, "motion action"):
            seedance.generate(self.root, self.directory, "k", "smoke", {**self.spec, "action": ""})
        with self.assertRaisesRegex(seedance.ImageError, "SEEDANCE_API_KEYS"):
            seedance.generate(self.root, self.directory, "", "smoke", self.spec)


if __name__ == "__main__":
    unittest.main()
