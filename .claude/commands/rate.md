---
description: Studio — rate a reel; the learner writes the journal, updates PLAYBOOK evidence and promotes published reels to exemplars
argument-hint: <slug> "notes" [published|not-published]
---
Arguments: $ARGUMENTS. The first word is the slug. The quoted text is the editor's notes, kept verbatim. The last word is `published` or `not-published`; if it's missing, ask once ("Published? yes/no") and wait.

`studio/reels/<slug>/` must exist with an `audit/style.json`. If not, say "audit first: /critique <slug>" and stop.

Run the **learner** agent: "/rate <slug> — notes: «<notes>» — published: yes|no".

Show only its report line (journal ✓ · rating ✓ · PLAYBOOK ids changed · exemplar ✓|—) and, for each PLAYBOOK rule whose status changed, one line `<id>: <old> → <new> (<reason>)`. Add the tokens used. Then `npm run save -- "rate <slug>"`.
