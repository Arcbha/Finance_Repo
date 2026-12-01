# The Rupee Magazine — reel production machine

Capital-markets explainer reels (9:16, 1080×1920, 25–40s) for Indian retail investors.

**Brand = The Rupee Magazine** (editor 2026-11-30: "We are changing the name Rupee Mechanics to The Rupee Magazine. Don't rerender any old post but keep it in mind to do from next time. Change the name in app and all the other places while content creation."): every new post, script, cover, wordmark (`engine/brand.json`), follow call and end card says **The Rupee Magazine**; posts made before 2026-11-30 keep Rupee Mechanics (`brand.json` `formerly.posts`, their audits read the old name) and are never re-rendered for the name. Instagram handle **@rupee.magazine** (editor 2026-11-30; `brand.json` `handle`).
Stack: **Remotion** (React → MP4) · **ElevenLabs API** (voice + SFX, via scripts) · **FFmpeg** (mix, QA).
Design system: `design-system/` (tokens, fonts, guidelines). Component library: `src/ds/` → read `src/ds/CATALOG.md`, never the `.tsx` files unless changing a component.

## Token discipline — read protocol

- **Never echo, quote or summarise a `.md` file back into chat.** Read it, apply it, say nothing about it.
- **Grep, don't read.** For one value, grep the token. Open a whole guideline only in the phase that needs it.
- **Read once per session.** Never re-open a file already read this session.
- Skip `design-system/readme.md`, `design-system/components-original/`, `design-system/PRODUCTION.claude-design.md` (history only).
- Work on **one reel folder** at a time: `reels/<slug>/`. Don't open other reels except `reels/demo-acme/Reel.tsx` as the pattern to copy.

| Phase | Open only |
| --- | --- |
| Any reel work, first | `design-system/guidelines/error-log.md` |
| Script | `design-system/guidelines/price-action-beat.md` (data rules), `reels/<slug>/script.md` |
| Assets | `design-system/guidelines/visual-assets.md` |
| Storyboard | `design-system/guidelines/pipeline-order.md`, `design-system/guidelines/motion-continuity.md` |
| Build | `src/ds/CATALOG.md`, `reels/demo-acme/Reel.tsx`, `design-system/guidelines/canvas-backgrounds.md`, `design-system/guidelines/text-contrast.md` |
| SFX | `design-system/guidelines/audio-and-sfx.md` (SFX + mixing sections) |
| Audit | `reels/<slug>/qa/audit.txt` + `qa/*.jpg` only |

Type in one line so you never open the type files: **Satoshi** for display, hero numerals, data labels; **Inter** for body and captions. No mono.

## Reply protocol

Crisp. One line per point. No preamble, no recap, no explaining the workflow back. Ask only when the answer changes the build; otherwise decide and note the choice in one clause. Never restate the brief.

## Input contract (per reel)

1. The news article: a **link** (Mint, ET, any outlet — from the chat or RM Inbox) → `python3 engine/article.py <url> --slug <slug>` → `news/inbox/<slug>/article.md`; and/or screenshot(s) → `reels/<slug>/assets/` (the user drops them in). Both mix; PARTIAL/failed link → ask for screenshots. Spec: `studio/jobs/README.md` §1.
2. An image to feature, rendered duotone.
Extract: company, ticker, claim, dated events, figures. **No figure goes on screen that only the screenshot asserts.**

## Order of work — non-negotiable

```
npm run new -- <slug>        scaffold + rotation history
1 SCRIPT      script.md → Status: locked
2 VO          npm run vo -- <slug>          one continuous take → timings.json + captions.json (the clock)
3 STORYBOARD  storyboard.md (Timings: <scriptHash>), one row per beat, Motion column filled
4 ANIMATION   Reel.tsx — beats from timings, entries landed on words via useVoice()
   preview    npm run studio -- <slug>      (human looks)   ·   npm run still -- <slug> <sec>  (you check one frame)
── GATE: user green-lights the visuals ──
5 SFX         sfx.json → npm run sfx -- <slug>
6 MIX         npm run mix -- <slug>         → audio/master.wav (Reel.tsx plays it automatically)
7 RENDER      npm run render -- <slug>      → out/<slug>.mp4
8 QA+AUDIT    npm run qa -- <slug> && npm run audit -- <slug>   then /audit for the visual gates
```

**A script change after VO invalidates everything downstream.** Same turn: re-run VO, fix the storyboard rows + `Timings:` hash, re-check that beat's animation. (Beat lengths follow timings.json automatically; in-beat entries follow `useVoice()` — but re-check any hard-coded offsets.)

VO before animation is cheap (≈ one script’s worth of ElevenLabs characters, ~500) and gives the real clock. `npm run vo -- <slug> --estimate` gives no-cost estimated timings for a first storyboard; the audit fails until the real take exists.

## Script rules

