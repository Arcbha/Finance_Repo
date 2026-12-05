import base64
from io import BytesIO
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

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

    def response(self, request, *, timeout):
        body = json.loads(request.data)
        self.assertEqual(request.full_url, seedream.ENDPOINT)
        self.assertEqual(request.headers["Authorization"], "Bearer fixture-key")
        self.assertEqual(body["model"], seedream.MODEL)
        self.assertEqual(body["response_format"], "b64_json")
        return BytesIO(json.dumps({"data": [{"b64_json": base64.b64encode(self.image()).decode(),
                                              "size": "1280x1600"}],
                                   "usage": {"generated_images": 1, "input_images": len(body.get("image", [])),
                                             "output_tokens": 8000}}).encode())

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

    def test_unwired_provider_stops(self):
        with self.assertRaisesRegex(seedream.ImageError, "SEEDANCE_API_KEYS"):
            seedream.generate(self.root, self.directory, "", "smoke", self.spec, post_kind="poster")

    def test_credit_rates(self):
        self.assertEqual(seedream.estimate(1280 * 1600, 3), .044)
        self.assertEqual(seedream.estimate(2048 ** 2, 3), .059)


if __name__ == "__main__":
    unittest.main()
