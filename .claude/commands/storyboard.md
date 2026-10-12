---
description: Director writes storyboard.md from the measured timings
argument-hint: <slug>
---
<!-- Port of .opencode/commands/storyboard.md — keep the two in step. -->
Role: read `.opencode/agents/director.md` once and act as that agent (ignore its `model`/`mode` frontmatter; "press Tab → builder" means: tell the user to run the next slash command here).

Reel: $1. Read reels/$1/timings.json (beats + clauses only), script.md, and the Storyboard read-list in AGENTS.md.
Write reels/$1/storyboard.md: first line after the title `Timings: <scriptHash from timings.json>`, then one row per beat with In/Dur from timings, what's on screen, the Motion column naming PRIMARY + AMBIENT motion landed on specific spoken words, and the Breather (≤1.5s). Also fill the "Frames — motion audit" table in notes.md.
Show me the table only. Then say: /build $1.
