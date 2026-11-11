"""Audit the current full-quality artifact, not a stale phone preview."""
import os
from pathlib import Path
import tempfile
import unittest

from motionlib import reel_video


class RenderSelectionTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def video(self, name, stamp, size=5000):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b'x' * size)
        os.utime(p, (stamp, stamp))
        return p

    def test_section_beats_newer_compressed_preview(self):
        section = self.video('studio/reels/test/renders/test-0-10s.mp4', 10)
        self.video('studio/previews/test.mp4', 20)
        self.assertEqual(reel_video('test', self.root), section)

    def test_newest_render_wins(self):
        full = self.video('studio/reels/test/renders/test.mp4', 10)
        section = self.video('studio/reels/test/renders/test-0-10s.mp4', 20)
        self.assertEqual(reel_video('test', self.root), section)
        os.utime(full, (30, 30))
        self.assertEqual(reel_video('test', self.root), full)

    def test_lfs_pointer_falls_back_to_preview(self):
        self.video('studio/reels/test/renders/test.mp4', 30, size=130)
        preview = self.video('studio/previews/test.mp4', 10)
        self.assertEqual(reel_video('test', self.root), preview)


if __name__ == '__main__':
    unittest.main()
