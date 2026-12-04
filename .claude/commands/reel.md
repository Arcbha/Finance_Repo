---
description: Studio reel — news/inbox/<slug> → script (automatic checks, no approval stop) → visual preview on free estimated timings → audit + critic. Voice comes later with "/reel <slug> voice".
argument-hint: <slug> [full|voice]
---
**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Studio reel **$1** (HTML engine; spec `golden/MOTION-SYSTEM.md`). You orchestrate: you run the agents and engine commands, and show the editor only what the gates need. Never write the script, the shot list or the critique yourself.

Folder: `studio/reels/$1/`. Input: `news/inbox/$1/` (screenshots and/or a link's `article.md`, + `meta.json`). If it is missing and no link was given, say so in one line and stop.

**Story by link (editor 2026-11-25):** if any argument (or the editor's message) is a link `http…`, run `python3 engine/article.py <url> --kind reel [--slug $1 when $1 is a slug]` first — it reads the story into `news/inbox/<slug>/article.md` + `meta.json`; its last printed line is the slug, use it as $1 from here on. `PARTIAL` or `✗` → ask the editor once for screenshots of the rest. Every `news/inbox/$1/article*.md` is input (screenshots and links mix). Never name or show the source (T36).

**Job ledger — survives usage limits (editor 2026-11-25; `studio/jobs/README.md`):** at the start `python3 engine/jobs.py start $1 "/reel $1 <mode>" --pipeline reel` (if this chat stops — usage limit, closed tab — the job continues on GitHub by itself after 60 min without a checkpoint: `jobs.py autoqueue` → build-now `continue`; so checkpoint every stage and `jobs.py block` before any question to the editor); after every stage `python3 engine/jobs.py stage $1 <stage> --next "<the next step, one line>"` (it commits + pushes); a long render: `python3 engine/jobs.py beat $1` about every 20 min; before any step that needs the editor (paid credits, sign-off) in a run nobody is watching: `python3 engine/jobs.py block $1 "<the question>"`; at the report `python3 engine/jobs.py done $1`.

Two modes. **Visual** (default) never spends credits. **Voice** (`$2` = `voice`) runs later, once the visuals are signed off.

## Section-first (editor, 2026-11-10: "Now we will work on the opening visual hook and the second frames that will come after it … Don't render the whole videos.")
The visual mode builds and reviews the reel **section by section**. The first review covers SECTIONS 1–3 (editor 2026-11-11; studio/SECTIONS.md): S1 the HOOK (0–~3 s, its own design language), S2 the EXPLAINER from THE TURN (2.5–4.5 s) to ~10–12 s in a SECOND, different-but-related design language (T47, FIRM), S3 the INDUSTRY SET PIECE (~10–12 → ~18–22 s, a SpaceX-level bespoke animation where the data becomes the industry's own object). The storyteller marks the rows and estimated end times of all three in notes.md; render with `--until <S3 end>`. Only sections 1–3 are built to publish quality and rendered, with `render.py $1 final --allow-estimate --until <S3 end>`. Later sections follow only after the editor signs them off — `/reel $1 full` builds and renders the rest. The hook must reach the league of the hook references (PLAYBOOK hook rules, references/cards tagged `hook`), with a move set different from the previous reel's hook.

**Animated reel cover.** Put all cover text on a fixed overlay and animate only the character or artwork. Scrub the exported cover before delivery to verify the text stays fixed and readable throughout (`studio/COVER-PLAYBOOK.md` §1d).

## Visual mode — work out the stage from the files, then continue

| State on disk | Stage |
|---|---|
| no `script.md` | A |
| `script.md` has `Status: draft` | B |
| `Status: approved`, no `timings.json` (or script newer than it) | B |
| estimated timings, no `shotlist.json` | C |
| `shotlist.json`, no `renders/$1.mp4` (or shotlist newer than it) | D |
| render exists, fewer than 2 `audit/critic-*.md` and the last verdict isn't PASS/ESCALATE | E |
| otherwise | F |

**A — story.** `mkdir -p studio/reels/$1`. Run the **storyteller** agent: "Phase A for $1" (facts, two-source data, script by `.claude/skills/reel-script/SKILL.md`). The game is made on the script.

**No approval stop.** The editor doesn't approve scripts; the checks in B do. The script is shown with the preview in F.

**A2 — pop culture (editor 2026-11-28, studio/POPCULTURE.md).** Run the **pop-wit** agent "pick $1 reel" → `studio/reels/$1/popculture.json`. A cue → the storyteller folds its line into the hook/rehook ("apply popculture.json to the script for $1") and its `visual` goes to the hook-director's brief; `null` → nothing changes. After the final render: `python3 engine/popculture.py settle $1`.

**B — free timings + script check.** `npm run vo -- $1 --studio --estimate` (no API call, no credits), then `python3 engine/script_check.py $1`.
- ✓ → set `Status: approved` → C.
- ✗ → send the failure lines verbatim to the **storyteller** ("fix the script for $1: …"), re-run B. At most 2 fixes. If it still fails, stop and show the editor the failures (the only time the run stops before the preview).
- Assets: if `engine/assets.py` reported failures in A, re-run it here. Wikimedia rate limits clear in minutes. If a failure persists after one retry, stop and name it (never substitute).

**C0 — library check.** `python3 engine/reference_audit.py`. If it fails, run `/study` first (it fixes every stuck reference) — a reel never builds while references the editor sent are still unlearned.

**C — film style, colour, then the three section directors (studio/SECTIONS.md, T48).** First choose the film style yourself by `.claude/skills/film-style/SKILL.md`: `python3 engine/film_style.py suggest $1`, look at the top 3 + wildcard, `pick $1 <style|none> --section S2|S3 --why …`, and write the `## Film style` adaptation brief in notes.md (a style resting in rotation is refused; only the editor can `--force`). Then run the **colorist** agent (it reads `film-style.json` so the style section's palette follows the style's logic while carrying the reel's thread): "choose $1" (hook palette + `explainer` block → `color.md`, `color.json`). Then the **director** agent: "Phase B (visual) for $1 — assets.json + fetch and a compiling stand-in shot list only". Then, in order (they share shotlist.json, so never in parallel): the **hook-director** ("S1 for $1" — opener, hook shot, hook_check + hook_novelty --stills), the **explainer-director** ("S2 for $1" — the turn and the explainer, turn_check --plan), the **setpiece-director** ("S3 for $1" — the industry set piece, setpiece_check --plan). Each must end with a ✓ from `python3 engine/compile.py $1`. Script problems the critic finds go to the **storyteller**, visual ones to the director.

**Versions (editor asks for N versions of a section):** one folder per version (`<slug>-a`, `-b`, …); the colorist and a director per version; each version gets a DIFFERENT design language (studio/HOOKS.md §0) and, where a section uses one, a different film style and category (film_style.py refuses sibling repeats), display face, hero carrier and its own on-screen words; `hook_check` fails shared languages; run `python3 engine/hook_novelty.py --pair` on every pair of stills before rendering (siblings must be < 0.50). Never split versions only by moves and palette.

**D — build.** Run the **builder** agent: "build $1 (visual preview, section 1 until <end> s)". It runs stills → `render.py $1 final --allow-estimate --until <end>` (section 1 only; the full render only in `full` mode) → `hook_check` (declared moves: no reference motif, no move FAMILY any registered hook used) + **`python3 engine/hook_novelty.py $1 --stills` BEFORE the section render** (graded stills; FAIL → back to the director, no render spent) and **`python3 engine/hook_novelty.py $1`** after it (the picture: colour, layout, rhythm and a leading-dot detector vs every registered hook and hook reference; FAIL → the hook is a repeat: send it back to the director with the report before the editor sees it — never show the editor a hook that fails novelty) + **`python3 engine/learning_check.py $1`** (design language declared, colour tokens wired and cited, reference cards and rules cited, curves from the easing library) + **`python3 engine/film_style.py check $1`** (a film-style decision exists and the style/category is out of rotation; FAIL → re-pick by the film-style skill) + **`python3 engine/ledger.py check $1`** (every agent's choices vs its own audit trail in studio/ledger/ — anything back inside its cooldown goes back to that agent) + **`python3 engine/setpiece_check.py $1 --plan` before and `python3 engine/setpiece_check.py $1` after the render** (S3: declared, bespoke reel-local shot, after the explainer, ≥ 3 s, driven by the story's data, not a library repeat) + **`python3 engine/turn_check.py $1 --plan` BEFORE the section render and `python3 engine/turn_check.py $1` after it** (T47: explainer declared in a second language, turn at 2.5–4.5 s, hook↔explainer picture similarity ≤ 0.45, the colour thread visible; FAIL → back to the director, never shown to the editor) + the pacing and transition checks on the section. The full style audit needs the full render, so it runs in `full` mode. Every frame is stamped PREVIEW · ESTIMATED TIMING.

**E — critique loop (max 2).** Run four judges in parallel (one message): the **critic** ("critique $1, loop <n>"), the **pacer** ("check $1, loop <n>"), the **transitioner** ("check $1, loop <n>") and the **colorist** ("check $1, loop <n>").
- All three PASS → F.
- Any FIX → merge their fix lines (critic ≤ 5, pacer ≤ 3, transitioner ≤ 3, colorist ≤ 3; drop a pacer/transitioner fix that contradicts a critic fix on the same shot and note it), run the **builder** once with all of them verbatim, then loop once more. `SHOT:` lines go to the director, `SCRIPT:` to the storyteller.
- ESCALATE, or loop 2 still FIX → F, with the issues listed.
- `ENGINE:` lines never go to the builder.

**F — report.**
Before the report: `python3 engine/preview.py $1` so RM Inbox → Studio plays the final cut with its audit and critic verdicts,
then `python3 engine/tokens.py` (token ledger → studio/TOKENS.md) and put this reel's weighted total in the report.
```
$1 · visual preview (estimated timing) · <duration>s · render <s>s · audit PASS|FAIL · critic <verdict> · pacing <verdict> · transitions <verdict> after <n> loop(s)
script: <the narration block> · angle / visual idea / signature moment (3 lines from notes.md)
decisions taken without you: <the director's open questions and what was assumed, one line each>
preview: studio/reels/$1/renders/$1.mp4
open issues: … (or none)
tokens: storyteller <k> · director <k> · builder <k> · critic <k> · pacer <k> · transitioner <k> · total <k>
```
Send the preview if this client can, otherwise give the path. Write the token counts to `build/run.json` (`{"visual": {"tokens": {...}, "date": …}}`). Then `npm run save -- "reel $1: visual preview"`. Last line: `Visuals OK? Voice later: /reel $1 voice · or rate the visuals: /rate $1 "notes" not-published`.

**Section 1 accepted by the editor** → `python3 engine/ledger.py record $1` (every agent's trail, the film style included — it then rests 12 reels, its category 3) and `python3 engine/hook_novelty.py $1 --register` (adds the hook's moves + fingerprint to studio/hook-registry.json so no later reel can repeat it). A hook the editor rejects is registered too, as `<slug>__<name>-rejected`, so it can't come back under a new name. Then add each section's row to its library — the hook to `studio/HOOKS.md` §6, the explainer to `studio/EXPLAINER.md`, the set piece to `studio/SETPIECES.md` (rejected ones too, marked rejected with the editor's words).

## Voice mode — `/reel $1 voice` (only after the visuals are signed off)
1. **Ask once.** "Paid ElevenLabs take for $1: ≈<chars> characters (alias right-hand sides counted). Go?" Wait. This is the only credit question; don't ask again in this run.
2. Set `Status: locked`, run `npm run vo -- $1 --studio`. On an error, give it in one line plus the fallback link from AGENTS.md → Audio, and stop.
3. Run the **director** agent: "Phase B (voice) for $1". It re-anchors on the real take, cuts weak lines with voiceCut, and must get a ✓ from `python3 engine/compile.py $1 --final`.
4. Run the **builder** agent: "build $1 (final)". This is a normal final render with no stamp, then the style audit.
5. Judge loop as in E — critic, pacer and transitioner — with files `audit/critic-voice-<n>.md`, `audit/pacing-voice-<n>.md`, `audit/transitions-voice-<n>.md` (max 2). This is the publish gate: word sync is judged now, on the real take. **Ready to publish only when all three PASS**; otherwise the report says NOT READY and lists what's left.
6. Report as in F, with `voice` in place of `visual preview`. Save with `npm run save -- "reel $1: voiced"`. Last line: `Rate it: /rate $1 "notes" published|not-published`.
