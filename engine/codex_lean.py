#!/usr/bin/env python3
"""engine/codex_lean.py — the settings of a lean Sol call (Archit's plan of 2026-12-24, step 5: Sol planning at most 25,000 tokens).

A bare coordinator call (editorial_coordinator.py's plan) needs no tools: it answers one JSON object from the prompt alone. Codex
still sent its own built-in instructions, the shell and image tools and its permission, app and environment blocks with every
turn: 9,216 of the 18,583 tokens of test 21's plan call (premarket-2026-12-18-v2, 2026-12-24) and of its correction too. Lean
replaces the built-in instructions with engine/prompts/codex-lean.md and turns those blocks and tools off.

On for posts named in economics.budget.phase_slugs "21_lean_plan" (post_budget.phase_on). A lean call that fails for any reason
but a usage limit is made once more without these settings (an older Codex that refuses a key fails before any model request).

    python3 engine/codex_lean.py        the extra arguments, one per line (engine/codex_run.sh reads them)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PHASE = "21_lean_plan"
INSTRUCTIONS = ROOT / "engine/prompts/codex-lean.md"
SETTINGS = ('features.shell_tool=false', 'features.view_image=false', 'features.unified_exec=false',
            'include_permissions_instructions=false', 'include_apps_instructions=false', 'include_environment_context=false',
            'include_collaboration_mode_instructions=false')


def on(slug):
    import post_budget
    return bool(slug) and post_budget.phase_on(PHASE, slug)


def args():
    """the `-c key=value` pairs that make a bare Codex turn lean"""
    pairs = (f'model_instructions_file="{INSTRUCTIONS}"',) + SETTINGS
    return [x for p in pairs for x in ("-c", p)]


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "engine"))
    print("\n".join(args()))
