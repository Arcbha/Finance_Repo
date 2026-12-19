# Pop-culture shelf — rules (editor 2026-11-28)

> "Essentially like artwork inspires an agent, this agent will pick up cues from my inputs and use them with craft, humour,
> wit in capital-market news … I don't want it specifically tagged to any of the four contents, but in general whenever the
> agent feels fit to use OR not to use. The rule: it should be witty OR humorous OR crafty; if it can't be done then no stress."
> "Koffee with Karan was just one reference — it could be a movie in trend, a news in trend, a controversy, anything going hot
> on social media."

## The shelf
- The editor adds cues in **RM Inbox → Artwork → Pop culture** (name + note + optional pictures), or from the chat:
  `python3 engine/popculture.py add "<name>" --note "…" [--image f]`. Files: `studio/popculture/<id>/cue.json` + pictures.
- A cue is anything hot: a show, a film in trend, a trending news moment, a controversy, a viral reel/meme moment, a match.
- **No cue saved, or none that fits → the post is made the usual way.** The shelf is an option, never a requirement.

## Who and when
- The **pop-wit** agent decides, for every post (pre/post-market, deep dives, any carousel, poster, reel, caption) — no post
  type is tagged to it. It runs after the story/picks are settled and before the cover and copy are written.
- `python3 engine/popculture.py offer` lists what may be used today. A cue is **ready** unless archived, reserved by another
  post being built, or **cooling down** (default 14 days after it was used — `studio/popculture/config.json`). After the
  cooldown it comes back, and must come back with a **fresh angle** (`past_angles` shows the old ones).
- At most one cue per post.

## The bar (the only rule for using one)
Use a cue only if the result is **witty, or humorous, or crafty** — and the market story stays the hero. Ask:
1. Does the cue make the news *land faster* or *stick longer* for an Indian retail investor? A reader who doesn't know the cue
   must still get the news.
2. Is the link earned by the story (a real parallel: a twist, a reveal, a rivalry, a "who did this", a cold open), not pasted on?
3. Would the editor smile, not cringe? Forced puns, stale trends and explaining-the-joke fail.
Any "no" → no cue, no stress. Write why in one line.

## How it may show (pick what is best for the post)
- **Words:** a headline, kicker, slide line, rehook, caption or reel hook in the cue's grammar ("What happened to your
  portfolio while you were on the couch").
- **Visual props / world:** the cue's objects and setting as *minimal* inspiration for the cover, slide-3 art or a slide —
  the couch, the coffee mug, the hamper, a rapid-fire card, a film's poster grammar, a trophy. Drawn in the house style.
- **The person:** props and lines, a code-drawn caricature (obvious artwork, COVER-PLAYBOOK §7c), or a real photo of the
  person (any web source, URL in notes) — whichever is the best creative choice for the post.
- Editor pictures in the cue are inspiration for the treatment (like the artwork shelf), never pasted as-is unless that is
  the best choice (COVER-PLAYBOOK §7d); signatures/watermarks removed (AGENTS.md).

## Never
- **No meme formats from the agent** — wit only; memes stay the editor's, added by hand (editor 2026-11-26, confirmed 2026-11-28).
- Never put words in a real person's mouth or show them doing something they didn't (no fake quotes, no fake endorsement of a
  stock); a caricature or photo carries *our* line as a caption/label, clearly ours.
- Never punch down: no jokes on tragedies, deaths, accidents, victims, religion, caste, communities or bodies; no taking a side
  in a political fight; a controversy is used for its *shape* (the twist, the drama), never to mock the people hurt by it.
- Never let the joke bend a fact, a figure or SEBI-safety (no buy/sell call wrapped in a joke).
- Colour still comes from the colorist; type and spacing rules still apply; no third-party brand logo on the end card.

## The record
- Post folder `popculture.json` (studio/carousels|posters|reels/<slug>/): `{"cue": "<id>" | null, "why": "…", "how": "…"}` —
  written by pop-wit every time (null = considered, not used).
- `popculture.py use <id> <slug> --how …` reserves it; the render with audit PASS settles it to **used** (carousel.py,
  poster.py; reels at /render). If the build drops the cue, set `"cue": null` and run `popculture.py drop <slug>`.
- RM Inbox shows each cue as Ready · In progress · Used <date> (back on <date>) · Archived.
