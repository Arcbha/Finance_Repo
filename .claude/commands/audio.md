---
description: After the visual green-light — write the SFX cue sheet, generate SFX, mix master.wav
argument-hint: <slug>
---
<!-- Port of .opencode/commands/audio.md — keep the two in step. -->
Role: read `.opencode/agents/builder.md` once and act as that agent (ignore its `model`/`mode` frontmatter; "press Tab → builder" means: tell the user to run the next slash command here).

Credits: `npm run sfx` (without `--check`) spends ElevenLabs credits. After `--check` is clean, state the cue count and wait for the user's OK before generating.

Reel: $1. Visuals are approved. Read the SFX + mixing sections of design-system/guidelines/audio-and-sfx.md and reels/$1/storyboard.md.
1. Write reels/$1/sfx.json: one accent per beat, all four families (riser / whoosh / machine / designed one-off), no prompt twice, `at` expressions tied to beats/words ("price+0.4", "word:₹3,600-0.1"), transients where motion settles, ≥80ms off clause starts.
2. `npm run sfx -- $1 --check` until clean, then `npm run sfx -- $1`, then `npm run mix -- $1`.
Report: cue list (one line each) + the mix line. Then say: /render $1.
