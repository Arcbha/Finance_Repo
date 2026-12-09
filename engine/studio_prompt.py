#!/usr/bin/env python3
"""engine/studio_prompt.py <out> <agent-models.json> [codex|claude] — the build-now prompt for the studio coordinator.

`codex` (default) is the Sol coordinator's prompt, unchanged from engine/codex_studio_run.sh. `claude` (editor 2026-12-07: when Sol
hits its usage limit the same work moves to Claude Sonnet) is the same prompt for a Claude Code coordinator: every role whose
provider is `codex` (Sol's) is a native Claude subagent from .claude/agents (their `model: sonnet` frontmatter), Opus and DeepSeek
roles still go through the role server (`engine/studio_role.py run`), and Seedream through `engine/seedream.py`."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))


def build(models_path, mode="codex"):
    prompt = (ROOT / "engine/prompts/build-now.md").read_text()
    for key in ("SLUG", "KIND", "NOTE", "ITEM", "REQ"):
        prompt = prompt.replace("{{" + key + "}}", os.environ.get(key, ""))
    request = json.loads((ROOT / "studio/schedule/build" / (os.environ["REQ"] + ".json")).read_text())
    if request.get("origin_thread") and request.get("origin_request"):
        message = ROOT / "studio/chat" / request["origin_thread"] / (request["origin_request"] + ".json")
        if message.is_file():
            original = json.loads(message.read_text())
            prompt += "\n\nOriginal editor message (preserve the exact instructions):\n" + json.dumps({
                "text": original["text"],
                "attachments": [str(message.parent / name) for name in original.get("images", [])],
            }, ensure_ascii=False)
    if request.get("cover_only"):
        prompt += """\n\nCOVER-ONLY REVISION. This scope overrides the full build and Fix instructions above.
Call the routed poster-artist with the full saved request and editor message. Read the existing cover
and its approved palette. Generate the artwork with Seedream using the artist’s brief and COVER-PLAYBOOK §7c. Review each named
face on the rendered poster. Run engine/poster.py render <cover-poster> --no-preview until it
passes, then run engine/carousel.py <slug> --publish-cover to deliver the revised still as slide 1.
Use only the cover-specific commands. Leave slides 2 onward, their assets and captions untouched.
If the existing carousel is waiting for a choice, revise the cover options and keep the job blocked
for the editor instead. Report success only after the revised cover is rendered and reviewed.
"""
    matrix = Path(models_path).read_text()
    if mode == "deepseek":
        prefix = """Run as the DeepSeek Flash coordinator (editor 2026-12-09: "Flash does the build and keep Claude only for words").
You do every build step yourself: reading the job and request files, gathering facts, layouts, carousel.json structure, Seedream
requests, renders, audits, fixes, spacing, freshness and desk checks, job-ledger checkpoints and the cover loop. Read studio/jobs/{{SLUG}}.json
and continue from the last finished stage; never redo a finished stage or regenerate a finished Seedream asset.
For named clerical roles (spacer, freshness, desk-editor, critic, director and the other `model: sonnet` agents) either do their
playbook yourself or call them with the Agent tool by name, run_in_background false; they run on Flash like you.

WORDS ARE CLAUDE'S. Every reader-facing word (the picks' wording, every headline, cover line, slide line, chart label sentence,
closing, both follow lines, the Instagram caption) is written by the storyteller role through the role server (below), and the
pop-culture call by pop-wit. Batch: one storyteller call writes all the lines of the post into carousel.json (give it the facts,
the slide plan with each slot's job and word limit, and studio/VOICE.md); one more call at most fixes the lines an audit or the desk
flags. You may cut a line to fit a length gate only by removing words, never by rewording. If the role server says Claude is
unavailable, write the words yourself by the storyteller playbook and note it in notes.md. When a cover selection is requested,
end at the Studio cover-options checkpoint.

""".replace("{{SLUG}}", os.environ.get("SLUG", ""))
    elif mode == "claude":
        prefix = """Run as the Claude Sonnet coordinator. Sol (the Codex coordinator) reached its usage limit partway through this
request, so its work moved to you. Everything Sol wrote is on disk: read studio/jobs/{{SLUG}}.json and the request's
files, continue from the last finished stage, and never redo a finished stage or regenerate a finished Seedream asset
(its provenance file proves it is finished). The studio instructions below are written for Claude Code: follow the same workflow.
For each named agent a stage requires, call it with the Agent tool by name (its .claude/agents file sets its model: Sol's roles are
`model: sonnet`, and they stay on Sonnet here), run_in_background false, and wait for it. Do not use a generic agent in place of a
mandatory named role. Use the usual studio render, audit and job-ledger checkpoints. For revisions, run the roles the change
and the mandated reviews require. When a cover selection is requested, end at the Studio cover-options checkpoint.

""".replace("{{SLUG}}", os.environ.get("SLUG", ""))
    else:
        prefix = """Run as the Sol coordinator. The following studio instructions use
Claude Code terminology for the existing playbooks. Execute the same studio
workflow using Codex. For each named agent that a stage requires, use the matching registered
custom agent type from the model map, or the external runner specified below,
and wait for it.
Use that role's assigned model across retries. Do not use the coordinator or
a generic agent in place of a mandatory named role. Read command and skill
files from .claude when referenced. Use the usual studio render, audit, and
job ledger checkpoints. For revisions, run the roles required by the change
and the mandated reviews. When a cover selection is requested, end at the
Studio cover-options checkpoint.

"""
    from studio_models import role_definitions, role_matrix
    routes = role_matrix(role_definitions())
    for name, route in routes.items():
        if route["provider"] != "codex":
            prefix += (
                f"For the {name} role ({route['provider']} {route['model']}), use "
                f"`python3 engine/studio_role.py run {name} --brief '<the exact stage brief>'` "
                "as one shell command and wait on its session if it is still running. "
                "Preserve the slug, relevant paths and earlier decisions in the brief. "
                + ("If Claude is unavailable, write the words yourself as its error says.\n" if route.get("words")
                   else "Stop with the returned error if the assigned provider cannot run.\n")
            )
    who = {"claude": "Sonnet", "deepseek": "Flash"}.get(mode, "Sol")
    prefix += (
        "The role server handles the artist's Astra fallback automatically if the Claude account pool is rate-limited. "
        "For a carousel, Opus directs both cover options, the shared palette and each downstream slide in cover-strategy.md. "
        "Include bookmark selection in that call. Reuse the strategy and approved assets on resumes and cover selects. "
        f"{who} requests all new artwork from Seedream, finishes the cover and its loop, and lays out the slides. "
        f"DeepSeek Flash's builder tools are reel-scoped, so {who} handles carousels. "
        "Use approved palette tokens for carousel fixes and apply literal editor-supplied colours verbatim. "
        "Standalone posters and reels use their existing role assignments. "
        "Have the appropriate reviewer inspect the builder's rendered stills before delivery.\n\n"
    )
    matrix = json.dumps(routes, indent=2)
    image_rules = (ROOT / "engine/prompts/seedream-art.md").read_text()
    art_direction = (ROOT / "engine/prompts/art-direction.md").read_text()
    return prefix + matrix + "\n\n" + prompt + "\n\n" + image_rules + "\n\n" + art_direction


if __name__ == "__main__":
    out, models = sys.argv[1], sys.argv[2]
    Path(out).write_text(build(models, sys.argv[3] if len(sys.argv) > 3 else "codex"))
