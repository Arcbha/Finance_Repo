"""Regression tests: a metadata-only reference must never report learned."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import reference_audit as audit


class ReferenceAuditTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cid = 'ig-test'
        self.write('references/index.json', json.dumps({'cards': [
            {'id': self.cid, 'src': 'https://example.com/post', 'studied': True,
             'tags': ['follow links']}
        ]}))
        self.write('references/inbox/ig-test.json', '{}')
        self.write('references/inbox/ig-test/01.jpg', 'fixture-media')
        self.write('references/cards/ig-test/metrics.json', '{"images":1}')
        self.write('references/cards/ig-test/card.md',
                   '## Techniques\n- A concrete lesson\n## Links\n'
                   '- ✓ https://example.com/skill → studio/HOOKS.md: timing lesson\n')
        self.write('studio/HOOKS.md', 'ig-test timing lesson')
        self.write('studio/design-languages.json', '{"languages":{}}')

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def run_audit(self):
        with patch.object(audit, 'ROOT', self.root), contextlib.redirect_stdout(io.StringIO()):
            result = audit.main()
        return result, (self.root / 'references/audit.txt').read_text()

    def test_complete_evidence_passes(self):
        self.assertTrue(self.run_audit()[0])

    def test_missing_media_fails_even_with_card_and_inbox_record(self):
        (self.root / 'references/inbox/ig-test/01.jpg').unlink()
        passed, report = self.run_audit()
        self.assertFalse(passed)
        self.assertIn('missing or empty reference media', report)

    def test_empty_media_fails(self):
        self.write('references/inbox/ig-test/01.jpg', '')
        self.assertFalse(self.run_audit()[0])

    def test_lfs_pointer_fails(self):
        self.write('references/inbox/ig-test/01.jpg', 'version https://git-lfs.github.com/spec/v1\n')
        self.assertFalse(self.run_audit()[0])

    def test_missing_and_invalid_metrics_fail(self):
        path = self.root / 'references/cards/ig-test/metrics.json'
        path.unlink()
        self.assertFalse(self.run_audit()[0])
        for bad in ('not json', '[]', '{}'):
            with self.subTest(bad=bad):
                path.write_text(bad)
                self.assertFalse(self.run_audit()[0])

    def test_tick_without_link_evidence_fails(self):
        self.write('references/cards/ig-test/card.md',
                   '## Techniques\n- A lesson\n## Links\n- ✓ all learned\n')
        self.assertFalse(self.run_audit()[0])

    def test_blocked_link_fails(self):
        self.write('references/cards/ig-test/card.md',
                   '## Techniques\n- A lesson\n## Links\n- ✗ https://example.com — blocked\n')
        self.assertFalse(self.run_audit()[0])

    def test_pending_queue_prevents_complete_claim(self):
        self.write('references/queue/new.json', '{}')
        passed, report = self.run_audit()
        self.assertFalse(passed)
        self.assertIn('1 waiting', report)

    def test_nested_non_media_directory_does_not_crash(self):
        (self.root / 'references/inbox/ig-test/cache').mkdir()
        self.assertTrue(self.run_audit()[0])


if __name__ == '__main__':
    unittest.main()
