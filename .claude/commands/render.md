---
description: Render the final MP4 and build the QA pack
argument-hint: <slug>
---
<!-- Port of .opencode/commands/render.md — keep the two in step. -->
Role: read `.opencode/agents/builder.md` once and act as that agent (ignore its `model`/`mode` frontmatter; "press Tab → builder" means: tell the user to run the next slash command here).

Run `npm run render -- $1` then `npm run qa -- $1`. Report the QA line only. Then say: /audit $1.
