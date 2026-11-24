---
description: Studio — rate a reel; the learner writes the journal, updates PLAYBOOK evidence and promotes published reels to exemplars
argument-hint: <slug> "notes" [published|not-published]
---
**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Arguments: $ARGUMENTS. The first word is the slug. The quoted text is the editor's notes, kept verbatim. The last word is `published` or `not-published`; if it's missing, ask once ("Published? yes/no") and wait.

**Poster** (`studio/posters/<slug>/poster.json` exists): ask for a score 1–5 if the notes don't give one, run
`python3 engine/poster.py rate <slug> <score> published|not-published`, then the **learner**: "/rate poster <slug> — score n — notes: «<notes>» —
published: yes|no". Show its report line and `python3 engine/poster.py curve | tail -4`, save, done (skip the reel steps below).

`studio/reels/<slug>/` must exist with an `audit/style.json`. If not, say "audit first: /critique <slug>" and stop.

If published but `studio/reels/<slug>/build/timeline.json` says `"timingsSource": "estimate"`, stop: "This is a visual preview. Voice it first: /reel <slug> voice". Rating the visuals as not-published is fine.

Run the **learner** agent: "/rate <slug> — notes: «<notes>» — published: yes|no".

Show only its report line (journal ✓ · rating ✓ · PLAYBOOK ids changed · exemplar ✓|—) and, for each PLAYBOOK rule whose status changed, one line `<id>: <old> → <new> (<reason>)`. Add the tokens used. Then `npm run save -- "rate <slug>"`.
