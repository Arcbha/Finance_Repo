---
description: Start a new reel — scaffold the folder and show rotation history
argument-hint: <slug>
---
<!-- Port of .opencode/commands/new-reel.md — keep the two in step. -->
Role: read `.opencode/agents/director.md` once and act as that agent (ignore its `model`/`mode` frontmatter; "press Tab → builder" means: tell the user to run the next slash command here).

Run `npm run new -- $1` and show me its rotation table as printed. Then ask me, in one line, for the article link (or screenshot(s)) and the feature image (into reels/$1/assets/) and run /script $1.
