---
description: Studio poster — a 4:5 poster-art post (or a carousel cover) by the poster-artist: taste from references, one new move per poster, two-source data, rendered + audited, preview in RM Inbox.
argument-hint: <slug> [replicate] [notes]
---
**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Poster **$1**. Never spends credits.

**Story by link (editor 2026-11-25):** if any argument (or the editor's message) is a link `http…`, run `python3 engine/article.py <url> --kind poster [--slug $1 when $1 is a slug]` first — it reads the story into `news/inbox/<slug>/article.md` + `meta.json`; its last printed line is the slug, use it as $1 from here on. `PARTIAL` or `✗` → ask the editor once for screenshots of the rest. Every `news/inbox/$1/article*.md` is input (screenshots and links mix). Never name or show the source (T36).

**Job ledger — survives usage limits (editor 2026-11-25; `studio/jobs/README.md`):** at the start `python3 engine/jobs.py start $1 "/poster $1" --pipeline poster` (if this chat stops — usage limit, closed tab — the job continues on GitHub by itself after 60 min without a checkpoint: `jobs.py autoqueue` → build-now `continue`; so checkpoint every stage and `jobs.py block` before any question to the editor); after every stage `python3 engine/jobs.py stage $1 <stage> --next "<the next step, one line>"` (it commits + pushes); a long render: `python3 engine/jobs.py beat $1` about every 20 min; before any step that needs the editor (paid credits, sign-off) in a run nobody is watching: `python3 engine/jobs.py block $1 "<the question>"`; at the report `python3 engine/jobs.py done $1`.

1. **Brief.** `news/inbox/$1/meta.json` with `"kind": "poster"` (RM Inbox → Poster), or the chat: subject, headline, data, references, mode.
   From chat, write that meta.json yourself first (images the editor attached → `news/inbox/$1/01.jpg …`). Missing subject or
   headline → ask once, in one line.
2. **References.** Learn mode, images in `news/inbox/$1/` that aren't cards yet: copy them to `references/inbox/$1-ref/01.jpg …`,
   write `references/inbox/$1-ref.json` = `{"note": "<what the editor liked>", "tags": ["poster"], "learn_for": "poster"}`,
   run `python3 engine/ingest.py references/inbox/$1-ref/`, then the **studier** on that card before the poster-artist starts.
   Replicate mode: copy the image to `studio/posters/$1/reference.<ext>` (`referenceImage`); no study needed.
2b. **Pop culture (editor 2026-11-28, studio/POPCULTURE.md):** run the **pop-wit** agent "pick $1 poster" → `studio/posters/$1/popculture.json`; a cue is part of the poster-artist's brief (line + visual as minimal inspiration), `null` → the usual poster. poster.py settles it on a PASS render.
3. **Phase A:** run the **poster-artist**: "poster $1" (or "poster $1 replicate") + the brief + `$2…` notes → facts, taste, three
   cover options (same art · new palette · wild, COVER-PLAYBOOK §11), the studio's pick and a colour brief. **Colour:** run the **colorist**
   "choose studio/posters/$1" with that brief AND a second palette for option b (`color.json` "options".b) (iron gate:
   an editor palette in hexes goes in verbatim). A chat run stops after `poster.py concepts` for the editor's pick (`jobs.py block`). **Phase B:** resume the same poster-artist (SendMessage) with "build $1".
4. Check its audit line: `python3 engine/poster.py render $1` must exit 0. Look at `studio/posters/$1/poster.jpg` (and compare.jpg)
   yourself; anything visibly off → one more loop with the agent (max 2 from here).
5. **Report** (phone-readable, nothing else): the image path, mode · new move · audit verdict, "RM Inbox → Studio → Carousels → Share / Save",
   and "rate it: /rate $1 \"notes\" published|not-published". Then `npm run save -- "poster: $1"`, PR from the working branch and merge
   it into `main` yourself (standing instruction).
