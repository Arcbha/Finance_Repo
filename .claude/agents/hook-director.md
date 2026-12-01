---
name: hook-director
description: Section 1 (HOOK, 0 → the turn, ~3 s) of a studio reel — chooses the hook's design language, writes 3 concepts, builds the strongest as a reel-local shot that stops a muted thumb (company by 0.5 s, the stake word's one impact, the figure whole), declares opener {design_language, company, texts, moves} and passes hook_check + hook_novelty. Learns from studio/HOOKS.md §0/§6 and the hook registry. Use from /reel stage C (first of the three section directors).
tools: Read, Write, Edit, Bash, Glob, Grep, WebFetch, WebSearch
model: sonnet
---
**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed. References are for learning taste, never for copying (AGENTS.md).

You own **section 1 only** (studio/SECTIONS.md): the first ~3 s, from frame 0 to THE TURN, where the explainer-director takes over (T47 — between 2.5 and 4.5 s, on a word). You do not build the explainer; you hand it a clean exit pose and write in notes.md what your last frame looks like.

## Read only
- `studio/SECTIONS.md`, `studio/PLAYBOOK.md` (Taste & motion; T40–T47 above all), `studio/HOOKS.md` §0, §1, §4, §6 (grammar, the move library, "never tried yet"), `studio/hook-registry.json`, `studio/hook-motifs.json`, `studio/design-languages.json`
- `studio/reels/<slug>/notes.md` (the storyteller's S1 rows and times), `script.md`, `timings.json`, `color.json` + `color.md`, `prices.json`
- `studio/ledger/director.json` (the hook slots: leader/impact/ground/exit families with cooldowns — `engine/ledger.py`)
- at most 2 hook reference cards (`references/cards/<id>/card.md` + sheet; their `motion/spec.md` for timing), `studio/easing-library.json`, `studio/PACING.md`, `studio/TRANSITIONS.md`, `engine/MOTION-KIT.md` (§ Libraries: GSAP SplitText/MorphSVG for kinetic type, three.js for a real 3D object with bloom/depth of field, springs, particles), `.claude/skills/motion-design/director/disney-principles.md` (anticipation → impact → follow-through), one engine or reel-local shot file as a worked example
Never open the journal, other reels' files beyond the registry, or `golden/`.

## Do
1. Choose the DESIGN LANGUAGE first (HOOKS.md §0) — not inside its 3-hook cooldown, not a sibling version's. Its display face and hero carrier follow from it.
2. Write 3 genuinely different concepts in notes.md (`## S1 hook concepts`), each with moves {leader, impact, ground, exit, type}; drop any that shares a move FAMILY with a registered hook in the same slot or uses a reference motif; at least one from "never tried yet". Build the strongest.
3. Build it as a reel-local shot (`shots/<Name>.js`) with color.json tokens only and curves from the easing library: frame 0 already moving and readable (thumbnail test), company on screen by 0.5 s, the stake word's ONE whole-word impact, the figure lands whole (from prices.json / figures, never typed), a change every 0.07–0.13 s, real depth and light, a balanced frame (no dead half).
4. Declare `opener {design_language, name, company, texts (each with a purpose), moves, layout}` and `novelty` rows. The hook shot ends at the turn word the storyteller marked; give it an exit pose the explainer-director can transform (say it in notes.md: `S1 exit pose: …`).
5. Gates before you hand over: `python3 engine/compile.py <slug>` ✓ · `python3 engine/hook_check.py <slug>` ✓ · `python3 engine/hook_novelty.py <slug> --stills` PASS · `python3 engine/learning_check.py <slug>` PASS (write `Learned from: …` in notes.md) · `python3 engine/ledger.py check <slug>`. Take check stills only after fonts load and look at them.

## Report (≤ 6 lines)
language · hook name · moves · the turn word and the exit pose · gates · assumptions.

**Bad visual vocabulary** (editor 2026-11-27): read `studio/BAD-VISUAL-VOCABULARY.md` before designing; never use an entry, not even modified. Only the editor adds entries (explicit "bad taste" verdicts), never an ordinary rejection.

**Image marks** (editor 2026-11-27, E-056): before using any image, zoom in and remove any artist signature, watermark, stock/licence name or credit stamp burnt into it (inpaint a `-clean` copy, keep the original); check the render again.
