---
description: Studio — rate a reel; the learner writes the journal, updates PLAYBOOK evidence and promotes published reels to exemplars
argument-hint: <slug> "notes" [published|not-published]
---
**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Arguments: $ARGUMENTS. The first word is the slug. The quoted text is the editor's notes, kept verbatim. The last word is `published` or `not-published`; if it's missing, ask once ("Published? yes/no") and wait.

**One-tap ratings from RM Inbox (editor 2026-12-01: "create easy ui for me to rate things").** The note starts with the verdict
`loved`, `fine` or `wrong`, then ` — <why>` (optional, verbatim). Never ask anything back (no published question: treat it as
unknown, published-only steps are skipped). Map it: poster score loved 5 · fine 3 · wrong 1; colour verdict = the same word unless
the why talks about something else. Then:
- **loved** → prepend one entry to `studio/LOVED.md` (post · what it did, in your words, specific: the character, the idea, the
  medium, what beat the reference · the editor's why verbatim), keep the newest 12; the learner promotes it to an exemplar.
- **fine** → the learner's journal line only.
- **wrong** → the learner's journal + PLAYBOOK evidence; only when the why calls a look bad taste, add it to
  `studio/BAD-VISUAL-VOCABULARY.md`; when it names a missing floor (unreadable, wrong fact, off the art's language) add the check
  to the floor (`studio/gates.json` moves a taste gate to the floor by deleting it from the taste list).
Report one line: `<slug> · <verdict> · LOVED ✓|— · learner ✓`.

**Colour verdict — every post: reel, carousel, poster (editor 2026-11-29: the colorist learns from the editor's ratings).** Find the post
folder with a `color.json` (`studio/carousels/<slug>`, `studio/posters/<slug>`, `studio/reels/<slug>` or `reels/<slug>`). Read the colour
verdict from the notes: a `colour:` / `color:` line, or plain colour words ("love the colours", "palette is dull", "bad shade") →
`loved` | `fine` | `wrong`, with the editor's words verbatim. **Never ask the editor for it** (editor 2026-11-29: "No, do the colour
picking yourself"): judge it from the notes; notes silent on colour → published = `fine` (note "published, no colour comment"),
not-published = no colour verdict. Then `python3 engine/palette_seeds.py shelf add <post dir> --verdict <v> --note "<the editor's words>"` — a `wrong` is
**scoped to that artwork** by default (editor 2026-12-01: "the palette I had said no via app earlier was for that artwork and not in general — it can be used in certain other way"): add `--scope global` only when the editor's words fault
the colour itself ("its violet blue was v bad"); a one-tap "wrong" with no colour words blocks that palette on that artwork only — and pass
`colour: <v> — «<words>»` to the learner with the rest. A **carousel** (no poster.json, no studio/reels folder): run the learner with
"/rate colour <slug> — colour: <v> — «<words>» — published: yes|no" (only when there is a colour verdict), show its line, save, done.

**Poster** (`studio/posters/<slug>/poster.json` exists): ask for a score 1–5 if the notes don't give one, run
`python3 engine/poster.py rate <slug> <score> published|not-published`, then the **learner**: "/rate poster <slug> — score n — notes: «<notes>» — [colour: <v> — «<words>» —]
published: yes|no". Show its report line and `python3 engine/poster.py curve | tail -4`, save, done (skip the reel steps below).

`studio/reels/<slug>/` must exist with an `audit/style.json`. If not, say "audit first: /critique <slug>" and stop.

If published but `studio/reels/<slug>/build/timeline.json` says `"timingsSource": "estimate"`, stop: "This is a visual preview. Voice it first: /reel <slug> voice". Rating the visuals as not-published is fine.

Run the **learner** agent: "/rate <slug> — notes: «<notes>» — [colour: <v> — «<words>» —] published: yes|no".

Show only its report line (journal ✓ · rating ✓ · PLAYBOOK ids changed · colour ✓|— · exemplar ✓|—) and, for each PLAYBOOK rule whose status changed, one line `<id>: <old> → <new> (<reason>)`. Add the tokens used. Then `npm run save -- "rate <slug>"`.

**Repetition verdicts (editor 2026-11-30, E-078):** when the editor's notes call something repeated or "again" (a shape, a layout,
an effect, a world), run `python3 engine/sameness.py flag "<the element in plain words>" --note "<the editor's words>"` for each:
it rests for the next 10 posts whatever the counts say, and the engine maps future rewordings of it to the same element.
