# Voice shelf (editor 2026-12-08)

> "Newspapers' front pages for the last 20 days plus Instagram pages … use them as a model … I fear it will cage the thinking to
> those words … add or replace monthly."

The shelf teaches the writers **how** good desks write (headline grammar, figure framing, explaining, hierarchy), never **what**
they wrote. Principles in, phrases out.

## Contract (RM Inbox → Saved → Voice writes it)

```
studio/voice/inbox/<id>/meta.json   {id, kind: "newspaper"|"instagram", name, note, date: "YYYY-MM-DD" (the page's date),
                                     images: ["01.jpg", …], added (IST ISO), by: "rm-inbox", pinned: false, archived: false,
                                     status: "new"|"studied", studied?, rotated?}
studio/voice/inbox/<id>/01.jpg …    the screenshots, compressed by the page
```
`id` = `<IST stamp>-<slug of name>`. The page writes new uploads and flips `pinned` / `archived`; it deletes an upload only when it
was never studied. The engine owns `status`, `studied`, `rotated`.

## Flow

1. Upload → the hourly scheduler (`schedule.py github-queue`) queues a build-now `study` run naming the voice shelf.
2. The **voice-coach** (`.claude/agents/voice-coach.md`): `engine/voice.py ocr` → one principle card per upload
   (`studio/voice/cards/<id>.md`) → `voice.py mark` → `studio/VOICE.md` (≤ 60 lines) → `voice.py synth-check`.
3. Writers (storyteller, desk-editor, /carousel, /premarket, /postmarket, /deepdive, poster-artist for cover lines) read
   `studio/VOICE.md` before writing copy. They never open the pages, cards' sources or `studio/voice/text/`.
4. **Copy guard** — gate "Voice not copied" (carousel.py): a run of 4 words with ≥ 2 content words, or any 6 words, shared with any
   uploaded page (rotated-out ones included) fails the post. `python3 engine/voice.py check <slug>` runs it by hand.
5. **Monthly rotation** — an upload older than 35 days (by its page date) rotates out of VOICE.md unless pinned
   (`voice.py rotate`, run at every study; the scheduler queues a study when one is due). Its text stays in the guard.

Empty shelf: nothing changes; the gate passes.

## The editor's own headlines (editor 2026-12-09)

> "a manual headline saving mechanism … where I can [save] my own headlines and it can consider that also as an inventory for
> choosing when its applicable/contextual"

RM Inbox → Saved → Voice → **My headline** writes `studio/voice/headlines.json`:
```
{"headlines": [{id: "<IST stamp>-<slug>", text, note, added (IST ISO), by: "rm-inbox", used: [{slug, at}]}]}
```
The page appends and deletes entries (re-reading the file at the head); the engine owns `used`.
- `python3 engine/voice.py headlines [--slug S]` — the inventory, free ones first; the storyteller / planner's copy brief reads it.
- A writer uses one only when it fits the story, as it is or bent to it. These are our words: the copy guard never checks them.
- carousel.py records every saved headline a post carries (`voice.py settle`); a used headline rests 30 days, then may return.
- The voice-coach counts their moves double in VOICE.md (scroll-stopping section first).

The copy guard reads any upload not yet studied before it judges a post (`voice.py unread` → OCR); a page it cannot read fails
the gate, so nothing lands on a slide before the pages are in the guard.

