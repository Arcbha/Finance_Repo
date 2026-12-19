# Production protocol — news reel in 2 sessions

Operating contract for building a Rupee Mechanics news reel. Read this file
first; it tells you what else to open and what to skip.

## Read protocol — token discipline

The design system is large. Reading it all burns the budget before any pixel
exists. Rules:

- **Never echo, quote or summarise a `.md` file back into chat.** Read it,
  apply it, say nothing about it. No "here's what the guide says".
- **Grep, don't read.** For a specific value, `grep` the token name. Only open
  a whole `.md` when you are about to execute that phase.
- **Read once per session.** Never re-open a file you already read this session.
- **Skip the specimen cards.** `guidelines/*.card.html` are for the human's
  Design System tab, not for you. The values live in `tokens/*.css`.
- **Skip `readme.md` prose** unless you need brand voice or a section you
  can't find elsewhere. `styles.css` + `tokens/` is the fast path to values.

Per-phase read list — open **only** these:

| Phase | Open |
| --- | --- |
| "Audit before publish" | `guidelines/audit-before-publish.md` — run every gate, report as tickmarks, do nothing else |
| BEFORE ANYTHING | `guidelines/error-log.md` — failures already made once; repeating one is a regression |
| Assets | `guidelines/visual-assets.md` |
| Any export / download | `guidelines/export-parity.md` — the download must equal the preview; no shorthand+variable, no conditional CSS, animations need a static phase |
| Any reel work | `guidelines/pipeline-order.md`, `guidelines/motion-continuity.md` |
| V1 visuals | `tokens/colors.css`, `tokens/backgrounds.css`, `tokens/contrast.css`, `guidelines/text-contrast.md`, `tokens/safe-zone.css`, `guidelines/canvas-backgrounds.md`, `guidelines/price-action-beat.md`, existing scenes `.jsx` |
| V2 audio | `guidelines/audio-and-sfx.md`, `guidelines/audio-render-master-wav.md` |
| V2 captions | `tokens/captions.css` |

Type, in one line so you never need to open the type files: **Satoshi** for
display headlines, hero numerals and data labels (`--font-display`,
`--font-label`); **Inter** for body copy and burned-in captions (`--font-body`,
`--caption-font`). No mono family exists in this system.

## Reply protocol

Crisp. One line per point. No preamble, no recap of what you just did, no
explanation of the workflow back to the user. Ask a follow-up only when the
answer changes the build — otherwise decide and note the choice in one clause.
Never restate the brief.

## Input contract

The user supplies, per reel:
1. **Screenshot(s) of a news article** — the source story.
2. **An image** to feature, rendered in the editorial **duotone** treatment.

From the screenshot, extract: company, ticker, the claim, dated events, figures.
Cross-check every price and date against the two fixed sources before drawing
(`guidelines/price-action-beat.md`). Do not put a figure on screen that the
screenshot alone asserts.

## The order of work — non-negotiable

**SCRIPT → VO → STORYBOARD → ANIMATION.** Never animate before the voice
exists; never storyboard before the script is locked. Full reasoning and the
invalidation rule in `guidelines/pipeline-order.md`.

**If the script changes after VO exists, everything downstream of it is
invalid.** Re-generate the VO line, fix the storyboard row's timings and motion
column, and re-derive that frame's animation — in the same turn, before
anything else. This is the single most common way a reel ends up with frames
sitting motionless.

**Every frame is in motion at every moment**, except the read-breather at its
tail — max **1.5s** after the last text or value resolves, so numbers can be
read. Ambient motion (background drift, grain) continues even then. Never
"static" in a storyboard motion column. See `guidelines/motion-continuity.md`.

## Phase 1 — V1, visuals only (session 1)

Deliver a silent, caption-less reel for visual approval.

Work in stages, in this order:

1. **Script** — `reels/<slug>/script.md`. Final words, `<break>` tags, beat
   boundaries. Lock it before continuing.
2. **VO** — generate it now (Phase 2 rules apply; it is cheap and it is what
   gives you real timings). Measure each line's duration.
3. **Storyboard** — `reels/<slug>/storyboard.md`, one row per frame with the
   Motion column filled. Format in `guidelines/pipeline-order.md`.
4. **Animation** — only now write the scene JSX, timings derived from the
   measured VO.

- 1080×1920, safe zone respected.
- **Mount `CaptionTrack` now, in Phase 1** — not at wrap. Pass `missing` until
  the cues are written; it renders a loud NO CAPTION TRACK marker so an
  uncaptioned reel is visibly broken rather than silently shippable. Captions
  are mandatory on every reel. E-008 in `guidelines/error-log.md`.
