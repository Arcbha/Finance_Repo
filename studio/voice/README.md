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
