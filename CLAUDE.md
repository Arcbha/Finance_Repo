@AGENTS.md

## Claude Code notes

- Role: engineer — setup, fixes, component and kit changes. Per-reel production runs in OpenCode (port 4096) unless the user asks for a step here.
- Never run `/init` in OpenCode or Claude Code (it would overwrite AGENTS.md / CLAUDE.md).
- Always ask the user before anything that spends ElevenLabs or OpenRouter credits (`npm run vo` without `--estimate`, `npm run sfx` without `--check`, any paid API call).
- Save work with: `npm run save -- "<message>"`
- **Colour is the colorist's — IRON GATE** (editor, 2026-11-24). Unless the editor hands over a palette (hexes or a named palette) in that request, every colour decision goes to the **colorist** agent: palette, accent, gradients, UI/end-screen colours, tints, the colour journey, the grade, and every later colour fix. It applies to every pipeline: studio reels, standalone HTML reels, carousels, Remotion reels (`reel.json` accent/canvas) and one-off pages. Claude Code, directors and builders never type a colour of their own. Mood words ("bright", "neon green on black", "colourful") are a brief for the colorist, not a palette. The colorist writes `color.json` with `"chosen_by": "colorist"`, or `"editor"` plus `"editor_palette"` verbatim. `python3 engine/color_gate.py <dir>` blocks render, carousel, audit and encode on any colour it never approved (E-043). Run it with `/color <slug|dir>`.

## Start here (every new chat)

**Links and auto-resume** (editor, 2026-11-25): a news link in the chat or RM Inbox is the story (`engine/article.py`); every long run checkpoints to `studio/jobs/` and `/resume` (automatic via the RM auto-resume scheduled task / `npm run autoresume`) continues it after a usage limit. If the SessionStart hook lists an open job, offer `/resume` first. Spec: `studio/jobs/README.md`. **Schedule** (same day): artwork shelf + future runs + the 07:45 IST pre-market post (`/premarket`) and the 17:45 IST post-market post (`/postmarket`, off until switched on), `/run-due`, RM scheduler task — `studio/schedule/README.md`. **RM Inbox** is a second repo (`Arcbha/rm-inbox`, public, GitHub Pages; Finance_Repo is private so Pages can't host it here): any change to a file the page reads or writes → attach it with add_repo and change both in the same session; the contract lives in this repo.

**Web links never wait on a chat question** (editor, 2026-11-27): when a weblink must be opened, fetch it straight away. The Default cloud environment already has **unrestricted** network, so no new environment is needed for web access — don't propose one. If a host is ever refused by the network policy (an environment with limited access), don't ask in chat: call `get_environment` and then `update_environment` (add the exact host) or `create_environment` at once, in the same turn. The platform's own one-click approval card still appears — it can't be switched off by any rule — but nothing else waits on the editor.

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

**Scripts:** every script (reel or carousel) follows the golden rulebook `studio/SCRIPT-RULEBOOK.md` (editor, 2026-11-17). **Visuals:** every carousel/reel is slot-planned by the golden visual matrix `studio/VISUAL-MATRIX.md` (one signature, one wild, data, explainers; memes are the editor's, added by hand — 2026-11-26). **Covers:** every carousel cover and framework passes `studio/COVER-PLAYBOOK.md` (claim + tension word + one focal point + huge type + contrast, 3-second test 5/5; CTA second-last, receipt last), checked in the storyboard and at every render (editor, 2026-11-18). **Covers are code-built by default** (editor, 2026-11-26, §7b), never a generic internet image; the face may be drawn in code (§7c). **Inspiration is a creative choice, not a fence** (editor 2026-11-27, §7d): with a visual from the editor, pick what looks best for the post — own pose/crop/composition, a heavy copy improved and customised (the marble statue for the gold post), the given image or a real person's photo as the picture, or a mix. **The cover drives the story** (editor, 2026-11-26): its overall picture gives the context of the news that follows, literal, metaphor or a mix (the green bull); the visuals provided are inspiration (COVER-PLAYBOOK §8).

**Cinematic / trailer posts:** start from `studio/TRAILER-PLAYBOOK.md` (the bar: `nvidia-comeback-trailer` v8, editor 2026-11-24 "This is the level we wanted to achieve"; exemplar `studio/exemplars/nvidia-comeback-trailer-v8.md`). B-roll: the **broll-artist** agent + `studio/BROLL.md` (metaphorical, larger-than-life B-roll per sentence). Colour: the colorist (iron gate).

Read `studio/STATE.md` first — current reels, standing decisions, open items. Rules and the editor's taste: `studio/PLAYBOOK.md` (P/T lines). Visual vocabulary: `studio/novelty.json`. End a working session with `/handoff` so the next chat inherits everything.

## Roadmap

- **Phase 1 — Bring-up**
  - [x] Demo renders (stills, MP4, QA, audit — only expected gates fail)
  - [x] Keys and model IDs verified
  - [x] Commands ported to Claude Code (.claude/commands)
- **Phase 2 — Pilot reel #1:** a real news story end to end in OpenCode (/new-reel → /script → /vo → /storyboard → /build → user reviews in Remotion Studio on port 3000 → /audio → /render → /audit). Claude Code fixes whatever the OpenCode agents can't.
- **Phase 3 — Reels 2–5:** one reel per OpenCode session. Every new failure goes into error-log.md and the audit. After reel 5: review OpenRouter spend per reel and per agent, and quality against the design system; decide on model swaps or a flat-rate coding plan.
- **Phase 4 — Steady state:** short weekly maintenance session. Fix recurring issues, improve components, update model IDs and prices.

## Studio build (complete — now producing reels; status in studio/STATE.md)

Stages, in build order: 1 folders/memory ✓ → Inbox site ✓ → 4 ingest ✓ → 2 engine ✓ (CXMT SSIM 0.9935) → 2b PhotoHero + NumberStack ✓ → 5 style-audit ✓ → 3 assets ✓ → 6 agents ✓ (.claude/agents: studier, director, builder, critic, learner) → 7 commands ✓ (/study /reel /critique /rate /consolidate). Git: the user's standing instruction (2026-10-19) — open a PR from the claude/ branch and **merge it into `main` yourself, without waiting**; the codespace, RM Inbox and the inbox Action all run from `main`.