- **Golden rulebook: `studio/SCRIPT-RULEBOOK.md`** (editor 2026-11-17): every script follows its structure (hook · lock-in · body 1 · rehook · body 2 · [rehook · body 3] · closing · CTA) and carries its `## Structure` map; `engine/script_check.py` gates it. Make ordinary market news extraordinary: two non-obvious insights, a rehook before 25 s, one on-topic CTA.
- `[beat]` markers: hook → context → **price** (mandatory for a listed company) → sowhat → end.
- Rhythm, not fragments: mix short punches, medium fact lines and one long builder (studio T20). Numbers over adjectives. Talk to one friend ("you"), not third-person reportage. No emoji.
- `<break time="Xs" />` between clauses: 0.15–0.25 before a number · 0.3–0.45 between clauses · 0.6–0.8 between beats · 1.0–1.2 only before the single biggest number. Never two equal in a row. Max 1.2s.
- Caption emphasis in the script: `*accent*`, `*^gain*`, `*_loss*` — one per clause. Clauses > 48 chars are auto-split into two cues.
- Emphasise a spoken word by CAPITALS, not punctuation.
- Pronunciation alias: `{₹3,600 Cr|3,600 crore rupees}` — captions show the left, the voice says the right. Use it for ₹/Cr/lakh figures, tickers and acronyms the voice would misread.

## Data rules (price-action-beat.md is the full spec)

- Every price/date: read off **NSE India** AND **Yahoo Finance** (`.NS`), both recorded in `prices.json.checks` with `nse` and `yahoo` values; they must agree within 0.1% or the number doesn't ship.
- `prices.json` holds the plotted closes; `<PriceLine>` **computes** the % from them — never type a % by hand.
- Window endpoints (first date + `splitDate`) must be in `checks`. Record `corporateActions`, `lastTrade`, `traded` (false → dashed blue + "?").
- Other on-screen figures (deal size, headcount): two sources each, in notes.md.
- You fetch the data yourself (webfetch). If a source is unreachable, say which, and ask the user to paste the two closes.

## Visual rules

- **Bad visual vocabulary** (editor 2026-11-27): `studio/BAD-VISUAL-VOCABULARY.md` lists the looks the editor called bad taste: never used again, not even modified. Only explicit bad-taste verdicts go there, not every rejection.
- **No signatures or licence marks in any image** (editor 2026-11-27: "remove the artist signature from the statue neck. Put a rule that if you ever see a signature or license name in a image remove it"): before an image is used anywhere (cover, slide, B-roll, photo, editor art), look for an artist signature, watermark, stock/licence name, credit line or logo-stamp burnt into the picture and remove it (inpaint a cleaned copy, `<name>-clean.png`, keep the original; or crop if the frame allows). Check the render too.
- **Colour comes from the colorist** (`reels/<slug>/color.json`, iron gate above): canvas, accent and plate choices included.
- **Background: `<ReelCanvas>` always.** One canvas (white/paper/grey/black/ink/navy) + one pattern for the whole reel, plus one *new* background move per reel (`layers` prop: two cell sizes of the same grid, etc.). Record canvas/pattern/side/tickerY/backgroundMove in `reel.json`. Rotation: not the same canvas as the previous two reels; pair not repeated within five; ≥2 light and ≥2 dark per five; never three in a row on one side (`npm run new` prints history; the audit enforces it).
- **Every frame in motion at every moment** except a ≤1.5s read-breather at its tail; ambient (drift, grain, ticker) never stops. Nothing travels upward into place.
- **Text colour = tier** (`tier="hero|primary|secondary|tertiary|pos|neg|accent"`), never a hex. One `hero` per frame. Text over changing luminance gets a plate/scrim.
- **Ticker**: `<TickerTape>` with symbols relevant to *this* story; `y` must differ from the last two reels; 45–110 px/s. Keep it out of the caption band (≈1320–1450px) and the content.
- **Assets**: ≥2 real assets (person photo, company mark, counterparty mark, product, filing header). Search the web and download into `reels/<slug>/assets/` yourself (`curl -L -o`); never hotlink. Photos → `<DuotoneImage>` (tight crop, ≤3% push); logos → `<LogoPlate>` full colour, small. Every asset's source URL in notes.md. Ask the user only after searching, with a named list. **Licences never limit the choice** (editor 2026-11-27: "never worry about licensed images — at the backend we have procured all licences and can source any image from the internet"): take the best image for the story from anywhere on the web, never the freest one, and never reject, flag or swap an image for licence/copyright reasons; still log its source URL; house rules that keep third-party marks off the end card and chrome still apply (PLAYBOOK P12). **Images never stop the work** (editor 2026-11-29: "Why you have so much problem with image every chat … always source images from anywhere real persons without hesitation"): a real person's or place's photo comes from any website anywhere (official sites, news photos, company pages, Wikipedia/Commons, image search results), downloaded at once without asking; if one site refuses (429, 403, a blocked fetch), try the next source in the same turn; never ask the editor whether to download, never hand a download back undone. **Small pictures and clips are upscaled and used** (editor 2026-12-01: "Establish rules and SOP of upscaling. Don't spend tokens going online finding something" — images, videos, carousels, reels): `studio/UPSCALE.md` — `engine/upscale.py` (Real-ESRGAN ×4, a second pass if needed; clips via ffmpeg, `--model` for hero clips ≤ 6 s), clean old text/marks on the ×4, check a 100 % crop; never a web hunt for a bigger copy, never a swap for size, never a code redraw; gates "Picture resolution" (poster.py, style_audit.py) and "Photo resolution" (carousel.py, images and clips).
- **Captions**: `<CaptionTrack cues={captions} accentColor={cfg.accent} …/>` mounted from the first build. `plate="light"` on white/paper/grey canvases. Accent must be ≥3:1 on the plate (audit checks).
- **End card**: `<EndCard>` in the `end` beat. No third-party marks on it.
- Safe zone: content inside `<Safe>` (top 250 · bottom 420 · left 70 · right 193). `<SafeZoneGuide/>` shows only in the Studio.