- **Background: `ReelCanvas` always.** Pick one canvas theme (white / paper /
  grey / black / ink / navy) and hold it across every beat, plus one geometric
  structure (grid / grid-fine / dot / iso / rings / column / hatch). Never a
  flat fill, never a blurry gradient. Check the last few reels' `notes.md` and
  rotate — no more than two consecutive reels on one canvas, and never the same
  canvas + pattern pair within five. Rules in `guidelines/canvas-backgrounds.md`.
- **Text colour is always a tier token**, never a hex: `--text-hero` (one per
  frame) / `--text-primary` / `--text-secondary` / `--text-tertiary`. Tiers are
  pre-checked against all six canvases via APCA Lc thresholds, so switching
  canvas can never break legibility. Text over any *changing* luminance
  (a hook flash, a colour wash, a duotone push, a growing chart fill) must be
  scrimmed, plated, tier-promoted or glowed — a tier only guarantees contrast
  against the canvas base. Rules in `guidelines/text-contrast.md`.
- **Never the `font` shorthand, never `background-clip: text`** — both break
  the export renderer. See E-001 and E-002 in `guidelines/error-log.md`.
- **Ticker tape**: carry one, with tickers relevant to *this* story (subject,
  group siblings, index, named counterparty) — never a generic Nifty crawl. Vary
  its `y` position per reel; a fixed pixel position across reels turns the
  channel into a template.
- **Bring a fresh idea to the background every reel.** The seven pattern tokens
  are a starting point, not the finished background — compose them: two cell
  sizes of the same grid layered (90px hairline over a 450px heavier rule),
  concentric quarter-arcs sweeping from a corner, a breathing ring pair, small
  crosshair ticks at intersections, a plotted-graph-paper read rather than
  wallpaper. Every reel should have one background move the last one didn't.
  Constraints hold: single hue from `--canvas-line`, 5–8% contrast, always
  drifting (20–40s cycle, whole-multiple offsets so the loop doesn't snap).
- **Alternate light and dark deliberately.** Do not let the channel drift into
  all-dark. Across any five reels ship at least two light canvases (white /
  paper / grey) and at least two dark (black / ink / navy), and never three
  consecutive reels on the same side. Light suits explainers and daylight
  feeds; dark suits breaking news and markets. Log the side in `notes.md`.
- Beats: hook → context → **price-action beat** (mandatory) → so-what → end card.
- Supplied image goes through `DuotoneImage` (`components/media/`). Never
  hand-roll the duotone filter stack.
- **Source real visual assets from the web — at least two per reel.** The CEO's
  photograph, the company's logo, the acquirer's mark, the product, the filing
  header. Search for them yourself and copy them into
  `reels/<slug>/assets/`; do not ask the user for an image before you have
  tried to find it, and do not hotlink. If a search genuinely fails, ask with a
  named list ("photo of <name>; <company> logo as SVG") and build the reel
  around a marked placeholder meanwhile. Photographs are duotoned and cropped
  tight; logos stay full-colour and small. Rules in
  `guidelines/visual-assets.md`. A reel of type-on-grid alone reads as a
  documentary title card and is not finished.
- No voice, no SFX, no music, no captions. Do not generate audio in this phase.
- Write the reel's provenance + narration draft into
  `reels/<slug>/notes.md` from `reels/_notes.template.md`.

Output: one HTML file, `reels/<slug>/index.html`. Then stop and ask for the
green-light in one line.

## Gate

Iterate visuals here as many rounds as needed. Cheap rounds — no audio exists
yet. Nothing below happens until the user says the visuals are approved.

## Phase 2 — audio generation (start of session 2)

### FIRST LINE OF YOUR REPLY — the flow links

The moment the user says **"render audio"**, **"generate audio"**, **"do the
VO"**, **"make the SFX"** or anything equivalent, the **first thing in your
reply** is the ElevenLabs flow links. Before any commentary, before generating
anything, before explaining anything:

```
VO:  https://elevenlabs.io/app/flows/Mftt0A7niGRs0rMlLm1L
SFX: https://elevenlabs.io/app/sound-effects
```

**This is not optional and it is not conditional.** Do not wait to finish
generating. Do not wait to see whether a tool works. Do not wait to be asked.
The user should never have to prompt for the link a second time — that has
happened repeatedly (E-012) and it is the single most repeated process failure
in this project.

**Why the link and not a project file:** the sandbox cannot pull a rendered mp3
back into the project. The flow page is the only download point that exists.
A promise of "individual download links to the generated files" is a promise
that cannot be kept — never make it.

Both halves get a link, up front, every time:

- **SFX** — generate the cues yourself where the tooling allows, *and still
  give the sound-effects link in the same message* so the user can pull the
  rendered files. Never make them ask.
- **VO** — the flow link, with the final script and voice settings pasted
  underneath, ready to run.

### Before you claim you can't

You very likely have ElevenLabs generation tools available. The failure mode to
avoid is asserting "I can't generate or download audio" and pushing the work
back to the user. Sequence:

1. **Search for the tools before concluding anything.** Look for speech /
   text-to-speech / sound-effects / voice-listing tools. Do not assume from
   memory that they are absent.
2. **List the voices** to resolve the house voice to a real voice ID rather
   than defaulting.
3. **Read the tool's own schema** for exact parameter names before spending
   credits, so settings actually apply instead of silently falling back.
4. **Generate.** One take per narration line, then the SFX cues.

If a capability genuinely isn't exposed (e.g. stability/style not settable on
the speech endpoint), generate anyway with what *is* exposed and state the gap
in one clause. Never let a partial limitation become a refusal.

