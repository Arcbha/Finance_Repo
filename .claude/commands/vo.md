---
description: Generate the ONE continuous VO take + timings + captions (spends ElevenLabs credits)
argument-hint: <slug> [--estimate]
---
<!-- Port of .opencode/commands/vo.md — keep the two in step. -->
Role: read `.opencode/agents/builder.md` once and act as that agent (ignore its `model`/`mode` frontmatter; "press Tab → builder" means: tell the user to run the next slash command here).

Credits: unless `$2` is `--estimate`, this spends ElevenLabs characters (≈ the script's length). State the narration character count and wait for the user's OK before running it.

Run `npm run vo -- $1 $2` and show me the beat table it prints, plus any ⚠ lines. Nothing else.
If it fails, give the exact error in one line and the fallback links from AGENTS.md → Audio.
Then say: next is /storyboard $1 (director).
