from datetime import date
import json
from pathlib import Path
import tempfile
import unittest

from usage_report import report, save_codex_calls, save_receipt


class ModelUsageReportTests(unittest.TestCase):
    def test_ist_weeks_deduplicate_attempts_and_preserve_units(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            studio = root / "studio"
            studio.mkdir()
            legacy = {"at": "2026-11-29T18:31:00+00:00", "kind": "carousel", "measurements": [
                {"model": "sol", "session_pct": 99, "allocated": True},
            ]}
            (studio / "carousel-usage.json").write_text(json.dumps({"runs": {"post:1": legacy}}))
            cover = {**legacy, "action": "news-send-build", "process": "carousel", "phase": "first-build",
                     "measurements": [{"model": "sol", "tokens": 1200}, {"model": "codex-account", "session_pct": 7},
                                      {"model": "opus", "role": "poster-artist", "tokens": 25, "session_pct": 2}]}
            save_receipt(root, "post:1", cover)
            save_receipt(root, "post:1", cover)
            save_receipt(root, "brief:1", {
                "at": "2026-11-29T18:29:00+00:00", "kind": "brief", "action": "top-five-now", "phase": "brief",
                "measurements": [{"model": "sol", "tokens": 10000}],
            })
            current = report(root, date(2026, 11, 30), date(2026, 12, 6))["groups"]
            self.assertEqual(len(current), 1)
            self.assertEqual(current[0]["runs"], 1)
            self.assertEqual(current[0]["action"], "news-send-build")
            by_model = {item["model"]: item for item in current[0]["models"]}
            self.assertEqual(by_model["sol"]["tokens"], 1200)
            self.assertNotIn("quota_pct", by_model["sol"])
            self.assertEqual(by_model["codex-account"]["quota_pct"], 7)
            self.assertEqual(by_model["opus"]["role"], "poster-artist")
            previous = report(root, date(2026, 11, 23), date(2026, 11, 29))["groups"]
            self.assertEqual([group["action"] for group in previous], ["top-five-now"])

    def test_chat_escalation_and_reference_batch_are_reported_separately(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            at = "2026-12-04T10:00:00+05:30"
            log = root / "calls.jsonl"
            log.write_text("\n".join(json.dumps({"measurements": [{"model": "sol", "tokens": n}]}) for n in (100, 300)))
            save_codex_calls(root, log, "chat:msg:1", {"at": at, "kind": "chat", "action": "chat-send", "phase": "reply"})
            save_receipt(root, "study:1", {"at": at, "kind": "study", "action": "scheduler-reference-study",
                                         "phase": "reference-study", "reference_actions": ["reference-upload", "reference-send-links"],
                                         "measurements": [{"model": "sol", "tokens": 500}]})
            groups = report(root, date(2026, 12, 4), date(2026, 12, 4))["groups"]
            self.assertEqual([(g["phase"], g["models"][0]["tokens"]) for g in groups],
                             [("escalation", 300), ("reply", 100), ("reference-study", 500)])
            self.assertEqual(groups[-1]["reference_actions"], ["reference-send-links", "reference-upload"])
            self.assertEqual(groups[-1]["runs"], 1)