**Observed failures to not repeat:**

- Claiming "I can't render speech" and asking the user to generate the
  voiceover themselves — twice in one build, after already having generated 13
  SFX cues in-project.
- Withholding the flow link until asked. The user had to prompt for it, and got
  it only on the second ask. Repeatedly. (E-012)

If the speech tool is not reachable after you have actually searched for it,
that changes nothing about the link — the link goes out first regardless of
whether generation succeeds.

### What to produce

Flow links first (above), then the material the user needs to run them:

1. The final narration script with `<break>` tags, ready to paste.
2. The fixed voice settings (Lucan Rook · Multilingual v2 · 1.09 / 35% / 20% /
   34% / boost on).
3. The SFX cue list — one line per cue: `beat · family · prompt · length`.
4. The exact filenames to save as, so the wrap step finds them:
   `vo-01.mp3`, `vo-02.mp3`, … and `sfx-01-<family>.mp3`, …

Then ask the user to download and re-upload. One line, no elaboration.

1. **Voiceover** — generate the **whole script as one continuous take**, then
   split it at the pauses into `vo-01.mp3`, `vo-02.mp3`, … Never one
   generation per line: it destroys the intonation arc and produces the
   stitched-paragraph sound. Vary `<break>` lengths as punctuation, butt-join
   on the breath with 15–30ms crossfades, normalise the voice as a whole, and
   run a continuous ambient bed under the reel. Measure each split's duration;
   those numbers are the animation's clock. See the continuity section of
   `guidelines/audio-and-sfx.md`.
2. **SFX** — every cue from the beat sheet, mixing all four families, no cue
   twice. Files `sfx-01-<family>.mp3`, `sfx-02-<family>.mp3`, … **Generate
   and mix these yourself into the master; never ask the user to supply one.**
3. **Download links** — one per file, listed as a plain set. Flag any take you
   think is weak in one clause.

Then stop and ask, in one line, whether to proceed with these takes or regenerate
any. Only re-generate what the user names.

## Phase 3 — wrap (rest of session 2)

**Audio and captions are ONE item.** Same approved script, same `<break>`
timings. Do not treat them as separate steps — that is how captions got
dropped once already (E-008).

Once the takes are approved (or replacements are uploaded):

1. Lay cues against the approved beat timings; duck SFX 6–9 dB under voice.
2. Burn in captions from the same script (`tokens/captions.css`; set
   `--caption-accent` to this reel's accent).
3. Render the master `.wav` per `guidelines/audio-render-master-wav.md`.
4. Deliver the final file. Report only: file path, duration, anything unsourced.

## Budget

Two Opus sessions, hard ceiling. Session 1 is visuals and iteration; session 2
is audio, captions and wrap. If session 1 is running long, ship the V1 for
approval rather than polishing — approval is cheaper than perfection. Do not
re-read the design system in session 2; carry values forward from the V1 file.

## Trigger phrase: "Audit before publish"

When the user says **"Audit before publish"** (final audio, animation and
render are done), run `guidelines/audit-before-publish.md` end to end and
report a tickmark list with observed values — captions mounted and cue-matched,
motion in every frame, audio seams inaudible, numbers double-sourced, contrast
tiers, export-safe CSS, assets, background variety, safe zone, pipeline
integrity.

Nothing else that turn. No polishing, no new ideas, no rebuilding. Audit,
report, stop. A gate you cannot verify is a **fail**, not a pass.

Verdict is one of exactly two lines: **READY TO PUBLISH**, or
**NOT READY — n blocker(s)** naming the failed gates.
