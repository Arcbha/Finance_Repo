---
description: Studio poster — a 4:5 poster-art post (or a carousel cover) by the poster-artist: taste from references, one new move per poster, two-source data, rendered + audited, preview in RM Inbox.
argument-hint: <slug> [replicate] [notes]
---
**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Poster **$1**. Never spends credits.

1. **Brief.** `news/inbox/$1/meta.json` with `"kind": "poster"` (RM Inbox → Poster), or the chat: subject, headline, data, references, mode.
   From chat, write that meta.json yourself first (images the editor attached → `news/inbox/$1/01.jpg …`). Missing subject or
   headline → ask once, in one line.
2. **References.** Learn mode, images in `news/inbox/$1/` that aren't cards yet: copy them to `references/inbox/$1-ref/01.jpg …`,
   write `references/inbox/$1-ref.json` = `{"note": "<what the editor liked>", "tags": ["poster"], "learn_for": "poster"}`,
   run `python3 engine/ingest.py references/inbox/$1-ref/`, then the **studier** on that card before the poster-artist starts.
   Replicate mode: copy the image to `studio/posters/$1/reference.<ext>` (`referenceImage`); no study needed.
3. **Phase A:** run the **poster-artist**: "poster $1" (or "poster $1 replicate") + the brief + `$2…` notes → facts, taste, three
   concepts, the chosen one and a colour brief. **Colour:** run the **colorist** "choose studio/posters/$1" with that brief (iron gate:
   an editor palette in hexes goes in verbatim). **Phase B:** resume the same poster-artist (SendMessage) with "build $1".
4. Check its audit line: `python3 engine/poster.py render $1` must exit 0. Look at `studio/posters/$1/poster.jpg` (and compare.jpg)
   yourself; anything visibly off → one more loop with the agent (max 2 from here).
5. **Report** (phone-readable, nothing else): the image path, mode · new move · audit verdict, "RM Inbox → Studio → Carousels → Share / Save",
   and "rate it: /rate $1 \"notes\" published|not-published". Then `npm run save -- "poster: $1"`, PR from the working branch and merge
   it into `main` yourself (standing instruction).
