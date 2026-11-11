"""A citation or accent property alone must not certify missing evidence."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import learning_check as check


class LearningEvidenceTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.reel = 'studio/reels/test'
        for name, value in {
            'studio/design-languages.json': {'languages': {'data': {}}},
            'studio/color-profile.json': {'refs': [{'id': 'ig-ref'}]},
            'studio/easing-library.json': {'curves': [{'bez': [0.2, 0, 0.2, 1]}]},
            'references/index.json': {'cards': [{'id': 'ig-ref', 'studied': True}]},
            self.reel + '/shotlist.json': {'opener': {'design_language': 'data'}},
            self.reel + '/color.json': {'accent': '#aabbcc', 'ground': ['#001122']},
        }.items():
            self.write(name, json.dumps(value))
        self.write('references/cards/ig-ref/card.md', 'A studied reference')
        self.write('studio/script-lab.md', 'ig-ref: story turn')
        self.write(self.reel + '/color.md', 'ig-ref · COLOR.md')
        self.write(self.reel + '/notes.md',
                   'Learned from: ig-ref · T43\nScript lessons applied: stake; turn; ig-ref\n')
        self.write(self.reel + '/shots/Test.js',
                   "const accent='#aabbcc', ground='#001122'; E.bez(.2,0,.2,1);")

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def report(self):
        with patch.object(check, 'ROOT', self.root), contextlib.redirect_stdout(io.StringIO()):
            passed = check.main('test')
        return passed, (self.root / self.reel / 'audit/learning.txt').read_text()

    def test_complete_static_evidence(self):
        self.assertTrue(self.report()[0])

    def test_accent_cannot_stand_in_for_ground(self):
        self.write(self.reel + '/shots/Test.js',
                   "import C from '../color.json'; C.accent; E.bez(.2,0,.2,1);")
        passed, report = self.report()
        self.assertFalse(passed)
        self.assertIn('✗ Colour wired', report)

    def test_unstudied_reference_is_not_evidence(self):
        self.write('references/index.json', json.dumps({'cards': [{'id': 'ig-ref', 'studied': False}]}))
        passed, report = self.report()
        self.assertFalse(passed)
        self.assertIn('✗ Cards cited', report)

    def test_missing_card_is_not_evidence(self):
        (self.root / 'references/cards/ig-ref/card.md').unlink()
        self.assertFalse(self.report()[0])


if __name__ == '__main__':
    unittest.main()
