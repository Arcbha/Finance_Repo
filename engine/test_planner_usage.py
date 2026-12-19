"""7A (2026-12-19): planner usage keeps cached / new / output tokens, turns and tool calls."""
import json
import unittest

import carousel_usage


class Split(unittest.TestCase):
    def test_claude_attempt_keeps_split_once(self):
        cost = {"attempts": [{"role": "planner", "session_pct": 20, "turns": 140, "minutes": 61.5, "account": "A",
                              "models": {"claude-sonnet-x": {"tokens": 1000, "weight": 1, "detail": {
                                  "input": 50, "cache_read": 900, "cache_write": 30, "output": 20}}}}]}
        (row,) = carousel_usage.claude_measurements(cost)
        self.assertEqual(row["detail"]["cache_read"], 900)
        self.assertEqual(row["attempt"]["turns"], 140)
        self.assertEqual(row["role"], "planner")

    def test_codex_turn_split(self):
        log = "\n".join(map(json.dumps, [
            {"type": "thread.started", "thread_id": "t"},
            {"type": "item.completed", "item": {"type": "command_execution"}},
            {"type": "item.completed", "item": {"type": "agent_message"}},
            {"type": "turn.completed", "usage": {"input_tokens": 1000, "cached_input_tokens": 800,
                                                 "output_tokens": 50, "reasoning_output_tokens": 30}}]))
        d = carousel_usage.cli_codex_turn(log, "gpt-6.2-sol")["detail"]
        self.assertEqual((d["input"], d["cache_read"], d["output"], d["reasoning"], d["turns"], d["tool_calls"]),
                         (200, 800, 50, 30, 1, 1))


if __name__ == "__main__":
    unittest.main()
