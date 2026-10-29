# Studio state — read this first in a new chat

Living handoff. `/handoff` rewrites it at the end of every working session; keep it ≤ 80 lines. Rules and taste live in
`studio/PLAYBOOK.md` (P = policy, T = editor's taste verdicts), the visual vocabulary in `studio/novelty.json`.

## How we work (standing decisions)
- **Visuals first, no VO/SFX** until the editor asks: story → stakes script (auto-checked) → visual preview on free estimated timings → audit + critic (2 loops) → editor watches. Voice (`/reel <slug> voice`, paid — ask once) only after sign-off.
- **Merge yourself.** Every finished step: PR from the `claude/` branch → merge into `main` via GitHub MCP, no waiting.
- **Model plan (step 0, running):** Opus director does Phase A + B and its own reel-local shots + photo choice (≤ 60 turns); Sonnet builder or Claude Code renders/audits; Opus critic ×2. Claude Code fixes mechanical/engine bugs itself between loops (cheaper than a director round).
- **Storyteller agent** (2026-10-29) owns Phase A — facts, two-source data, the script; the director starts at Phase B (assets + visuals). The six storytelling laws (T20) are checked on every financial-news script.
- **Scripts:** house skill `.claude/skills/reel-script/SKILL.md` (T19, editor 2026-10-29) — Reels/TikTok 30–60 s, brief + 3 hook options + AV table + anti-slop + self-score; every script verdict goes in `studio/script-lab.md`.
- **Read these specs before any reel (the director does):** `studio/HOOKS.md` (stakes + hook), `studio/NETFLIX.md` (look), `studio/CAMERA.md` (camera + subtitle cadence). PLAYBOOK T9–T18 are the editor's verdicts from 2026-10-22/23.
- **Credits:** never `npm run vo` without `--estimate`, nothing paid without asking once.
- Reply style: crisp, plain English, the editor reads on a phone.

## The editor's bar, in their words (2026-10-22/23) → where it lives
- "Netflix not Discovery … not PPT presentations … stakes for the user in the first 2 seconds … a story, FOMO or advice factor … a question or a thriller" → T15, HOOKS.md; `script_check` needs `STAKE:`/`QUESTION:` lines, first sentence ≤ 8 words, no buy/sell calls (SEBI).
- "Beige background similar to last time … signature shot and subtitle not enticing … make principles so the auditor can bifurcate" → T17, NETFLIX.md; audit "Cinematic" (cinema ≥ 1.75, ≤ 50 % flat-canvas seconds), "Look differs from the last 3" (Δ ≥ 25), "Signature is a set piece" (≥ 2.2). Calibration: bajaj 3.2 · spacex/crude 2.3 · beige ai-credit 1.4 · jio 1.1.
- "Camera zoom in/out … robotic" → T11, CAMERA.md, `shotlist.camera: "v2"` (one zoom direction per shot, accents ≤ 4 ≥ 5 s apart, whip only on cuts, photos one Ken Burns). "Subtitle word by word … nausea" → T12 (sense groups; compile does it under v2).
- "Signature shot appearing twice … right mix" → T9/T9b; "signature subtitle" (own E.capStyle ≥ 60 % cues, chips ≤ 1) → T10; "sector → top 2–3 players + performance" → T13; photos upright (EXIF baked) → T14; hook in motion + re-hook 2.5–5 s → T16; end card + name tags → T18.

## Reels
| slug | stage | audit / critic | notes · next |
|---|---|---|---|
| cxmt-memory-shock | golden baseline (voiced) | PASS | never change (v1 camera; all v2 engine changes are gated) |
| spacex-earnings · eternal-q2 · bajaj-ireda-jfs-q2 | visual finals | PASS / PASS | older rules (pre-T9); voice when asked |
| vodafone-idea-q2 | visual, rated (liked) | old PASS | TV-tower AgrField = editor's signature pick; not re-rendered |
| crude-oil-sensex-nifty | visual + **script v2** | v1 PASS | script v2 ("Own a Nifty fund? Down 5%…") not yet re-planned → visuals stale; next: Phase B on v2 |
| varmora-granito-q2 | visual signed off + **script v2** | PASS / ESC→fixed | script v2 ("Small caps just lost 9%… Time to buy?") → visuals stale; next: Phase B on v2 |
| ai-credit-spreads | **visual redo final** (noir datacentre, AlarmHall, floorlight) | PASS / PASS | cinema 1.39 → 3.24; end card + tags fixed; voice when asked |
| polymarket-india | **visual final on script v5.1** (storyteller) | PASS / PASS | 50 s; LoneStand + BigScreen new; Vaishnaw photo background softened; voice when asked (re-check: Kharge card ~0.8 s, poll hold ~0.4 s) |

## Cost (list price, studio/TOKENS.md)
Recent reels: vodafone $8.2 · crude $8.3 · varmora $11.9 · ai-credit $14.2 (incl. redo) · polymarket $17.7. Director is ⅔ of every reel. Lesson: a resumed director at 200k+ context costs ~$2–3 per fix round — for later rounds spawn a fresh director with a tight brief, and let Claude Code do mechanical fixes (anchors, layout, colours) itself. `studio/BRIEF.md` (one-page digest for the director) still not built.

## Open items
- polymarket-india: quote-card holds fixed in shotlist, not re-rendered (T22; B-roll now 4 photos, 20.0 % — thin, re-check at the voice pass).
- Phone token (RM Inbox 403): editor edits the `rm-inbox` token → Repository access: add Arcbha/Finance_Repo; Contents RW, Actions R. Not confirmed.
- crude + varmora: script v2 needs a visual re-plan (director Phase B), then render/audit/critic.
- Engine: HeadlineProof (library) tag ~25 px past the left margin in v1 reels; safe-zone audit now catches it.
- Engine: FieldFigure step label swap (~0.2 s); GoNoGo grey dash; anchors `word:x#n` count from the previous anchor.
- Look-differs: light reels compare mean colour (Δ ≥ 25); two dark reels compare hue mix (distance ≥ 0.35) — added 23 Oct after polymarket (violet) vs ai-credit (red/green) read Δ21 on the mean.

## Where things are
Engine `engine/` (compile.py, render.py, style_audit.py, script_check.py, assets.py, tokens.py, runtime/: play.js camera+captions, broll.js, main.js, shots/) ·
specs `studio/{HOOKS,NETFLIX,CAMERA}.md`, `engine/MOTION-KIT.md` · agents `.claude/agents/` · commands `.claude/commands/` ·
stories `news/inbox/<slug>` · reels `studio/reels/<slug>` (script-v1.md = pre-stakes script) · previews `studio/previews/` (RM Inbox → Studio).