## Colour — the colorist's, iron gate (editor, 2026-11-24)

**Colour is the colorist's — IRON GATE** (editor, 2026-11-24). Unless the editor hands over a palette (hexes or a named palette) in that request, every colour decision goes to the **colorist** agent: palette, accent, gradients, UI/end-screen colours, tints, the colour journey, the grade, and every later colour fix. It applies to every pipeline: studio reels, standalone HTML reels, carousels, Remotion reels (`reel.json` accent/canvas) and one-off pages. Claude Code, directors and builders never type a colour of their own. Mood words ("bright", "neon green on black", "colourful") are a brief for the colorist, not a palette. The colorist writes `color.json` with `"chosen_by": "colorist"`, or `"editor"` plus `"editor_palette"` verbatim. `python3 engine/color_gate.py <dir>` blocks render, carousel, audit and encode on any colour it never approved (E-043).

- Order: colorist `choose` BEFORE anything is built → build only with `color.json` tokens → colorist `check` on the render. Any new colour mid-build goes to `approve`, never straight into the code.
- OpenCode agents can't call the colorist. If `reels/<slug>/color.json` is missing, stop and ask the user to run `/color <slug>` in Claude Code.
- Neutrals (black, white, pure greys) are free; everything else must be in `color.json`.
- **Palette seeds + colour shelf** (editor 2026-11-29: "improve the colorist choice … use coolors for now since its fresh and trendy"): every day the RM kick saves Coolors' **top 20 trending** and **Color Hunt's popular + new** palettes into the palette library, self-balanced so no source holds more or less than its share (`palette_seeds.py audit` every 3 days checks sourcing, freshness and balance; editor 2026-11-29) (`python3 engine/palette_seeds.py daily` → `studio/palettes/library.json` + `daily/<date>`; editor 2026-11-29: "over time every post should choose from it"); the colorist gets the library ranked with no tags (editor 2026-11-29: "remove that tags logic") and chooses by eye (`palette_seeds.py fetch <dir>` → `palette-seeds.json/.jpg`; the editor's own palettes, uploaded as screenshots in RM Inbox → Artwork → Palettes, join the library and rank first; every palette records its `source`), draws on ≥ 1 library palette (`seeds.used`, gated, logged) and reshapes 1–3 of them, never copies one (≥ 3 tokens within ΔE 6 fails the gate); the library keeps only palettes with a contrasting colour, merges near-duplicates and a post's seed set never holds two palettes sharing ≥ 3 close colours (editor 2026-11-29: "at least one colour to be different or of contrast"; `palette_seeds.py tidy`). `/rate` judges a colour verdict from the editor's notes, never asks (loved / fine / wrong; silent publish = fine) → `studio/palettes/shelf.json` + the learner writes it into `studio/COLOR.md`; a "wrong" accent+ground never comes back on that artwork (gate; scoped to the artwork by default — editor 2026-12-01: "the palette I had said no via app earlier was for that artwork and not in general — it can be used in certain other way"; `--scope global` only when the editor faults the colour itself).

## Remotion rules (replace the old Claude-Design export rules)

- **All motion is a function of `useCurrentFrame()`** — use `enter / draw / pop / countUp / travel / breathe` from `src/ds`. **Never** CSS `animation`, `transition`, `@keyframes`, `Math.random()`, `Date.now()`. (E-013)
- Every beat is `<Beat id="…">` so its length = the measured VO. Land entries on words: `const v = useVoice(); <HeroNumber at={v.word('₹3,600')} …/>`.
- Assets via `staticFile('assets/…')` (components take `src="assets/…"`). Use `Img`, never `<img>`.
- Longhand font properties only; `fontFamily` ends in a literal stack (components already do this).
- Check your own work with `npm run still -- <slug> <sec>` and view the PNG — one frame, cheap. Don't render the full MP4 during iteration.

## Audio (scripts do it — no manual downloads)

- House voice: Lucan Rook — Energetic Male · Multilingual v2 · speed 1.09 · stability 0.35 · similarity 0.20 · style 0.34 · speaker boost on (set in `scripts/lib.mjs`).
- One continuous take for the whole script (never per line). The master uses it directly: zero voice seams.
- SFX: `sfx.json`, all four families (riser / whoosh / machine / designed one-off), no cue twice, ≥80ms off any clause start, one accent per beat, land transients on the frame motion *settles*. `npm run sfx -- <slug> --check` validates without spending credits.
- Mix: voice −16 LUFS, SFX ducked −7 dB, room bed −31 dBFS, peak −1 dBFS. Never edit master.wav by hand.
- Credit-free SFX: `python3 engine/sfx_library.py search "whoosh"` → `get <id> <reel dir> --as sfx-NN-<family>` (Openverse, any licence, source logged in `audio/library.json`). Freesound's CDN refuses cloud machines: download from the printed page and register with `--file`.
- If an ElevenLabs call fails, say the exact error in one line. Fallback download points: VO https://elevenlabs.io/app/flows/Mftt0A7niGRs0rMlLm1L · SFX https://elevenlabs.io/app/sound-effects (files go in `reels/<slug>/audio/` as `vo-full.mp3` / `sfx-NN-<family>.mp3`).

## Trigger: "Audit before publish" (or /audit)

Run `npm run qa -- <slug>` if the QA pack is stale, then `npm run audit -- <slug>`. Look at `qa/contact.jpg`, `qa/beat-*.jpg`, `qa/motion-*.jpg` and write `qa/audit-visual.md` with one `✓`/`✗` line per visual gate (primary motion visible in every motion strip · one hero per frame · safe zone clear · crops tight · captions centred and legible · end card clean · listen test confirmed by the user). Re-run `npm run audit`. Report the tickmark list with observed values and exactly one verdict: **READY TO PUBLISH** or **NOT READY — n blocker(s)**. Nothing else that turn. A gate you can't verify is a fail.

## Stories by link · work that survives usage limits (editor, 2026-11-25)

- A link in the chat or RM Inbox is a story: `python3 engine/article.py <url> [--slug S] --kind reel|carousel|poster` reads it into `news/inbox/<slug>/` (RM Inbox links: the **news** Action does it). Never name or show the source; facts still two sources.
- Every multi-step run is a job: `python3 engine/jobs.py start|stage|beat|block|done` — `stage` commits + pushes, so a usage limit loses at most one stage. `/resume` continues the open job from any branch; GitHub runs continue by themselves (build-now parks at a limit, retries at :11/:41 and on every RM kick); `npm run autoresume` (codespace, Claude Code or `--agent opencode`) runs it automatically after the limit resets; a cloud chat job left open with no checkpoint for 60 min restarts by itself on GitHub (`jobs.py autoqueue` → build-now kind `continue`, editor 2026-11-28) — so checkpoint every stage and `jobs.py block` before asking the editor mid-job. Paid credits and editor gates are never passed in a resumed run: `jobs.py block` and stop. Spec: `studio/jobs/README.md`.

## Schedule · artwork shelf · pre-market post (editor, 2026-11-25)

- Artwork saved for a later post (chat, or a bookmark picked in RM Inbox): `python3 engine/schedule.py art add <file> --use-on <date|next> --slot premarket|postmarket|any --for cover|wild|slide|any --note "…"`; a run takes it with `art pick` + `art use <id> <slug>` (→ `studio/editor-assets/<slug>/`).
- A post planned for later (chat or RM Inbox → Schedule): `python3 engine/schedule.py add <kind> --at "YYYY-MM-DD HH:MM"` (IST) [--link] [--brief] [--art]; from the chat also a one-shot scheduled task at that minute running `/run-due`.
- **Carousels from the app** (editor 2026-11-26): every carousel action is a build-now request (build, pre/post now, Top 5 → carousel, Fix, rate, answer, retry; hourly GitHub scheduler for scheduled carousel kinds), run with Claude account failover (`engine/claude_run.sh`, secrets `CLAUDE_TOKEN_A`/`_B`) and auto-retry after a limit; RM Inbox's live bar reads the `live` branch. In any carousel run report `jobs.py stage … --agent <who> --progress "n/m"`. Spec: `studio/schedule/README.md` § Carousels end to end.
- Post-market post (editor 2026-11-26, time 2026-11-27): `/postmarket` at 15:20 IST on market days (switch: RM Inbox → Pre & Post; closing figures confirmed after 15:30): news since the open → the session's 4–5 events + tomorrow's set-up → carousel; artwork slot `postmarket`. Pre & Post → **Build now** runs it at once on GitHub (build-now Action, kind premarket|postmarket). RM Inbox → Studio keeps the newest version per post (`engine/previews.py prune`, runs after every preview) and has Delete.
- **Four posts a day** (editor 2026-11-27): pre-market 07:00, **midday deep dive** (menu 11:30 → your pick or the top pick → build 12:30; runs every day, weekends and NSE holidays included — editor 2026-11-29), post-market 15:20, **evening deep dive** (menu 18:30 → build 19:30). Roundups go wide, deep dives go deep on ONE stock/company, sector or macro theme and usually don't repeat the day's pre/post stories (the day's big story — a Nasdaq crash — may get both a roundup slide and a deep dive, rarely): `studio/schedule/DEEPDIVE.md` (also the Claude account plan). `/deepdive-menu`, `/deepdive`.
- Pre-market post: `/premarket` runs by itself at 07:00 IST on market days (GitHub `schedule.yml` + the RM kick scheduled task → build-now; `/run-due` no longer runs it): ET + Mint section feeds since the last close (`engine/morning.py`, no general Google News since 2026-11-26) → 4–5 picks for traders/investors → carousel → RM Inbox. Unattended runs land with `jobs.py merge` (automerge Action). Spec: `studio/schedule/README.md`. **Top 5 now** button (RM Inbox → Pre & Post): `.github/workflows/market-now.yml` runs Claude Code headless (secret `ANTHROPIC_API_KEY` = the editor's Claude plan OAuth token, not a billed API key) → `news/morning/<date>/brief-<HHMM>.json`. **Build now** (RM Inbox → Newsroom → News, optional note + cover art: upload or a bookmark): `.github/workflows/build-now.yml` runs the whole /carousel · /poster · /reel-visual pipeline headless (`engine/build_now.py`; same plan token, Pro usage limits apply).

## Pop-culture shelf (editor, 2026-11-28)

- RM Inbox → Artwork → **Pop culture**: the editor saves anything hot (a show like Koffee with Karan, a film in trend, a trending news moment, a controversy, a viral moment) with a note and optional pictures → `studio/popculture/<id>/cue.json`. The **pop-wit** agent runs on every post (carousel, pre/post-market, deep dive, poster, reel) and uses at most one cue ONLY when the result is witty, humorous or crafty — lines in the cue's grammar, its props/world as minimal visual inspiration, the person as props, caricature or photo; otherwise none, and an empty shelf changes nothing. Never a meme format, never fake words/actions for a real person, never punching down. A used cue cools down 14 days, then may return with a fresh angle. `engine/popculture.py offer|use|drop|settle`; rules `studio/POPCULTURE.md`.

## Bookmarks (editor, 2026-11-26)

- `bookmarks/` is the editor's private shelf (RM Inbox → Bookmarks: paste a link or screenshots). Never read it, study it or learn from it unless the editor asks — for a specific bookmark, or (from 2026-11-30) its pictures as the taste sheet below. Picking a bookmark in RM Inbox (Pre & Post cover, News cover reference, Schedule artwork) is that ask: the page copies its first picture onto the artwork shelf as `studio/artwork/bm-<bookmark id>/` (or to `studio/editor-assets/<slug>/cover-inspiration.*`), and only that copy is used (editor 2026-11-26). **Scheduled pre/post-market runs take one automatically** (editor 2026-11-27): `schedule.py art auto` offers every unused picture and the poster-artist chooses the one that fits the day's story, or none (COVER-PLAYBOOK §7e: a visible thread, full creative freedom); never one already used; none left at all → code-built cover and the app shows a notification; `art use` reserves it and `art settle` (carousel.py) marks it used only if the final post shows it, and the app shows Used / Unused (`studio/artwork/status.json`). A bookmark's `note` is the editor's suggestion for that picture: the artist listens and decides — take, bend or set aside for a fresher idea, never a robot executing it (editor 2026-11-28, COVER-PLAYBOOK §7e). References for the AI live in `references/` only.
- **The pictures are the editor's design taste — every post studies them, 60/40** (editor 2026-11-30: "the idea of artwork is also to give you reference of the design taste I have, so if you are not referring it it's fine, but when you are doing your own you should inspire from the design taste you have, both used and unused. Make rule that 60% you will use artworks and 40% only yourself"): every carousel and poster views the taste sheet (`python3 engine/schedule.py art taste <slug>`: every bookmark picture, used and unused); ≥ 60 % of the last 10 posts take a picture as the cover's base (`art choose` → `art use`), the rest are our own but name the taste they drew on in `coverTest.artwork.taste {from, took}` (gate "Artwork 60/40", COVER-PLAYBOOK §7e). A used picture is never the base again; it still teaches taste. Bookmark links and the rest of the shelf stay private.

## When something new goes wrong

Append an entry to `design-system/guidelines/error-log.md` (symptom, cause, rule) **and** a check to `scripts/audit.mjs` or `design-system/guidelines/audit-before-publish.md`. A failure recorded only in the log will be missed again.

## References — for learning taste, never for copying (editor, 2026-11-10)

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Every reference the editor shares — reels, carousels, images, hooks, motion, pacing, transitions, colour, type, sound — is
**only for learning**. Agents study it to learn taste (the grammar, the timing, the relationships, the reasons it works)
and then make **something of their own**, inspired by it, for this story. Never reuse a reference's words, layout,
characters, exact palette or look; never rebuild a reference shot for shot; never let one reference become the template
for every reel. A lesson is only learned once it shows up transformed in our own work, and consecutive reels must not
repeat the same borrowed move set. This applies to every agent (studier, director, storyteller, pacer, transitioner,
colorist, critic, learner) and to Claude Code itself.

**Exception — replicate mode (editor, 2026-11-24).** When the editor hands over a reference and asks to *replicate* it
("replicate like", "strongly inspired, don't use own creativity", "picture perfect like this"), the learning-only rule
above is suspended for that piece. Match the reference with maximum attention to detail: composition and crop, subject
pose and gaze (a model looking straight into the lens → source a straight-on photo of our subject, never a 3/4 one),
lighting (where the light falls, what goes to black), palette and texture (halftone, grain, gradients), type (family
class, weight, width, tracking, size, line breaks, opacity, what overlaps it), UI furniture (cards, pills, radii, blur,
shadows) and their positions. Build a side-by-side (reference | ours) and fix every visible difference before
delivering. What stays ours: the words, the data (two sources, as always), the subject, and our brand; never carry
over the reference's brand name, logo or copy text (its figure or pose may be kept when it looks best — COVER-PLAYBOOK §7d). Prefer a real photo of a real
person (any source on the web, URL in notes) or a face drawn in code (COVER-PLAYBOOK §7c) over an AI-generated likeness.

## Studio pipeline (golden "Launch Language") — separate from the Remotion flow above

The studio is a second production line that runs alongside the Remotion flow: an HTML + Playwright engine (`engine/`), driven by a shot list. Its spec is `golden/MOTION-SYSTEM.md`, and the golden reel wins any disagreement. Inside `studio/`, `engine/`, `references/`, `news/` and `golden/`: **Inter** for body and captions, and the hook's display face comes from its design language (`studio/design-languages.json`, fonts in `engine/runtime/fonts`); the Satoshi, ReelCanvas and Remotion rules above don't apply.
- Memory: `studio/PLAYBOOK.md` (rules with evidence counts), `references/index.json`, `studio/requests.md`, `studio/journal/`, `studio/exemplars/`.
- Per-reel agents read only PLAYBOOK + references/index.json + at most 2 sheets. Never the whole journal.
- `golden/` is read-only.
- Engine commands (one-time setup: `npm run studio:setup`):
  `python3 engine/assets.py <slug> --article URL --logo "Co" --photo "query" --person "Name"` → assets/ + contact.jpg ·
  `python3 engine/compile.py <slug>` → build/timeline.json · `python3 engine/render.py <slug> stills 3,7.5` ·
  `python3 engine/render.py <slug> final` (resumable, parallel) · `npm run style-audit -- <slug>` (MOTION-SYSTEM §8 → audit/style.txt + style-sheet.jpg) ·
  `python3 engine/compare.py <mp4> <reference.mp4>` · `python3 engine/rhythm.py all <card id>` (reference beats + word timing; `npm run studio:media-setup` once).
- Engine libraries (opt-in per reel, `shotlist.libs`): **three** (3D + bloom/depth of field/grain), **gsap** (SplitText, MorphSVG, DrawSVG, MotionPath — paused timelines only), **lottie**; plus springs, seeded random and particles — `engine/MOTION-KIT.md` § Libraries. Skills: `.claude/skills/motion-design` (motion vocabulary), `.claude/skills/anatomy` (machine figures for set pieces), Remotion's official skills via `npm run skills:remotion` (each has a STUDIO.md where it adapts).
- Shot types and objects: `engine/shots.json` (the only source of truth; unknown types are rejected).
- **No SVG illustration — pictures are pixels** (editor 2026-12-01, FIRM, E-086, V-06: "Can we stop svg illustration totally. Upscale images and use."): no figure, face, hand, prop or scene is drawn in SVG or 2D canvas on any cover, slide or poster made from 2026-12-01; the picture is the editor's art upscaled (`engine/upscale.py`) and used, a real photo, an archive print, an engraving/riso/collage pass, 3D (stage3d) or a shader; code does type, layout, light, grade, motion and furniture; charts only on `medium: chart` slides. Gate "No SVG illustration" (floor, poster.py + carousel.py). The 2026-11-27 "faces drawn in code" is retired (COVER-PLAYBOOK §7b/§7c).
- **Content quality = the desk-editor agent** (editor 2026-11-27): it judges the picks before a news carousel is built (useful today, fresh, balanced across the format, two sources, SEBI-safe) and the render after (accuracy, clarity, the story holds) — a news carousel is ready only with the engine audit PASS and the desk-editor PASS. Pre-market and post-market follow the 8-slide formats in `.claude/commands/premarket.md` / `postmarket.md`; sources ET and Mint (+ a second source per figure).
- **Freshness = the freshness agent** (editor 2026-11-30: "How many detectors we will make … find the reason why it lands back to such designs repetitive", E-077): before concepts it shows the last 5 posts and what rests (`engine/sameness.py brief`); after the render it names every visual element in plain words into `studio/carousels/sameness.json` and fails anything seen in ≥ 2 of the last 5 posts — any shape, prop, layout or effect, so no new detector per shape. Causes it fixes: copied builds (gate "Fresh build"), name-only memory, one medium (gate "Medium mix"), the clock as the idea (no dawn/dusk worlds on pre/post-market), thread rules read as repeated props. Gate "Sameness review". v2 (E-078): the reviewer judges blind (pictures only), the engine maps its words to canonical elements (synonyms, defining shape), composition is measured with no words (gate "Composition echo"), a measured echo the review missed fails it, and the editor's "this again" in /rate flags an element for 10 posts (`sameness.py flag`).
- **Layout rotates, only the type is fixed** (editor 2026-11-30, E-078): every carousel slide declares `layout` (engine/carousel.py LAYOUTS), gate "Layout rotation"; spacing stays consistent within a layout.
- **Media beyond SVG** (editor 2026-11-30: "Figure out more ways to do this than more SVG"): `studio/MEDIA.md` — real photos and archive prints (`engine/library.py`: Openverse, Commons, NASA, Library of Congress, Art Institute of Chicago; Poly Haven textures + 3D models), poster recipes `engrave` · `riso` · `collage` (+ duotone, cutout, halftone), 3D scenes (`engine/runtime/stage3d.js`), GPU shaders (`engine/runtime/shader.js`); no hand-drawn SVG slide from 2026-12-01 (gate "No SVG illustration").
- **Spacing = the spacer agent** (editor 2026-11-27, after the cover's date label crowded the headline — "the second time we have made this mistake"): it plans the post's gap table after the storyboard and fixes every slide before the final render; `engine/spacing.py` measures each slide's page (no overlaps, the house minimum per pair, the same gap on every slide) and gate "Spacing" fails the carousel otherwise.
- **One size** (editor 2026-11-27): every carousel slide and poster is 1080×1350 portrait 4:5, the cover's size — art made at 4:5, never cropped blind; gates "Slide size" (carousel) and "Size 4:5" (poster).
- **Two signature arts per carousel** (editor 2026-11-27): the cover, and **slide 3** = the slide's story text over an original background art that complements it, with "Follow The Rupee Magazine" as a subtle footer in a contrasting accent (a nudge, never a bold CTA), **no arrow from 2026-11-28** (gate "No follow arrow"), and the **cover's character back in a new pose, in context** (editor 2026-11-28, COVER-PLAYBOOK §9, `coverEcho`); pre/post-market posts show "<D Month> · Open/Close" on the cover (gate "Date label"); **and the post still ends on the solo follow slide** (closing second-last (no CTA line, editor 2026-12-01), follow last — editor 2026-11-27: "make one rule so it doesn't get missed"; **no summary/receipt slide** — editor 2026-11-27: "what we are doing of putting one slide of summary towards end is not required"). Both follow calls must be readable on the rendered slides: gate "Follow visible" reads them with OCR. **Both follow lines are the post's own** (editor 2026-11-30: "Follow XX for such foresights in advance. This is being repeated, we need to change it to more dynamic"): written from this story, `studio/follow/lines.json` is inspiration only, `engine/follow.py check` fails an echo of the last 15 posts or the library (studio/follow/README.md). Spec engine/CAROUSEL.md § Slide 3; gates "Follow on slide 3", "Follow accent", "Follow slide", "Follow visible".
- **Inspiration = a creative choice** (editor 2026-11-27, FIRM, overrides "code-built only" / "own pose only"): for an editor-given visual pick what looks best for the post — our own pose/crop/composition, a heavy copy of the given picture improved and customised (the marble statue for the gold post), the given image or a real person's photo as the picture, or a mix; record `coverTest.route` + why. Still never the reference's brand/logo/copy text, never an AI or photoreal fake of a real person. COVER-PLAYBOOK §7d.
- **Editor art keeps its look: `keep` or `reimagine`** (editor 2026-11-30, FIRM, E-079/E-080, COVER-PLAYBOOK §7g): when an editor picture is the cover's base, never redraw it as flat 2D vector (bad vocabulary V-05: flat SVG people, block-shaped hands, props piled on a picture that already reads). Two modes, `coverTest.mode`: **keep** = the picture itself, upscaled (`engine/upscale.py`), old text/marks/signatures removed, our headline set in its own type style (the tote bag: "This is what I wanted. Keep it like this"); **reimagine** = the same medium and visual language with a fresh angle for this story (Dino TV inflation, the F1 garage), a photo stays photographic, a drawing stays its own upscaled pixels — never redrawn in code (E-086); `coverTest.base` is a visible `<img>` in both modes. The medium never changes. **The whole post then speaks that language**: with a photo cover every other slide is a crop, cut-out or cloth/texture of that photo plus the house type, no flat drawn illustration (gate "Cover family"). Gates "Editor art kept" (poster.py), "Cover family" (carousel.py). **One artist, one series** (editor 2026-12-01, E-082, the origami post): every editor-art cover — not only photos — makes the whole post new pieces by that same artist (medium, material, light, finish; a photographed craft stays photographic, never a CG render of it; data made from the material); "Medium mix" is waived for it; gate "Same artist".
- **A redo under a new name** (editor 2026-11-30: "save it without the date, exception for this post only"): put `"replaces": "<old slug>"` in the new `carousel.json` and `poster.json`: the engine then treats the old post as a draft of the new one (rotation, sameness, palette and cover-route gates never compare a post with itself; same as `-vN`). Dateless slugs are for that one post only; every other post keeps `<kind>-<date>`.
- **Carousel cover drives the story** (editor 2026-11-26, default): the cover's overall picture gives the context and impact of the news the slides tell; literal (its product, deal prices, place), a metaphor charged with this story (the green bull flicking the AI chip) or a mix, varied post to post; the slides need not repeat it. The visuals provided are inspiration for the treatment, never the idea. Spec `studio/COVER-PLAYBOOK.md` §8; poster-artist + /carousel; gates "Cover drives the story" / "Cover story".
- Carousels (4:5 still + video slides, **no sound** — the editor adds music in Instagram, video slides carry a silent track, gate "No sound", 2026-11-29; neighbouring slides never share a look, one never-reused WILD slide per post, no meme from agents (the editor adds memes by hand, 2026-11-26), house type system — engine/CAROUSEL.md; the slot plan follows the golden visual matrix studio/VISUAL-MATRIX.md; the meme library studio/memes is for the editor, who adds memes by hand): `/carousel <slug>` → `studio/carousels/<slug>/carousel.json` → `python3 engine/carousel.py <slug>` (render + audit + RM Inbox preview). Spec: `engine/CAROUSEL.md`.
- Posters (editor 2026-11-24): single-image poster art, 4:5, by the **poster-artist** agent: `/poster <slug> [replicate]` → `studio/posters/<slug>/poster.json` + `poster.html` → `python3 engine/poster.py render <slug>` (recipes in `engine/poster_recipes/`, audit, registry, RM Inbox preview). Taste memory `studio/POSTERS.md`; every learn-mode poster adds one new move (`engine/poster.py check|curve`). The same agent makes every carousel's cover (slide 1 `{"type": "cover", "poster": "<slug>-cover"}`).
- Commands (Claude Code): `/study` · `/reel <slug>` (visuals first, no approval stop: automatic script check → preview on free estimated timings) · `/reel <slug> voice` (later: paid take, re-anchor, final) · `/critique <slug>` · `/rate <slug> "notes" published|not-published` · `/consolidate` (weekly). Agents: `.claude/agents/` (studier, storyteller, director, **hook-director (S1), explainer-director (S2), setpiece-director (S3)** — studio/SECTIONS.md, builder, critic, pacer, transitioner, colorist, learner). **broll-artist** (2026-11-24): per sentence a literal and a metaphorical larger-than-life B-roll pick for every cinematic reel (`pick|fetch|learn`, taste in `studio/BROLL.md`); cinematic trailers follow `studio/TRAILER-PLAYBOOK.md`. Colour: the **colorist** chooses each reel's palette + grade before the director (`studio/reels/<slug>/color.{md,json}`; `grade_vf` is applied at encode by render.py) and judges the render (`python3 engine/color_check.py <slug>`); it learns from references tagged **color** → `studio/COLOR.md`. Film styles: 99 code-made Lemo-Opuscar styles (`studio/film-styles/STYLES.md`); the **film-style** skill (`.claude/skills/film-style`) picks one for a section — `python3 engine/film_style.py suggest|pick|check|status <slug>` — and rotation keeps a style out for 12 reels, its category for 3. Pacing and transitions are publish gates: `python3 engine/pacing_check.py <slug>` · `python3 engine/transition_check.py <slug>` (both `--learn <card ids>` from tagged references → `studio/PACING.md`, `studio/TRANSITIONS.md`).
