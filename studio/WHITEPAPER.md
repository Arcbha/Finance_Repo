# The Rupee Magazine — the studio rulebook
_Generated from the repo by engine/whitepaper.py · 2026-12-22 07:54 UTC · never edited by hand._

## AI touchpoints and model routing
This matrix describes the deployed RM Inbox and GitHub Studio workflow. Agent names are role IDs. Model names come from `studio/model-routing.json`.

| Touchpoint | Agent or service | Model route | Work |
|---|---|---|---|
| Today · Sankey chart | coordinator, desk-editor | Sonnet planner → DeepSeek Flash workers · Sol backup | One queued topic per scheduled 11 am IST chart. Verify figures against two sources. Fixed A/B/C colours and code rendering. No image credits. |
| Pre/post-market · midday/evening · Suggest subjects | coordinator, storyteller, desk-editor | Sonnet planner → DeepSeek Flash workers · Sol backup · Opus for art direction | Schedules and buttons queue jobs. Agents research, shortlist and review stories; a selected build enters the carousel pipeline. |
| News · Send & build now (carousel) · Daily News | coordinator, storyteller, desk-editor, poster-artist, freshness, spacer | Sonnet planner → DeepSeek Flash workers · Sol backup · Opus for art direction | Builds the requested carousel. The carousel cover handoff and all later slides follow the assignments below. |
| Studio · Choose cover · automatic cover pick · carousel Fix/Edit | coordinator, freshness, spacer, desk-editor | Sonnet planner → DeepSeek Flash workers · Sol backup · Opus for art direction | Uses the saved cover and palette. The planner delegates composition and revisions to Flash using approved artwork; review roles run as needed. |
| Studio · Retry or answer a blocked job | coordinator | Sonnet planner → DeepSeek Flash workers · Sol backup · Opus for art direction | Resumes the affected pipeline and reuses completed work. The pending step keeps its assigned model. |
| Studio · Standalone poster | poster-artist, colorist | Claude Opus → GPT-6.2 Astra on quota limit | Develops the poster and approves its palette using the standalone poster stages. |
| Studio · Reel build | coordinator, storyteller, colorist, hook-director, explainer-director, setpiece-director, director, broll-artist, builder, critic, pacer, transitioner | GPT-6.2 Sol, sonnet, Claude Opus → GPT-6.2 Astra on quota limit, haiku | Develops and reviews the reel; the DeepSeek builder runs the reel-specific engine tools. |
| Studio · Reel voice pass | director | GPT-6.2 Sol for direction; ElevenLabs for speech | Re-anchors visuals to measured speech. ElevenLabs generates voice in the voice step when run. |
| Top 5 now | coordinator | GPT-6.2 Sol | Sol writes the market brief from gathered sources. |
| Top 5 · Make carousel | coordinator, poster-artist | Sonnet planner → DeepSeek Flash workers · Sol backup · Opus for art direction | Turns the completed brief into a carousel using the same cover handoff and Sol slide production. |
| Studio Chat · Send or Retry | coordinator | GPT-6.2 Sol | Sol answers or queues a studio task. Escalation increases reasoning effort on Sol. |
| Learning Center · send link, upload, change who learns | studier and routed specialists | GPT-6.2 Sol for studier; routed specialists use the roster below | The scheduled Study batch analyses references and routes lessons to the named specialists. Their model routes are listed below. |
| Studio · Rate · Consolidate | learner | GPT-6.2 Sol | Records feedback and updates the studio's evidence and taste memory. |
| GitHub · Post-market provider trial | trial draft and trial renderer | DeepSeek Flash for drafting; GPT-6.2 Sol for rendering | DeepSeek drafts the brief when a fresh draft is requested. Sol builds the trial carousel. |

### V2 production
Sonnet plans, Flash handles bounded tasks, and Opus directs artwork. Sol is the alternate planner. The role roster below also covers fallback routes.
Flash allows 4M tokens for pre/post and 3M for stock/explained per run, including cached input. The shared Flash spend threshold is $0.40. Image and other provider costs are separate.

- P17 V2.1 copy. Name who did what before explaining a term. Skip obvious definitions and quiz questions. Give the event, explain unfamiliar terms on first use and show who feels the effect and why. Use one sourced fact, citation and affected group per story. Keep the explainer under every headline to 1–2 sentences, at most 16 words each and 26 total. Separate possible effects from confirmed moves.
- P18 V2.2 graphics. Use at most one useful comparison on slide 2 or 3. Match units and time periods. Preserve the original art direction. The daily Sankey uses its own layouts and fixed reference colours.
- P19 V2.3 cost. Separate the shortlist from verification and art generation from layout. Save work before a limit, reuse finished assets and resume from the last verified step. Stop on hard limits. No premium takeover to bypass a budget.
- P20 Artwork. Record the exact selected art ID in coverTest.artwork.chose and run art use. Offered pictures and taste references alone stay unused. A rendered cover counts even when reimagined. Respect the editor’s Use again release.
- P21 Colour. Opus directs the cover and shared palette. Record library IDs in color.json seeds.used. Literal editor colours and sampled editor artwork have their own routes. Keep downstream slides within approved tokens.
- P22 Pop culture. Consider one ready cue after facts. Keep only an angle that helps readers understand the story without knowing the reference. Reserve it, pass words to copy and visuals to Opus, and release dropped cues. A retained cue cools down for 14 days after a passing render.
- P23 Sankey. Take the oldest pending subject at the next scheduled run. Verify every figure against two sources. For a repeat or unverifiable idea, record why and choose an eligible alternative. Require a passing audit before marking the chart done.

Saving drafts and bookmarks, choosing cover-art references, browsing, and refreshing analytics use regular app operations. Rendering and automated audits use the engine.

### Specialist roster and fallback assignments
| Agent | Model route | Main responsibility |
|---|---|---|
| coordinator | GPT-6.2 Sol | Runs the studio queue, builds carousel interiors and routes each stage. |
| broll-artist | GPT-6.2 Sol | Chooses and prepares the B-roll of a cinematic reel or trailer — per sentence, a literal pick (the story's own people, products, places, proof) and a metaphoric… |
| builder | haiku | Builds a studio reel from its plan — fetches fresh assets (contact sheet), compiles, renders checking stills then the final preview MP4, runs the style audit, a… |
| cold-reader | sonnet | The FRESH READER (editor 2026-12-16, E-105) — sees only a carousel's exported slide images, never the brief, notes or sources, and says what happened, why and s… |
| colorist | Claude Opus → GPT-6.2 Astra on quota limit | Owns COLOUR and GRADE — chooses each reel's palette and grade before the director builds, judges the render's colour, and learns colour taste from the reference… |
| critic | GPT-6.2 Sol | Judges a rendered studio reel against the house style — reads the style audit, compares the per-shot sheet against golden (and one exemplar), and sends back at… |
| desk-editor | GPT-6.2 Sol | Owns CONTENT QUALITY of news posts (pre-market, post-market and every news carousel) — the editor-in-chief's desk. |
| director | GPT-6.2 Sol | Turns the storyteller's script into a studio reel's visuals. |
| explainer-director | GPT-6.2 Sol | Section 2 (EXPLAINER, the turn at 2.5–4.5 s → ~10–12 s) of a studio reel — designs THE TURN out of the hook and the explainer's first frames in a second design… |
| freshness | GPT-6.2 Sol | Owns VISUAL FRESHNESS across posts — the open-vocabulary answer to "posts keep looking the same" (editor 2026-11-30). |
| hook-director | GPT-6.2 Sol | Section 1 (HOOK, 0 → the turn, ~3 s) of a studio reel — chooses the hook's design language, writes 3 concepts, builds the strongest as a reel-local shot that st… |
| learner | GPT-6.2 Sol | Keeps the studio's memory. On /rate — writes the reel's journal entry, records the rating, updates PLAYBOOK evidence counts (2 confirmations = firm, contradicte… |
| pacer | GPT-6.2 Sol | Owns the reel's PACING — rhythm of hits, beat lengths, energy arc, stop-start stillness and (after the voice) whether visual hits land on the words. |
| pop-wit | sonnet | Decides whether a post uses a pop-culture cue from the editor's shelf (RM Inbox → Artwork → Pop culture — a show, a film in trend, a trending news moment, a con… |
| poster-artist | Claude Opus → GPT-6.2 Astra on quota limit | Makes single-image poster art — a 4:5 poster post, or slide 1 (the cover) of a carousel — from a story, a brief and taste references. |
| setpiece-director | GPT-6.2 Sol | Section 3 (INDUSTRY SET PIECE, ~10–12 s → ~18–22 s) of a studio reel — invents and builds a SpaceX-level bespoke animation where the story's real data becomes t… |
| spacer | GPT-6.2 Sol | Owns SPACING and VERTICAL RHYTHM of every carousel slide and poster — the gaps between kicker, heading, sub-heading, hero figure, caption, body, lists, rehook a… |
| storyteller | sonnet | Writes the story of a studio reel — the facts (two-source prices and figures), the lens, the stakes and the script (AV table + narration) for a 30–60 s Instagra… |
| studier | GPT-6.2 Sol | Studies new references ONCE each — reels, images and carousels (pictures and/or videos). |
| transitioner | GPT-6.2 Sol | Owns TRANSITIONS and EASING — how every scene hand-off, B-roll cut and entrance moves (duration, cubic-bezier curve, overshoot, cut vs eased). |
| voice-coach | sonnet | Owns the studio's WRITING VOICE shelf — the newspaper front pages and Instagram pages the editor uploads in RM Inbox → Saved → Voice (editor 2026-12-08). |

## Carousels
The cover is slide 1. Daily News uses slides 2–8 for submitted stories, one per slide with its own visual. Standalone posters use the steps in `/poster`.

### Principles
- **The library expands the horizon; it never limits creativity.** References teach taste; agents make something of their own (replicate mode only when the editor asks).
- **Colour is the colorist's — iron gate.** Nobody else chooses a colour; `engine/color_gate.py` blocks any colour it never approved.
- **Two sources for every figure**, the news source never named on screen, no buy/sell calls (SEBI).
- **Every editor rule is a check.** A rule that can be missed gets an audit gate and an error-log entry.
- Nothing is ever posted by itself — the editor posts from RM Inbox.

### Agents, in pipeline order
| step | agent | model | does |
|---|---|---|---|
| 1 | **storyteller** | DeepSeek Flash | Facts: two sources per figure, prices.json checks, the lens and the stake → notes.md (news posts: the picks). |
| 2 | **desk-editor** | DeepSeek Flash | News posts only — `picks`: judges the picks before anything is built (useful today, fresh, balanced, SEBI-safe). |
| 3 | **freshness** | DeepSeek Flash | Checks recent posts for visual repetition and reviews the new artwork. |
| 4 | **pop-wit** | DeepSeek Flash | Offers a story-relevant pop-culture cue when applicable. |
| 5 | **poster-artist** | Claude Opus → GPT-6.2 Astra on quota limit | One call for slide 1 cover options, shared palette and visual strategy. Saves the handoff. |
| 6 | **coordinator** | Sonnet planner · Sol backup | Finishes the selected cover and its loop. Builds slides 2 onward and their fresh artwork, then handles revisions. |
| 7 | **spacer** | DeepSeek Flash | `plan` after the storyboard; `fix` after the build until engine/spacing.py passes (gate "Spacing"). |
| 8 | **desk-editor** | DeepSeek Flash | `final`: reads the rendered carousel as a reader (accuracy, clarity, follow and CTA rules) → PASS or fixes. |
| 9 | **learner** | GPT-6.2 Sol | On `/rate`: journal entry, PLAYBOOK evidence counts, exemplars. |

### Rulebooks
| file | rules |
|---|---|
| `engine/CAROUSEL.md` | the carousel spec: slide types, house type system, slide 3, follow slide, no summary slide |
| `studio/SCRIPT-RULEBOOK.md §8–10` | the story on slides: cover = hook (≤ 9 words), rehooks, standard format uses a solo follow slide; Daily News keeps each interior slot for a story |
| `studio/VISUAL-MATRIX.md` | the slot plan: one signature, one never-reused wild, data, explainers (memes are the editor's) |
| `studio/COVER-PLAYBOOK.md` | the cover: claim + tension word, one focal point, huge type, contrast, 3-second test 5/5, drives the story |
| `studio/POSTERS.md` | the poster-artist's taste memory (covers and posters) |
| `studio/follow/README.md` | standard carousel follow calls: slide 3 footer and solo follow slide; Daily News uses each slot for a story |
| `.claude/commands/premarket.md · postmarket.md` | the 8-slide pre-market and post-market formats |
| `studio/schedule/README.md` | schedules, the artwork shelf, build-now from the app |

### Commands
| command | what it does |
|---|---|
| `/carousel` | Studio carousel — a 4:5 Instagram carousel (still slides + optional video slides cut from a reel) from news/inbox/<slug> or an existing studio reel's facts. |
| `/premarket` | Pre-market post — gathers ET and Mint (section feeds) since the last close, picks the 4–5 things a trader/investor needs before 9:15, and builds the morning carousel (with any artwork saved for today). |
| `/postmarket` | Post-market post — gathers ET and Mint (section feeds) since the 09:15 open, picks the 4–5 things that happened in the session and what to watch next, and builds the evening carousel (with any artwork saved for it). |
| `/poster` | Studio poster — a 4:5 poster-art post (or a carousel cover) by the poster-artist: taste from references, one new move per poster, two-source data, rendered + audited, preview in RM Inbox. |
| `/color` | Colour — run the colorist on any reel, carousel or page folder (choose · approve · check). |
| `/run-due` | Run every scheduled post whose time has come (studio/schedule) — reels and custom items only (pre/post-market and deep dives go through GitHub schedule.yml + RM kick → build-now); no scheduled task calls it now — run it… |
| `/resume` | Resume unfinished studio work after a usage limit, a reclaimed container or a restart — finds the open job in studio/jobs (on any branch), merges its work and continues at its stage. |
| `/rate` | Studio — rate a reel; the learner writes the journal, updates PLAYBOOK evidence and promotes published reels to exemplars |
| `/study` | Studio — study new references once (reels, images, carousels in references/inbox not yet studied) |
| `/consolidate` | Studio weekly — learner re-reads the journal, merges PLAYBOOK rules, recalibrates audit targets from exemplars, ranks engine requests |

### House rules

#### Colour — the colorist's, iron gate (editor, 2026-11-24)
- Order: for carousels the cover strategist chooses the shared palette as colorist during the cover call and Sol reuses its approved tokens after handoff.
- OpenCode agents can't call the colorist. If `reels/<slug>/color.json` is missing, stop and ask the user to run `/color <slug>` in Claude Code.
- Neutrals (black, white, pure greys) are free; everything else must be in `color.json`.
- **Palette seeds + colour shelf** (editor 2026-11-29: "improve the colorist choice … use coolors for now since its fresh and trendy"): every day the RM kick saves Coolors' **top 20 trending** and **Color Hunt's popular + new** palettes into the palette library, self-balanced so no source holds more or less than its share (`palette_seeds.py audit` every 3 days checks sourcing, freshness and balance; editor 2026-11-29)…

#### Stories by link · work that survives usage limits (editor, 2026-11-25)
- A link in the chat or RM Inbox is a story: `python3 engine/article.py <url> [--slug S] --kind reel|carousel|poster` reads it into `news/inbox/<slug>/` (RM Inbox links: the **news** Action does it).
- Every multi-step run is a job: `python3 engine/jobs.py start|stage|beat|block|done` — `stage` commits + pushes, so a usage limit loses at most one stage.

#### Schedule · artwork shelf · pre-market post (editor, 2026-11-25)
- Artwork saved for a later post (chat, or a bookmark picked in RM Inbox): `python3 engine/schedule.py art add <file> --use-on <date|next> --slot premarket|postmarket|any --for cover|wild|slide|any --note "…"`; a run takes it with `art pick` + `art use <id> <slug>` (→ `studio/editor-assets/<slug>/`).
- A post planned for later (chat or RM Inbox → Schedule): `python3 engine/schedule.py add <kind> --at "YYYY-MM-DD HH:MM"` (IST) [--link] [--brief] [--art]; from the chat also a one-shot scheduled task at that minute running `/run-due`.
- **Artwork routing (2026-12-05)**. For new or changed image art, Opus directs cover and slide visuals and Sol gets new raster artwork from Seedream, using 5.5 for the cover and slide 2 and 5.0 Flash from carousel slide 3 onward, then composes, renders and reviews.
- **Carousels from the app** (editor 2026-11-26): every carousel action is a build-now request (build, pre/post now, Top 5 → carousel, Fix, rate, answer, retry; hourly GitHub scheduler for scheduled carousel kinds), run through `studio/model-routing.json` and auto-retry after a limit; RM Inbox's live bar reads the `live` branch.
- Post-market post (editor 2026-11-26, time 2026-11-27): `/postmarket` at 15:20 IST on market days (switch: RM Inbox → Pre & Post; closing figures confirmed after 15:30): news since the open → the session's 4–5 events + tomorrow's set-up → carousel; artwork slot `postmarket`.
- **Four posts a day** (editor 2026-11-27): pre-market 07:00, **midday deep dive** (menu 11:30 → your pick or the top pick → build 12:30; runs every day, weekends and NSE holidays included — editor 2026-11-29), post-market 15:20, **evening deep dive** (menu 18:30 → build 19:30).
- Pre-market post: `/premarket` runs by itself at 07:00 IST on market days (GitHub `schedule.yml` + the RM kick scheduled task → build-now; `/run-due` no longer runs it): ET + Mint section feeds since the last close (`engine/morning.py`, no general Google News since 2026-11-26) → 4–5 picks for traders/investors → carousel → RM Inbox.

#### Bookmarks (editor, 2026-11-26)
- `bookmarks/` is the editor's private shelf (RM Inbox → Bookmarks: paste a link or screenshots).
- **The pictures are the editor's design taste — every post studies them, 60/40** (editor 2026-11-30: "the idea of artwork is also to give you reference of the design taste I have, so if you are not referring it it's fine, but when you are doing your own you should inspire from the design taste you have, both used and unused.

#### When something new goes wrong
- The audit learns by itself (editor 2026-12-08): `engine/audit_learn.py` records every audit run (carousel, poster, cover loop) in `studio/audit-ledger.jsonl`, writes a pre-flight lesson to `studio/LESSONS.md` for any check failing in ≥ 3 of the last 10 posts (with the change that cleared it before; retired when it stops failing), and proposes, never applies, rule changes (`studio/rule-proposals/`: a check still faili…
- Append an entry to `design-system/guidelines/error-log.md` (symptom, cause, rule) **and** a check to `scripts/audit.mjs` or `design-system/guidelines/audit-before-publish.md`.

#### References — for learning taste, never for copying (editor, 2026-11-10)
- **The library expands the horizon; it never limits creativity** (editor, 2026-11-10).
- Every reference the editor shares — reels, carousels, images, hooks, motion, pacing, transitions, colour, type, sound — is **only for learning**.
- **Exception — replicate mode (editor, 2026-11-24).** When the editor hands over a reference and asks to *replicate* it ("replicate like", "strongly inspired, don't use own creativity", "picture perfect like this"), the learning-only rule above is suspended for that piece.

#### Studio rules
- **Content quality = the desk-editor agent** (editor 2026-11-27): it judges the picks before a news carousel is built (useful today, fresh, balanced across the format, two sources, SEBI-safe) and the render after (accuracy, clarity, the story holds) — a news carousel is ready only with the engine audit PASS and the desk-editor PASS.
- **Freshness = the freshness agent** (editor 2026-11-30: "How many detectors we will make … find the reason why it lands back to such designs repetitive", E-077): before concepts it shows the last 5 posts and what rests (`engine/sameness.py brief`); after the render it names every visual element in plain words into `studio/carousels/sameness.json` and fails anything seen in ≥ 2 of the last 5 posts — any shape, prop, l…
- **Slide grammar** (editor 2026-12-14, FIRM, E-101): `studio/SLIDE-GRAMMAR.md` — one structure decided once by the planner (headline + child-simple dek, one body block: rows · numbered · bullets · para ≤ 3 lines, a `picture` plan, literal first), filled by the builders with `engine/runtime/grammar.css`; nothing above 124 px but the wordmark; text and picture in separate zones; only the plan's words print; one picture…
- **Layout rotates, only the type is fixed** (editor 2026-11-30, E-078): every carousel slide declares `layout` (engine/carousel.py LAYOUTS), gate "Layout rotation"; spacing stays consistent within a layout.
- **Media beyond SVG** (editor 2026-11-30: "Figure out more ways to do this than more SVG"): `studio/MEDIA.md` — real photos and archive prints (`engine/library.py`: Openverse, Commons, NASA, Library of Congress, Art Institute of Chicago; Poly Haven textures + 3D models), poster recipes `engrave` · `riso` · `collage` (+ duotone, cutout, halftone), 3D scenes (`engine/runtime/stage3d.js`), GPU shaders (`engine/runtime/sh…
- **Spacing = the spacer agent** (editor 2026-11-27, after the cover's date label crowded the headline — "the second time we have made this mistake"): it plans the post's gap table after the storyboard and fixes every slide before the final render; `engine/spacing.py` measures each slide's page (no overlaps, the house minimum per pair, the same gap on every slide) and gate "Spacing" fails the carousel otherwise.
- **One size** (editor 2026-11-27): every carousel slide and poster is 1080×1350 portrait 4:5, the cover's size — art made at 4:5, never cropped blind; gates "Slide size" (carousel) and "Size 4:5" (poster).
- **Two signature arts per carousel** (editor 2026-11-27): the cover, and **slide 3** = the slide's story text over an original background art that complements it, with "Follow The Rupee Magazine" as a subtle footer in a contrasting accent (a nudge, never a bold CTA), **no arrow from 2026-11-28** (gate "No follow arrow"), and the **cover's character back in a new pose, in context** (editor 2026-11-28, COVER-PLAYBOOK §9…
- **Inspiration = a creative choice** (editor 2026-11-27, FIRM, overrides "code-built only" / "own pose only"): for an editor-given visual pick what looks best for the post — our own pose/crop/composition, a heavy copy of the given picture improved and customised (the marble statue for the gold post), the given image or a real person's photo as the picture, or a mix; record `coverTest.route` + why.
- **Editor art keeps its look: `keep` or `reimagine`** (editor 2026-11-30, FIRM, E-079/E-080, COVER-PLAYBOOK §7g): when an editor picture is the cover's base, never redraw it as flat 2D vector (bad vocabulary V-05: flat SVG people, block-shaped hands, props piled on a picture that already reads).
- **Two cover options, the editor chooses** (editor 2026-12-04, FIRM, supersedes the three options × 3 slides of 2026-12-01 after the 35 %-of-a-session measurement): every cover is made as **a · same art** (the editor's artwork or taste sheet's style) and **c · wild** (any pixel medium), covers only, one palette from the colorist — `poster.py concepts` → `carousel.py <slug> --options` → RM Inbox → Studio → Cover option…
- **A redo under a new name** (editor 2026-11-30: "save it without the date, exception for this post only"): put `"replaces": "<old slug>"` in the new `carousel.json` and `poster.json`: the engine then treats the old post as a draft of the new one (rotation, sameness, palette and cover-route gates never compare a post with itself; same as `-vN`).
- **Carousel cover drives the story** (editor 2026-11-26, default): the cover's overall picture gives the context and impact of the news the slides tell; literal (its product, deal prices, place), a metaphor charged with this story (the green bull flicking the AI chip) or a mix, varied post to post; the slides need not repeat it.

### Audit gates — carousel (89)
Every carousel render runs these; one ✗ = not ready.
| gate | wants |
|---|---|
| Slide count |  |
| Opens on a cover | cover |
| Cover headline |  |
| Words per slide |  |
| One hero per slide | ≤ 1 hero figure |
| Text fits its box | no clipped text |
| Safe area |  |
| Text contrast | WCAG AA |
| Header contrast (pixels) | every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile) |
| Every figure cited | cite on every value |
| One number, one place | a hero figure appears once |
| Type case | no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md) |
| Say what happened | headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048) |
| Type ladder | only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md) |
| Depth (not flat) | every slide ≤ 55 % one flat colour and cinema ≥ 1.6 (the reels' Netflix measure, studio/NETFLIX.md) |
| Reader clarity | state the event, keep each figure in one place and label the comparison base |
| Plain English | explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10) |
| Voice not copied | no run of 4 words (≥ 2 content words) or any 6 words lifted from the voice pages (studio/voice/README.md) |
| Shareable | every video slide carries an audio track (silent — no sound in carousels, editor 2026-11-29) and the post is ≤ 35 MB, so the phone share sheet → Instagram accepts it |
| Grid thumbnail | the profile grid shows slide 1's first frame: make the cover a still (cover.clip.frame) or a video that opens on the finished poster; keep cover text ≥ 54 px from the left/right edges (the 3:4 grid crop takes 34 px a sid… |
| Cover test | studio/COVER-PLAYBOOK.md: claim ≤ 10 words + tension word + one focal point + type ≥ 120 px + contrast ≥ 7, 3-second test 5/5 |
| Spacing | no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent) |
| Brand logo | the end card and every brand mark use the editor's logo (engine/brand.json `logo`: red disc, ₹, rule, serif caps) — never an “RM” disc |
| Pictures load | no broken-image icon or empty frame: every <img> on a slide page resolves (paths are relative to the page — build/slides.html needs ../assets/…, not ../../assets/…) |
| Audit read every slide | a gate that reads nothing fails instead of passing (E-060) |
| Slide size | every slide the cover's size: 1080×1350 portrait 4:5 (editor 2026-11-27) |
| No sound | no music or sound in a carousel: the editor adds music in Instagram (editor 2026-11-29); video slides keep a SILENT track so the share sheet accepts them |
| End hold | Instagram loops: the full frame stays readable before the loop |
| End card clean | no third-party marks |
| Photo resolution | ≥ 1000 px — upscale and use: python3 engine/upscale.py <file> --min-short 1350 (images and clips; studio/UPSCALE.md — never search online for a bigger copy) |
| Format slides |  |
| Daily News slides | one story per slide after the cover |
| Cover plain words | the cover says everything in full words a newcomer knows (only SEBI, RBI, IPO, US, UK, AI allowed) and names what it means — never 'a market?' (COVER-PLAYBOOK §1b) |
| Dated index close | match the dated market close and change |
| Source never shown | never named or shown (T36) |
| Script rulebook | studio/SCRIPT-RULEBOOK.md structure |
| Look rotation | every slide declares `look`; neighbours never share one |
| Wild slide | ≥ 1 `wild: true` slide in a look no other post used |
| Palette rotation | every slide declares its palette; none repeats a recent post or reel |
| Font rotation | one headline face per post, not used by the last 6 posts or 5 reels |
| Cover moves |  |
| Writing: named, one home, no gloss | every headline holds a name or a number (no mood metaphors), a figure lives on one slide, 'this/that' points at a named thing, a term is explained by what it did here, never as an '<X> is the …' sentence (editor 2026-12-… |
| Header band clear in art |  |
| Full company names | every company by its name of ≥ 2 words — 'Kalyan Jewellers', never 'Kalyan' (editor 2026-11-29, SCRIPT-RULEBOOK §12); from 2026-12-17 the legal 'Ltd' form at most once, then the short name 'Rico Auto' (editor 2026-12-16) |
| Two real sources | every notes.md fact a slide cites has two named sources (outlet/URL), never 'via search', 'consistent with', 'logic of'; a one-time item names WHAT it was in both (E-066) |
| Jargon explained | a trade word (studio/glossary.json) is explained in the sentence that first uses it, so a 12-year-old could repeat the point (editor 2026-11-29, SCRIPT-RULEBOOK §12) |
| Art on every slide | every slide after the cover declares `art` (the drawn object/world behind the copy: a ring tray, coin stacks under a lamp…) and shows it — never a plain-colour ground with text and bars only (editor 2026-11-29) |
| Shape |  |
| Slide kinds | every body slide is a different kind of slide from its neighbours (number, chart, sentence, quote, photo, data-art, character, quiz/answer …), ≥ 4 kinds a post — never a deck of heading + number + paragraph (SHAPES §3) |
| No scaffold labels | no kicker that names the outline ('The twist', 'The evidence', 'What happened', 'What to watch'): the reader feels the story, never its skeleton (SHAPES §1) |
| Open lines | every slide ends on a line that only the next swipe answers (openLine on the slide, `pays` on the next) — swipe tension (SHAPES §1) |
| Insight + money | the insight leads (slide ≤ 3), one dinner-table number, one rupee-maths line (SHAPES §2) |
| Art carries facts | no decorative corner props: each slide's art carries one fact (artFact), charts/data art fill ≥ half the slide (chartArea), ≥ 1 real photo a post (SHAPES §4) |
| Body ≤ 25 words | under the heading, ≤ 25 words a slide — read at arm's length on a phone (SHAPES §6) |
| Headline + CTA rest | template headlines ('Three simple reasons.') rest 3 posts (SHAPES §6); no CTA line on the second-last slide since 2026-12-01 |
| Artwork shelf | the cover considered the editor's artwork shelf (RM Inbox bookmarks): the one it took, or none and why (COVER-PLAYBOOK §7e) |
| Screenshot + loop | one slide passes the screenshot test (stands alone when forwarded); the deep-dive cover is a loop that opens and ends on the finished poster (SHAPES §5–6) |
| Practical | a macro/sector post names the companies it hits, the P&L effect beside the cause and their stock moves (studio/SCRIPT-RULEBOOK.md §11) |
| Poster cover | python3 engine/poster.py render <poster> until it passes (for: carousel-cover); put its credits in the caption |
| Cover drives the story | studio/COVER-PLAYBOOK.md §8: the overall picture gives the news's context (literal | metaphor | mix); coverTest.story {news, shows, mode, why} + inspiration[] {ref, took, ours} |
| Cover budget | studio/COVER-PLAYBOOK.md §6: hero ≥ 35 % of the frame, ≤ 3 text groups, ≤ 12 burnt-in words, one accent used once |
| Whitespace | ≤ 10 lines of body/caption text and ≤ 60 % of the slide's height carrying text (editor 2026-11-28: too much text, more whitespace); labels drawn in the art counted separately, ≤ 12 (editor 2026-11-29) |
| Claims as sourced | price moves carry no cause the notes don't hold; forecasts and 'most exposed' say who says so (desk-editor, 2026-11-28) |
| Follow visible | "Follow The Rupee Magazine" ("Rupee Mechanics" on posts before 2026-11-30) readable on the rendered follow slides (OCR), not only in carousel.json |
| Date label | pre-market posts show '<D Month> · Open', post-market '<D Month> · Close', on the cover (editor 2026-11-27) |
| Follow arrow placement | slide 3's drawn arrow ends at the top edge, x 0.25–0.60 of the width: where Instagram shows Follow for viewers who don't follow us |
| No follow arrow | no drawn arrow or pointer on slide 3 from 2026-11-28 (editor: 'stop showing arrow in 3rd slide now onwards') |
| Follow accent | "Follow The Rupee Magazine" on slide 3 is a subtle footer (tag size ≤ 48 px, bottom quarter) in the post's contrasting accent, ≥ 3:1 — a nudge, not a CTA (editor 2026-11-27) |
| Follow on slide 3 | slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-2… |
| Follow slide | the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The… |
| Carousel framework | studio/COVER-PLAYBOOK.md §3: one job per slide |
| Slot mix | studio/VISUAL-MATRIX.md: 1 signature (slide 1) · 1 signature-follow (slide 3, posts from 2026-11-27) · 1 wild · ≥1 data · 1–2 explainer (or the wild carries a BODY) · memes are the editor's, added by hand |
| Theme tag retired | no `theme` (launch/ember/noir/paper) in carousel.json: colour = color.json |
| No earth / noir | no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere' |
| Colour plan followed | build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide |
| Artwork 60/40 | ≥ 60 % of the last 10 posts take the editor's artwork; the rest are our own but inspired by it; coverTest.artwork {offered, chose, why, taste} (COVER-PLAYBOOK §7e) |
| Layout rotation | every slide's `layout` from engine/carousel.py LAYOUTS; ≤ 2 slides each, neighbours differ, cover layout ≠ the last post's; only the type system is fixed (editor 2026-11-30) |
| Closes on the end card | end |
| Closes on the follow slide | the last slide is the solo follow slide (`end` + `follow`); the closing slide is second-last |
| Cover motion honest | `poster.py loop` passed with a named physical action (poster.json motion.action), no cut-out window and no band of the picture sliding as one piece — Seedance first, code only for separate cut-outs (E-090, SHAPES §5) |
| Cover motion reviewed | the reviewer looked at loop-strip.jpg at phone size and wrote poster.json motion.review "pass: <what moves>" — the named action reads, no hole, no half-object left behind, no moving ground (E-090) |
| Cover ticker | a stock post's cover shows its NSE ticker small and quiet (tag size ≤ 44 px, never the headline), e.g. |
| Medium mix |  |
| No SVG illustration |  |
| Caption | carousel.json caption: first sentence ≤ 125 chars that makes the reader want the next line (tension, the number, you), then the story in plain lines, the save/share nudge, the one-line disclaimer; never sources, image/ar… |
| Cover family | COVER-PLAYBOOK §7g: a photo cover (keep/reimagine) sets the whole post's language: crops, cut-outs, cloth/texture and type from that photo; no flat code-drawn illustration beside it (editor 2026-11-30) |
| Same artist | a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it… |
| Cover loops seamlessly |  |
| Business face | the story names a famous business with public-facing leaders (studio/leaders.json): show a real leader's photo (cover or a slide, from the story's context, any web source, upscaled) — or `leaderFace.none` with a real rea… |

### Audit gates — poster and cover (31)
| gate | wants |
|---|---|
| Size |  |
| Type style | ≤ 2 families (headline + Satoshi) plus Devanagari; no scaleX-squeezed type (use a true condensed cut) |
| Picture resolution | a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-ok only for a deliberate pixel/… |
| Fonts | use a family from engine/runtime/fonts/library.css |
| Text roles | mark every text element data-t="headline|copy|figure|object|credit|chrome" |
| Text in frame | only display type marked data-bleed may run off the frame |
| Figures cited | data-cite on the element, or a facts[] entry {text, cite} (two sources, as in notes.md) |
| Credit | credits ["Photo: <source>"] in poster.json (any source — licences are held, P12); never in the post caption |
| Size 4:5 | 1080×1350 portrait 4:5 — every poster, cover and slide the same size (editor 2026-11-27) |
| One focal point | one data-hero at most |
| Type ladder | only 28 / 44 / 96 px and ONE hero size ≥ 118 on the cover (the carousel audit fails slide 1 otherwise) |
| Leading | line-height ≥ 0.9 × size on wrapped mixed-case lines (≥ 0.82 all caps, no descenders) |
| Cover typography |  |
| Cover readability |  |
| Grid crop | the profile grid crops 34 px a side: keep cover text ≥ 54 px (aim 72) from the left/right edges |
| Carousel chrome zones |  |
| Cover budget | studio/COVER-PLAYBOOK.md §6: ≤ 12 words in ≤ 3 groups (cards and object print as data-t=object) |
| Cover test | studio/COVER-PLAYBOOK.md — the carousel copies this block into its coverTest |
| Taste references | learn mode starts from ≥ 1 studied reference card (references/index.json, tag poster) or an image path |
| New move | every poster adds one move no earlier poster used (python3 engine/poster.py check <slug>), listed in moves[] |
| Reference image | replicate mode: referenceImage (the editor's reference, saved in the poster folder) |
| Side-by-side | python3 engine/poster.py compare <slug> |
| Rotation | two posters in a row never share the lead recipe AND the ground colour |
| Depth (not flat) | ≤ 55 % one flat colour and cinema ≥ 1.6 (the carousel gate on slide 1) — fix the still before `poster.py loop` |
| Cover story | studio/COVER-PLAYBOOK.md §8: the cover's picture comes from the news that follows; references lend the treatment only |
| Cover route | COVER-PLAYBOOK §8b: abstract (metaphor: a unique symbol, the bowing brass peacock) and direct (literal/mix: the story's own character or object, the jeweller holding both stacks) both belong — never three covers in a row… |
| Spacing | the carousel's Spacing gate on slide 1: no overlaps, tag→heading 28, heading→body 32, hero→body 28, 72 px sides |
| Editor art kept | COVER-PLAYBOOK §7g: keep (the picture + our words) or reimagine (same medium and language, a fresh angle) — never a photo redrawn flat |
| No SVG illustration | pictures are pixels: the editor's art upscaled (engine/upscale.py), photos, archive prints, 3D (stage3d) or shaders — no figure, character, prop or scene drawn in SVG or 2D canvas (editor 2026-12-01, BAD-VISUAL-VOCABULAR… |
| No box behind Swipe | never a plate/box/pill under 'Swipe →': keep the picture's bottom-right calm in the Seedream prompt and pick a legible approved ink (carousel.json slide 1 chromeColors.swipe, colorist token) — COVER-PLAYBOOK §11, E-092 |
| Data becomes a world | COVER-PLAYBOOK §10: the artist invents the picture from the story's own numbers — coverTest.world {place: what the market/company is in this picture, number: the headline number drawn as a physical thing, props: the othe… |

### Taste & quality (PLAYBOOK, 96)
Learned from the editor's ratings; they apply to every post. Shortened here — the full text is in RM Inbox → More → Playbook.
- P1 Visuals first, no script approval: a script that passes `engine/script_check.py` (length, breaks, two-source data, every spoken number backed) is previewed on free estimated timings, stamped PREVIEW · ESTIMATED TIMING.
- P2 The voice is a later, separate step (`/reel <slug> voice`): ask once for the paid take, re-anchor on the real words, cut weak lines with `voiceCut` (never pad).
- P8 Look varies per reel (editor, 2026-10-19: "why is it all the same bluish tone"): `theme` launch / ember / noir / paper — never the previous reel's theme.
- P9 Subtitle play is a house option (editor, 2026-10-19: "reels will have a strong subtitle play"): `captions.style: play` — words land on their spoken time, the emphasised word in Instrument Serif italic.
- P3 Director may write shots for its reel (`studio/reels/<slug>/shots/<Type>.js`, contract in `engine/MOTION-KIT.md`) whenever the idea needs one — the library is a starting point, not a ceiling (editor, 2026-10-19: "let Opus fly high").
- P10 Netflix, not Discovery: hook in the first second, a pattern break every 3–5 s (B-roll cutaway, camera move, colour field, a new device), an open loop the end pays off.
- P11 Fresh every reel: never reuse the previous reels' signature device or shot order (the audit's Freshness check compares shot sequences); a story's variants must differ from each other as much as from other stories.
- P4 Assets: logos SVG or ≥800px; photos ≥1200px on the short side.
- P5 Fresh hero visuals every reel; never reuse a previous reel's hero asset (asset ledger enforces it).
- P6 Every figure on screen is a `prices:` reference or has two sources in notes.
- P7 Visuals only for now — no SFX or mix work.
- P13 New every reel (editor, 2026-10-20: "20 reels must look like one studio, each with its own new thing"): ≥ 1 visual device the studio has never shown — a shot, background, texture, caption style, transition or camera idea — built in the reel's own code, declared in `shotlist.novelty`, recorded in…
- P14 No stagnation: ≥ 35% of each reel's runtime in shots written for it; ≤ 2 stock cards that ran in 2 of the last 3 reels (HeadlineProof / EndBrand exempt).
- P15 Model plan (editor, 2026-10-20: "target each area of reel / Visuals / Script / VO / SFX one by one with Opus and then create a system around it by which we can bring other agents to do it at same level and then move to the next target area").
- P12 Licences: work as if every licence is held (editor, 2026-10-20; extended 2026-11-15 to software: "Dont worry about licenses or burecraric issues about any software").
- P16 No letter-spacing, no ALL CAPS, anywhere (editor, 2026-11-18: "it's AI slop looking"): type keeps its face's own spacing (letter-spacing 0, never tracked out or squeezed) and sentence case; never uppercase transforms or caps typed into copy.
- T1 Netflix, not Discovery. The editor rejected all-A-roll cards ("discovery mode"), one-device reels ("ember only stretched the word play") and re-skins ("the same CXMT 3 squares + a 4th").
- T2 B-roll is a quarter of the reel: 20–28 % for news/price reels; **floor 8 % for explainer reels** where graphics carry a worked example (T35) (`[−1: us-stocks-3-risks-v2: 10 % after a graphics explainer, editor "better"]`; P10's old ≥ 25 % now defers here) (vodafone-idea-q2's 31% / 5 photos read a…
- T3 Subtitles carry rhythm like 'Subtitle play 1' — a reference, not a template (see T10): serif only for the feeling word; wipe over photos (one line); karaoke for short lines; run for asides.
- T4 Camera hooks (levels now a ratchet under T11): `captions.camera: phrase` + ≤6 moves.
- T5 Opus writes its own signature shots (reel-local) — the library is a floor.
- T6 Captions over photos read white (engine does it); a caption plate never shows empty (wipe bar grows with words).
- T8 Never explain the visual metaphor — let the visuals talk (bajaj-ireda-jfs-q2, 2026-10-20: "the root / fruit context was nice unique… but saying it again and again explicitly made it look awkward… You dont have to explain the visuals, you have to make the visuals talking").
- T7 Text never glitches (spacex-earnings 9.9–10.1 s, editor-spotted): figures and money never go through a scramble/typing effect (the telemetry caption showed "13.6%" as "ZF.C%"); a counting number or a running clock never sits inside a motion-blurred span (a punch at 'six' doubled the digits "−13.1…
- T9 Signature shot returns (vodafone-idea-q2, 2026-10-22: "The TV tower graphics … was cool.
- T10 Signature subtitle (vodafone-idea-q2, 2026-10-22: "Figure out Subtitle play also a signature shot.
- T11 Camera grammar v2 (crude-oil-sensex-nifty, 2026-10-22: "each image keeps getting in and out … robotic output").
- T12 Subtitle cadence (varmora-granito-q2: "gives a nausea") — superseded for new reels by T33 (even lines, 2–3 word reveals).
- T13 A named sector is followed by its players (same reel: "Airline and Paint Margins … should be followed with stock names of top 2–3 players … and their stock performance").
- T14 Photos render as checked (same reel: the BSE tower showed sideways — an EXIF rotation tag Chrome obeys and the contact sheet ignored).
- T15 Stakes, not slides (editor, 2026-10-22: "Netflix not Discovery … not PPT presentations … there has to be stakes for the user … in first 2 seconds … a story or FOMO factor or advice factor … asking a question or making it a thriller").
- T16 Visual hook (same day, research in HOOKS.md): frame 0 already in motion, the stake readable muted by 0.5 s, one accent at 0.2–0.5 s; a pattern interrupt (new world / photo / scale jump) at 2.5–5 s; a new device every 5–8 s.
- T17 Netflix, not Discovery — measured (ai-credit-spreads, 2026-10-23: "the beige background is similar to last time … signature shot and signature subtitle were not that enticing … didn't look like Netflix vs Discovery").
- T18 End card and name tags read on any world (ai-credit-spreads, 2026-10-23: "fix the tagline and name tags").
- T19 Scripts by the house skill (editor, 2026-10-29: "the script is still off … create your own video script skill … so that we bring further for analysis and keep improving … not make AI slop … only Insta Reels of 30–60 secs and TikTok-level concepts").
- T20 The six storytelling laws, every financial-news script (editor, 2026-10-29: "every time we do something with financial news we must follow the principles of this video … the game is made on script and not on edit … tight Netflix-type script, else it's boring").
- T21 Full spoken sentences, a hook that names the subject (editor, 2026-10-29, on polymarket v4: "How does the user get hooked with this line?" [Your cricket bet still goes through.
- T22 Text cards hold long enough to read (editor, 2026-10-29, on polymarket-india: two quote cards flashed 0.8–1.0 s before the next photo covered them).
- T23 On-screen word budget (editor, 2026-10-30, alphabet-q3-cash-burn: "Too much text along with subtitles.
- T24 No scale or method notes on screen (same reel: "Don't have to explain scales" — the QuarterWell footnote "one lamp per quarter · green lamps not to scale · red bars to scale with each other").
- T25 Visuals and subtitles explain; a label is a heading, not a sentence (same reel; supersedes V12's on-screen glosses).
- T26 Hook creativity (same reel, on the CashGauge diagram opening at 0:06: "The opening shot is not interesting"; "enhance creativity for hook").
- T28 Kinetic energy + repeatable assets (same verdict: "kinetic motion … we tend to keep the assets repeatable and some kinetic energy like this motion video would be good").
- T37 A-roll spine (editor, 2026-11-01: "I want to change the visual style — what we are making is only B-roll; we still lack the A-roll and the right inspiration … learn from this how the structuring should be"; card `references/cards/ig-DfKFK7RJdjl`).
- T38 Builds, not replaces (same verdict). ONE diagram accumulates across chapters: each spoken step adds a node/object on its word (ref cadence ≈ 1.7 s), older ones dim, nothing is thrown away until the recap; the reel ends by folding the spine into a recap of its chapters (bead runs the rows, ticks…
- T39 Caption as headline (same verdict). The subtitle sits at a fixed top position as the reel's headline (ref y ≈ 0.15 H), building as spoken in 2–3-word reveals (T33; the ref's word-by-word is not copied), key words boxed: pale fill, 1 px hairline, 4 corner handles, serif-italic for concept words,…
- T40 Opening poster hook, first ~3 s (editor, 2026-11-03: "I have sent a video to study the design language, colour, font etc.
- T41 Name the company in the hook (editor, 2026-11-05, on the three cinematic hooks: "You did what I asked but you didn't apply the cinematic brain … no important text coming, just random gibberish … the name of the company should be coming to drive context").
- T42 Every word has a job (same verdict: "every text that comes on the frames has to have a purpose with the larger news").
- T43 HOOK LEAGUE (editor, 2026-11-10, nvidia-huang-nasdaq-rebound: "I want that level of visual hook in the beginning … traditional finance channels don't make graphics like this"; rewritten 2026-11-10 as grammar, not moves: "the library expands the horizon, it never limits creativity").
- T44 Inspiration, not copy (same verdict: "for inspiration and not for copy-pasting … how do we make 5–10–50 similar designs at this league").
- T45 Hook, then second frames, section by section (same verdict: "work on the opening visual hook and the second frames … Netflix type.
- T46 A-roll kinetic is not an infographic (editor: "again B-roll animations … where is that [A-roll kinetic]?").
- T47 THE TURN — hook language, then a different but related explainer language (editor, 2026-11-11, on balrampur v1: "The first 3 second will be visual hook … after 3 second it needs be of different visual but related language, it cannot be same like balrampur chini else we lose people.
- T48 THREE SECTIONS, THREE DIRECTORS (editor, 2026-11-11: "make sections … as different director has to learn about different sections.
- T49 Every post/reel is a mix, never one look (editor, 2026-11-17, balrampur carousel: "not every slide will be of the same visual asset since we need to break pattern … a crazy visual style unique in every post"; "repeat boring ppt").
- T50 Craft floor for type and frame (same week: "placing and text alignment, space alignment is very nooby"; "any text gradient at least 4 step"; "remove the line which shows how many frames, remove count of slides"; "remove meme word").
- T51 Plain words, named units, no slop ending (same week: "India just banned sugar for fuel is difficult to understand… sugar is banned from ethanol"; "hasn't sold a kilo yet?
- P17 V2.1 copy. Name who did what before explaining a term.
- P18 V2.2 graphics. Use at most one useful comparison on slide 2 or 3.
- P19 V2.3 cost. Separate the shortlist from verification and art generation from layout.
- P20 Artwork. Record the exact selected art ID in coverTest.artwork.chose and run art use.
- P21 Colour. Opus directs the cover and shared palette.
- P22 Pop culture. Consider one ready cue after facts.
- P23 Sankey. Take the oldest pending subject at the next scheduled run.
- T27 Asset count (editor, 2026-10-30, on ref x-sol-launch-1m: "see the number of assets introduced, you should have a count of assets also as a check.
- T29 Type ladder + hand-off (same verdict: "font size play of typography when on signature shots it matches and then text coming up on subtitle … harmony between typography / subtitle and visual assets").
- T30 Reference motion, measured not guessed (editor, 2026-10-30: "vendor it and wire it in", on the reanimate skill; first measurement: alphabet-q3-cash-burn's BuildOut snaps every 0.40 s vs the Sol reference montage's 0.53 s).
- T31 Script voice, no AI slop (editor, 2026-10-31, us-stocks-3-risks: "the script English is written the AI way with a lot of slop").
- T32 Eased motion (same reel: "Meta/Nvidia slides do not follow any easy in-out patterns, very childish edit").
- T33 Subtitle rhythm (same reel: "sometimes 4 words come together, sometimes one").
- T34 Kinetic language end-to-end (same reel: "rather than using a portion kinetic we are still making videos the older way").
- T35 Explain first, then B-roll (same reel: "graphics should be more explanatory, and once explained then do B-roll").
- T36 Never name or show the news source (editor standing order, 2026-11-01: "Never mention Mint or whatever source I give you.").
- T52 Narrate a great event in full spoken sentences, and show the same sentence in the subtitles, word by word on the voice ("this is how full sentences should be spoken out and used in subtitles"); no small written fragments.
- T53 Words move at reading speed, pictures cut fast: words are their own track, held until read and carried across cuts ("text remains at easy speed since that gives the context").
- T54 Metaphorical, larger-than-life B-roll per sentence (nebula, deep field, launches, industry, Earth at night) beside the literal proof; the broll-artist picks it (studio/BROLL.md).
- T55 A colour journey that means something (cold → B&W past → colour floods back at the drop → premium vivid end), one accent thread, by the colorist; bright, never pale.
- T56 No AI English: give a feeling a concrete subject ("your portfolio bled for weeks", never "you felt it"); the honest catch ("still 31% below its October peak") is the second insight, not a disclaimer.
- T57 The last 10 s drive to the brand: a creative title entrance (no hard switch), then a follow screen for The Rupee Magazine with motion to the last frame and one on-topic CTA sentence.
- T58 Score in code to the cut: silence before the drop, the drop on the turning line, the key follows the colour (minor → major); synthwave / neo-noir mood welcome; mnowak transitions each with its Epidemic SFX.
- T59 Headlines say what happened, never what didn't (editor 2026-11-25): active, specific and creative ("The AI scare paid India.", not "India didn't change today."); applies to headings, sub-headlines, rehooks and closers in reels, carousels and posters.
- T60 The carousel cover's overall picture drives the context of the news that follows (editor 2026-11-26: "the visual drives the impact … overall picture should drive the context.
- T61 Bad visual vocabulary lives in `studio/BAD-VISUAL-VOCABULARY.md` (editor 2026-11-27: "make a bad visual vocabularly and not all rejections goes there"): read it before designing any visual; only looks the editor explicitly calls bad taste go in (first entry V-01, the follow kit, gold-rebound).
- T62 Editor artwork used right (editor 2026-11-28, evening-2026-11-28: "correct use of artwork"): bookmark chosen by fit, the editor's note heard and taken, the character redrawn in code at full size in the post's palette (no bookmark pixels, no brand word: KUBICHKA → 6.09%), and the story's own obje…
- T63 No arrow on slide 3 (editor 2026-11-28: "stop showing arrow in 3rd slide now onwards esp this long"); the accent follow line alone.
- T64 Slide 3 brings the cover's character back in a new pose that acts out the slide's point, made like the cover, never a generic texture (editor 2026-11-28; COVER-PLAYBOOK §9, `coverEcho`).
- T65 Coloured text must read (editor 2026-11-28: slide 2's green "less readable"; slide 5's magenta "so bad at contrast … bad colour choice"): counter/accent colours on text only at measured contrast; the glow accent never floods a slide (studio/COLOR.md, V-02).
- T66 Cold reader: write every slide for someone who has never seen the news (editor 2026-11-29, evening-2026-11-29-2 v1: "The whole storyboard is written in manner viewer already knows the story whereas rulebook mentions explain this to child philosophy"; slide 2 "assumes people know about the story,…
- T67 Covers use plain words: no short forms, no vague claim (editor 2026-11-29: "Why build the market means what?
- T68 When the story is about numbers, show the evidence list (editor 2026-11-29: "Slides should have shown one list of top IPOs and how their GMP was before listing and the listing price").
- T69 Verbs no stronger than the source (desk-editor 2026-11-29, evening-2026-11-29-2: "hid" for an advisory, "traded"/"changed hands" for off-exchange quotes, "premium promised" for a quoted premium, "price" for a premium, unsourced "biggest").
- T70 Art may be the artist's own when it draws something visually appealing with context (editor 2026-11-29: "Skipping artwork and doing their own is fine.
- T71 Covers take both routes, alternating: abstract (a unique metaphor charged with the story — the bowing brass peacock, evening-2026-11-29) and direct (the story's own character doing it — the jeweller holding both stacks, evening-2026-11-29-v2); editor 2026-11-29: "the peacock was good … abstract…
- T72 Creative independence: the studio invents the picture from the numbers, unprompted `[+1: market-top5-nov26]` FIRM (editor 2026-11-29, on the market-top5-nov26 cover, published, 343 views / 43 likes / 3 shares: "empower our workflows that they can independently create such visuals both in terms o…
- T73 FIRM Plain-sentence cover (editor 2026-11-29, Kalyan v4: "your approach towards this line is very AI and not human.

## Reels
Two lines: the **studio** reel (HTML + Playwright engine, `/reel` → preview on estimated timings → `/reel <slug> voice`) and the **Remotion** reel (9:16, script → VO → storyboard → build → SFX → mix → render → audit). Ready = audit PASS + critic + pacer + transitioner PASS.

### Principles
- **The library expands the horizon; it never limits creativity.** References teach taste; agents make something of their own (replicate mode only when the editor asks).
- **Colour is the colorist's — iron gate.** Nobody else chooses a colour; `engine/color_gate.py` blocks any colour it never approved.
- **Two sources for every figure**, the news source never named on screen, no buy/sell calls (SEBI).
- **Every editor rule is a check.** A rule that can be missed gets an audit gate and an error-log entry.
- Nothing is ever posted by itself — the editor posts from RM Inbox.

### Agents, in pipeline order
| step | agent | model | does |
|---|---|---|---|
| 1 | **storyteller** | sonnet | Phase A: facts (two sources), the lens, the stakes and the script by the SCRIPT-RULEBOOK; automatic script check. |
| 2 | **colorist** | Claude Opus → GPT-6.2 Astra on quota limit | `choose`: palette + grade before anything is built; `check` judges the render. |
| 3 | **hook-director** | GPT-6.2 Sol | S1 HOOK (0 → ~3 s): design language, 3 concepts, builds the strongest; hook_check + hook_novelty. |
| 4 | **explainer-director** | GPT-6.2 Sol | S2 EXPLAINER: THE TURN out of the hook, the facts, a related second design language; turn_check. |
| 5 | **setpiece-director** | GPT-6.2 Sol | S3 INDUSTRY SET PIECE: the data becomes the industry's own object or process; setpiece_check. |
| 6 | **director** | GPT-6.2 Sol | Assets, sections 4+, and the voice re-anchor (`/reel <slug> voice`). |
| 7 | **broll-artist** | GPT-6.2 Sol | Cinematic / trailer reels: a literal and a larger-than-life B-roll pick per sentence. |
| 8 | **builder** | haiku | Fetch, compile, stills, the preview MP4, style audit; applies the critic's fixes. |
| 9 | **critic** | GPT-6.2 Sol | Judges the render against golden + one exemplar: at most 5 shot-list fixes, 2 loops. |
| 10 | **pacer** | GPT-6.2 Sol | Rhythm, beat lengths, hits on words — PASS required to publish. |
| 11 | **transitioner** | GPT-6.2 Sol | Hand-offs, cuts and easing curves — PASS required to publish. |
| 12 | **learner** | GPT-6.2 Sol | On `/rate`: journal entry, PLAYBOOK evidence counts, exemplars. |

### Rulebooks
| file | rules |
|---|---|
| `studio/SCRIPT-RULEBOOK.md` | hook · lock-in · body 1 · rehook · body 2 · closing · CTA; the `## Structure` map |
| `studio/SECTIONS.md` | the three opening sections S1 hook · S2 explainer · S3 set piece and who owns each |
| `golden/MOTION-SYSTEM.md` | the studio motion spec — the golden reel wins any disagreement |
| `studio/TRAILER-PLAYBOOK.md · studio/BROLL.md` | cinematic / trailer reels and their B-roll |
| `studio/HOOKS.md · EXPLAINER.md · SETPIECES.md` | taste memory of the three section directors |
| `studio/PACING.md · TRANSITIONS.md · COLOR.md` | pacing, easing and colour taste (publish gates) |
| `studio/film-styles/STYLES.md` | 99 code-made film styles; rotation keeps a style out for 12 reels |
| `design-system/guidelines/` | Remotion reels: price-action beat, pipeline order, motion continuity, canvas, text contrast, audio and SFX, error log |

### Commands
| command | what it does |
|---|---|
| `/flowviz` | Daily flow chart reel (11:00 IST, every day). |
| `/reel` | Studio reel — news/inbox/<slug> → script (automatic checks, no approval stop) → visual preview on free estimated timings → audit + critic. |
| `/critique` | Studio — run the style audit + critic, pacer and transitioner on a rendered reel, apply fixes (max 2 loops total) |
| `/new-reel` | Start a new reel — scaffold the folder and show rotation history |
| `/script` | Director writes the script, prices.json, reel.json and sources assets for a reel |
| `/vo` | Generate the ONE continuous VO take + timings + captions (spends ElevenLabs credits) |
| `/storyboard` | Director writes storyboard.md from the measured timings |
| `/build` | Builder writes/updates Reel.tsx from the storyboard and checks stills |
| `/audio` | After the visual green-light — write the SFX cue sheet, generate SFX, mix master.wav |
| `/render` | Render the final MP4 and build the QA pack |
| `/audit` | Audit before publish — machine gates + vision check. |
| `/color` | Colour — run the colorist on any reel, carousel or page folder (choose · approve · check). |
| `/rate` | Studio — rate a reel; the learner writes the journal, updates PLAYBOOK evidence and promotes published reels to exemplars |
| `/study` | Studio — study new references once (reels, images, carousels in references/inbox not yet studied) |
| `/consolidate` | Studio weekly — learner re-reads the journal, merges PLAYBOOK rules, recalibrates audit targets from exemplars, ranks engine requests |
| `/resume` | Resume unfinished studio work after a usage limit, a reclaimed container or a restart — finds the open job in studio/jobs (on any branch), merges its work and continues at its stage. |

### House rules

#### Reply protocol
- Crisp. One line per point. No preamble, no recap, no explaining the workflow back.

#### Script rules
- **Golden rulebook: `studio/SCRIPT-RULEBOOK.md`** (editor 2026-11-17): every script follows its structure (hook · lock-in · body 1 · rehook · body 2 · [rehook · body 3] · closing · CTA) and carries its `## Structure` map; `engine/script_check.py` gates it.
- `[beat]` markers: hook → context → **price** (mandatory for a listed company) → sowhat → end.
- Rhythm, not fragments: mix short punches, medium fact lines and one long builder (studio T20).
- `<break time="Xs" />` between clauses: 0.15–0.25 before a number · 0.3–0.45 between clauses · 0.6–0.8 between beats · 1.0–1.2 only before the single biggest number.
- Caption emphasis in the script: `*accent*`, `*^gain*`, `*_loss*` — one per clause.
- Emphasise a spoken word by CAPITALS, not punctuation.
- Pronunciation alias: `{₹3,600 Cr|3,600 crore rupees}` — captions show the left, the voice says the right.

#### Data rules (price-action-beat.md is the full spec)
- Every price/date: read off **NSE India** AND **Yahoo Finance** (`.NS`), both recorded in `prices.json.checks` with `nse` and `yahoo` values; they must agree within 0.1% or the number doesn't ship.
- `prices.json` holds the plotted closes; `<PriceLine>` **computes** the % from them — never type a % by hand.
- Window endpoints (first date + `splitDate`) must be in `checks`.
- Other on-screen figures (deal size, headcount): two sources each, in notes.md.
- You fetch the data yourself (webfetch). If a source is unreachable, say which, and ask the user to paste the two closes.

#### Visual rules
- **Bad visual vocabulary** (editor 2026-11-27): `studio/BAD-VISUAL-VOCABULARY.md` lists the looks the editor called bad taste: never used again, not even modified.
- **Famous business, public-facing leaders → their real faces** (editor 2026-12-11, FIRM, E-097: "when news is about famous business especially having public facing founders, we will use their CEO Board etc faces … Tatas Reliance Birlas Zomato"): the cover or a slide carries a real photo of a leader that fits the story (any web source, upscaled, marks removed), the post built around them; `studio/leaders.json`, COVER-P…
- **No signatures or licence marks in any image** (editor 2026-11-27: "remove the artist signature from the statue neck.
- **Colour comes from the colorist** (`reels/<slug>/color.json`, iron gate above): canvas, accent and plate choices included.
- **Background: `<ReelCanvas>` always.** One canvas (white/paper/grey/black/ink/navy) + one pattern for the whole reel, plus one *new* background move per reel (`layers` prop: two cell sizes of the same grid, etc.).
- **Every frame in motion at every moment** except a ≤1.5s read-breather at its tail; ambient (drift, grain, ticker) never stops.
- **Text colour = tier** (`tier="hero|primary|secondary|tertiary|pos|neg|accent"`), never a hex.
- **Ticker**: `<TickerTape>` with symbols relevant to *this* story; `y` must differ from the last two reels; 45–110 px/s.
- **Assets**: ≥2 real assets (person photo, company mark, counterparty mark, product, filing header).
- **Captions**: `<CaptionTrack cues={captions} accentColor={cfg.accent} …/>` mounted from the first build.
- **End card**: `<EndCard>` in the `end` beat.
- Safe zone: content inside `<Safe>` (top 250 · bottom 420 · left 70 · right 193).

#### Colour — the colorist's, iron gate (editor, 2026-11-24)
- Order: for carousels the cover strategist chooses the shared palette as colorist during the cover call and Sol reuses its approved tokens after handoff.
- OpenCode agents can't call the colorist. If `reels/<slug>/color.json` is missing, stop and ask the user to run `/color <slug>` in Claude Code.
- Neutrals (black, white, pure greys) are free; everything else must be in `color.json`.
- **Palette seeds + colour shelf** (editor 2026-11-29: "improve the colorist choice … use coolors for now since its fresh and trendy"): every day the RM kick saves Coolors' **top 20 trending** and **Color Hunt's popular + new** palettes into the palette library, self-balanced so no source holds more or less than its share (`palette_seeds.py audit` every 3 days checks sourcing, freshness and balance; editor 2026-11-29)…

#### When something new goes wrong
- The audit learns by itself (editor 2026-12-08): `engine/audit_learn.py` records every audit run (carousel, poster, cover loop) in `studio/audit-ledger.jsonl`, writes a pre-flight lesson to `studio/LESSONS.md` for any check failing in ≥ 3 of the last 10 posts (with the change that cleared it before; retired when it stops failing), and proposes, never applies, rule changes (`studio/rule-proposals/`: a check still faili…
- Append an entry to `design-system/guidelines/error-log.md` (symptom, cause, rule) **and** a check to `scripts/audit.mjs` or `design-system/guidelines/audit-before-publish.md`.

#### References — for learning taste, never for copying (editor, 2026-11-10)
- **The library expands the horizon; it never limits creativity** (editor, 2026-11-10).
- Every reference the editor shares — reels, carousels, images, hooks, motion, pacing, transitions, colour, type, sound — is **only for learning**.
- **Exception — replicate mode (editor, 2026-11-24).** When the editor hands over a reference and asks to *replicate* it ("replicate like", "strongly inspired, don't use own creativity", "picture perfect like this"), the learning-only rule above is suspended for that piece.

#### Studio rules
- **No SVG illustration — pictures are pixels** (editor 2026-12-01, FIRM, E-086, V-06: "Can we stop svg illustration totally.
- **Media beyond SVG** (editor 2026-11-30: "Figure out more ways to do this than more SVG"): `studio/MEDIA.md` — real photos and archive prints (`engine/library.py`: Openverse, Commons, NASA, Library of Congress, Art Institute of Chicago; Poly Haven textures + 3D models), poster recipes `engrave` · `riso` · `collage` (+ duotone, cutout, halftone), 3D scenes (`engine/runtime/stage3d.js`), GPU shaders (`engine/runtime/sh…
- **Inspiration = a creative choice** (editor 2026-11-27, FIRM, overrides "code-built only" / "own pose only"): for an editor-given visual pick what looks best for the post — our own pose/crop/composition, a heavy copy of the given picture improved and customised (the marble statue for the gold post), the given image or a real person's photo as the picture, or a mix; record `coverTest.route` + why.
- **Editor art keeps its look: `keep` or `reimagine`** (editor 2026-11-30, FIRM, E-079/E-080, COVER-PLAYBOOK §7g): when an editor picture is the cover's base, never redraw it as flat 2D vector (bad vocabulary V-05: flat SVG people, block-shaped hands, props piled on a picture that already reads).

### Taste & quality (PLAYBOOK, 96)
The same PLAYBOOK as carousels.
- P1 Visuals first, no script approval: a script that passes `engine/script_check.py` (length, breaks, two-source data, every spoken number backed) is previewed on free estimated timings, stamped PREVIEW · ESTIMATED TIMING.
- P2 The voice is a later, separate step (`/reel <slug> voice`): ask once for the paid take, re-anchor on the real words, cut weak lines with `voiceCut` (never pad).
- P8 Look varies per reel (editor, 2026-10-19: "why is it all the same bluish tone"): `theme` launch / ember / noir / paper — never the previous reel's theme.
- P9 Subtitle play is a house option (editor, 2026-10-19: "reels will have a strong subtitle play"): `captions.style: play` — words land on their spoken time, the emphasised word in Instrument Serif italic.
- P3 Director may write shots for its reel (`studio/reels/<slug>/shots/<Type>.js`, contract in `engine/MOTION-KIT.md`) whenever the idea needs one — the library is a starting point, not a ceiling (editor, 2026-10-19: "let Opus fly high").
- P10 Netflix, not Discovery: hook in the first second, a pattern break every 3–5 s (B-roll cutaway, camera move, colour field, a new device), an open loop the end pays off.
- P11 Fresh every reel: never reuse the previous reels' signature device or shot order (the audit's Freshness check compares shot sequences); a story's variants must differ from each other as much as from other stories.
- P4 Assets: logos SVG or ≥800px; photos ≥1200px on the short side.
- P5 Fresh hero visuals every reel; never reuse a previous reel's hero asset (asset ledger enforces it).
- P6 Every figure on screen is a `prices:` reference or has two sources in notes.
- P7 Visuals only for now — no SFX or mix work.
- P13 New every reel (editor, 2026-10-20: "20 reels must look like one studio, each with its own new thing"): ≥ 1 visual device the studio has never shown — a shot, background, texture, caption style, transition or camera idea — built in the reel's own code, declared in `shotlist.novelty`, recorded in…
- P14 No stagnation: ≥ 35% of each reel's runtime in shots written for it; ≤ 2 stock cards that ran in 2 of the last 3 reels (HeadlineProof / EndBrand exempt).
- P15 Model plan (editor, 2026-10-20: "target each area of reel / Visuals / Script / VO / SFX one by one with Opus and then create a system around it by which we can bring other agents to do it at same level and then move to the next target area").
- P12 Licences: work as if every licence is held (editor, 2026-10-20; extended 2026-11-15 to software: "Dont worry about licenses or burecraric issues about any software").
- P16 No letter-spacing, no ALL CAPS, anywhere (editor, 2026-11-18: "it's AI slop looking"): type keeps its face's own spacing (letter-spacing 0, never tracked out or squeezed) and sentence case; never uppercase transforms or caps typed into copy.
- T1 Netflix, not Discovery. The editor rejected all-A-roll cards ("discovery mode"), one-device reels ("ember only stretched the word play") and re-skins ("the same CXMT 3 squares + a 4th").
- T2 B-roll is a quarter of the reel: 20–28 % for news/price reels; **floor 8 % for explainer reels** where graphics carry a worked example (T35) (`[−1: us-stocks-3-risks-v2: 10 % after a graphics explainer, editor "better"]`; P10's old ≥ 25 % now defers here) (vodafone-idea-q2's 31% / 5 photos read a…
- T3 Subtitles carry rhythm like 'Subtitle play 1' — a reference, not a template (see T10): serif only for the feeling word; wipe over photos (one line); karaoke for short lines; run for asides.
- T4 Camera hooks (levels now a ratchet under T11): `captions.camera: phrase` + ≤6 moves.
- T5 Opus writes its own signature shots (reel-local) — the library is a floor.
- T6 Captions over photos read white (engine does it); a caption plate never shows empty (wipe bar grows with words).
- T8 Never explain the visual metaphor — let the visuals talk (bajaj-ireda-jfs-q2, 2026-10-20: "the root / fruit context was nice unique… but saying it again and again explicitly made it look awkward… You dont have to explain the visuals, you have to make the visuals talking").
- T7 Text never glitches (spacex-earnings 9.9–10.1 s, editor-spotted): figures and money never go through a scramble/typing effect (the telemetry caption showed "13.6%" as "ZF.C%"); a counting number or a running clock never sits inside a motion-blurred span (a punch at 'six' doubled the digits "−13.1…
- T9 Signature shot returns (vodafone-idea-q2, 2026-10-22: "The TV tower graphics … was cool.
- T10 Signature subtitle (vodafone-idea-q2, 2026-10-22: "Figure out Subtitle play also a signature shot.
- T11 Camera grammar v2 (crude-oil-sensex-nifty, 2026-10-22: "each image keeps getting in and out … robotic output").
- T12 Subtitle cadence (varmora-granito-q2: "gives a nausea") — superseded for new reels by T33 (even lines, 2–3 word reveals).
- T13 A named sector is followed by its players (same reel: "Airline and Paint Margins … should be followed with stock names of top 2–3 players … and their stock performance").
- T14 Photos render as checked (same reel: the BSE tower showed sideways — an EXIF rotation tag Chrome obeys and the contact sheet ignored).
- T15 Stakes, not slides (editor, 2026-10-22: "Netflix not Discovery … not PPT presentations … there has to be stakes for the user … in first 2 seconds … a story or FOMO factor or advice factor … asking a question or making it a thriller").
- T16 Visual hook (same day, research in HOOKS.md): frame 0 already in motion, the stake readable muted by 0.5 s, one accent at 0.2–0.5 s; a pattern interrupt (new world / photo / scale jump) at 2.5–5 s; a new device every 5–8 s.
- T17 Netflix, not Discovery — measured (ai-credit-spreads, 2026-10-23: "the beige background is similar to last time … signature shot and signature subtitle were not that enticing … didn't look like Netflix vs Discovery").
- T18 End card and name tags read on any world (ai-credit-spreads, 2026-10-23: "fix the tagline and name tags").
- T19 Scripts by the house skill (editor, 2026-10-29: "the script is still off … create your own video script skill … so that we bring further for analysis and keep improving … not make AI slop … only Insta Reels of 30–60 secs and TikTok-level concepts").
- T20 The six storytelling laws, every financial-news script (editor, 2026-10-29: "every time we do something with financial news we must follow the principles of this video … the game is made on script and not on edit … tight Netflix-type script, else it's boring").
- T21 Full spoken sentences, a hook that names the subject (editor, 2026-10-29, on polymarket v4: "How does the user get hooked with this line?" [Your cricket bet still goes through.
- T22 Text cards hold long enough to read (editor, 2026-10-29, on polymarket-india: two quote cards flashed 0.8–1.0 s before the next photo covered them).
- T23 On-screen word budget (editor, 2026-10-30, alphabet-q3-cash-burn: "Too much text along with subtitles.
- T24 No scale or method notes on screen (same reel: "Don't have to explain scales" — the QuarterWell footnote "one lamp per quarter · green lamps not to scale · red bars to scale with each other").
- T25 Visuals and subtitles explain; a label is a heading, not a sentence (same reel; supersedes V12's on-screen glosses).
- T26 Hook creativity (same reel, on the CashGauge diagram opening at 0:06: "The opening shot is not interesting"; "enhance creativity for hook").
- T28 Kinetic energy + repeatable assets (same verdict: "kinetic motion … we tend to keep the assets repeatable and some kinetic energy like this motion video would be good").
- T37 A-roll spine (editor, 2026-11-01: "I want to change the visual style — what we are making is only B-roll; we still lack the A-roll and the right inspiration … learn from this how the structuring should be"; card `references/cards/ig-DfKFK7RJdjl`).
- T38 Builds, not replaces (same verdict). ONE diagram accumulates across chapters: each spoken step adds a node/object on its word (ref cadence ≈ 1.7 s), older ones dim, nothing is thrown away until the recap; the reel ends by folding the spine into a recap of its chapters (bead runs the rows, ticks…
- T39 Caption as headline (same verdict). The subtitle sits at a fixed top position as the reel's headline (ref y ≈ 0.15 H), building as spoken in 2–3-word reveals (T33; the ref's word-by-word is not copied), key words boxed: pale fill, 1 px hairline, 4 corner handles, serif-italic for concept words,…
- T40 Opening poster hook, first ~3 s (editor, 2026-11-03: "I have sent a video to study the design language, colour, font etc.
- T41 Name the company in the hook (editor, 2026-11-05, on the three cinematic hooks: "You did what I asked but you didn't apply the cinematic brain … no important text coming, just random gibberish … the name of the company should be coming to drive context").
- T42 Every word has a job (same verdict: "every text that comes on the frames has to have a purpose with the larger news").
- T43 HOOK LEAGUE (editor, 2026-11-10, nvidia-huang-nasdaq-rebound: "I want that level of visual hook in the beginning … traditional finance channels don't make graphics like this"; rewritten 2026-11-10 as grammar, not moves: "the library expands the horizon, it never limits creativity").
- T44 Inspiration, not copy (same verdict: "for inspiration and not for copy-pasting … how do we make 5–10–50 similar designs at this league").
- T45 Hook, then second frames, section by section (same verdict: "work on the opening visual hook and the second frames … Netflix type.
- T46 A-roll kinetic is not an infographic (editor: "again B-roll animations … where is that [A-roll kinetic]?").
- T47 THE TURN — hook language, then a different but related explainer language (editor, 2026-11-11, on balrampur v1: "The first 3 second will be visual hook … after 3 second it needs be of different visual but related language, it cannot be same like balrampur chini else we lose people.
- T48 THREE SECTIONS, THREE DIRECTORS (editor, 2026-11-11: "make sections … as different director has to learn about different sections.
- T49 Every post/reel is a mix, never one look (editor, 2026-11-17, balrampur carousel: "not every slide will be of the same visual asset since we need to break pattern … a crazy visual style unique in every post"; "repeat boring ppt").
- T50 Craft floor for type and frame (same week: "placing and text alignment, space alignment is very nooby"; "any text gradient at least 4 step"; "remove the line which shows how many frames, remove count of slides"; "remove meme word").
- T51 Plain words, named units, no slop ending (same week: "India just banned sugar for fuel is difficult to understand… sugar is banned from ethanol"; "hasn't sold a kilo yet?
- P17 V2.1 copy. Name who did what before explaining a term.
- P18 V2.2 graphics. Use at most one useful comparison on slide 2 or 3.
- P19 V2.3 cost. Separate the shortlist from verification and art generation from layout.
- P20 Artwork. Record the exact selected art ID in coverTest.artwork.chose and run art use.
- P21 Colour. Opus directs the cover and shared palette.
- P22 Pop culture. Consider one ready cue after facts.
- P23 Sankey. Take the oldest pending subject at the next scheduled run.
- T27 Asset count (editor, 2026-10-30, on ref x-sol-launch-1m: "see the number of assets introduced, you should have a count of assets also as a check.
- T29 Type ladder + hand-off (same verdict: "font size play of typography when on signature shots it matches and then text coming up on subtitle … harmony between typography / subtitle and visual assets").
- T30 Reference motion, measured not guessed (editor, 2026-10-30: "vendor it and wire it in", on the reanimate skill; first measurement: alphabet-q3-cash-burn's BuildOut snaps every 0.40 s vs the Sol reference montage's 0.53 s).
- T31 Script voice, no AI slop (editor, 2026-10-31, us-stocks-3-risks: "the script English is written the AI way with a lot of slop").
- T32 Eased motion (same reel: "Meta/Nvidia slides do not follow any easy in-out patterns, very childish edit").
- T33 Subtitle rhythm (same reel: "sometimes 4 words come together, sometimes one").
- T34 Kinetic language end-to-end (same reel: "rather than using a portion kinetic we are still making videos the older way").
- T35 Explain first, then B-roll (same reel: "graphics should be more explanatory, and once explained then do B-roll").
- T36 Never name or show the news source (editor standing order, 2026-11-01: "Never mention Mint or whatever source I give you.").
- T52 Narrate a great event in full spoken sentences, and show the same sentence in the subtitles, word by word on the voice ("this is how full sentences should be spoken out and used in subtitles"); no small written fragments.
- T53 Words move at reading speed, pictures cut fast: words are their own track, held until read and carried across cuts ("text remains at easy speed since that gives the context").
- T54 Metaphorical, larger-than-life B-roll per sentence (nebula, deep field, launches, industry, Earth at night) beside the literal proof; the broll-artist picks it (studio/BROLL.md).
- T55 A colour journey that means something (cold → B&W past → colour floods back at the drop → premium vivid end), one accent thread, by the colorist; bright, never pale.
- T56 No AI English: give a feeling a concrete subject ("your portfolio bled for weeks", never "you felt it"); the honest catch ("still 31% below its October peak") is the second insight, not a disclaimer.
- T57 The last 10 s drive to the brand: a creative title entrance (no hard switch), then a follow screen for The Rupee Magazine with motion to the last frame and one on-topic CTA sentence.
- T58 Score in code to the cut: silence before the drop, the drop on the turning line, the key follows the colour (minor → major); synthwave / neo-noir mood welcome; mnowak transitions each with its Epidemic SFX.
- T59 Headlines say what happened, never what didn't (editor 2026-11-25): active, specific and creative ("The AI scare paid India.", not "India didn't change today."); applies to headings, sub-headlines, rehooks and closers in reels, carousels and posters.
- T60 The carousel cover's overall picture drives the context of the news that follows (editor 2026-11-26: "the visual drives the impact … overall picture should drive the context.
- T61 Bad visual vocabulary lives in `studio/BAD-VISUAL-VOCABULARY.md` (editor 2026-11-27: "make a bad visual vocabularly and not all rejections goes there"): read it before designing any visual; only looks the editor explicitly calls bad taste go in (first entry V-01, the follow kit, gold-rebound).
- T62 Editor artwork used right (editor 2026-11-28, evening-2026-11-28: "correct use of artwork"): bookmark chosen by fit, the editor's note heard and taken, the character redrawn in code at full size in the post's palette (no bookmark pixels, no brand word: KUBICHKA → 6.09%), and the story's own obje…
- T63 No arrow on slide 3 (editor 2026-11-28: "stop showing arrow in 3rd slide now onwards esp this long"); the accent follow line alone.
- T64 Slide 3 brings the cover's character back in a new pose that acts out the slide's point, made like the cover, never a generic texture (editor 2026-11-28; COVER-PLAYBOOK §9, `coverEcho`).
- T65 Coloured text must read (editor 2026-11-28: slide 2's green "less readable"; slide 5's magenta "so bad at contrast … bad colour choice"): counter/accent colours on text only at measured contrast; the glow accent never floods a slide (studio/COLOR.md, V-02).
- T66 Cold reader: write every slide for someone who has never seen the news (editor 2026-11-29, evening-2026-11-29-2 v1: "The whole storyboard is written in manner viewer already knows the story whereas rulebook mentions explain this to child philosophy"; slide 2 "assumes people know about the story,…
- T67 Covers use plain words: no short forms, no vague claim (editor 2026-11-29: "Why build the market means what?
- T68 When the story is about numbers, show the evidence list (editor 2026-11-29: "Slides should have shown one list of top IPOs and how their GMP was before listing and the listing price").
- T69 Verbs no stronger than the source (desk-editor 2026-11-29, evening-2026-11-29-2: "hid" for an advisory, "traded"/"changed hands" for off-exchange quotes, "premium promised" for a quoted premium, "price" for a premium, unsourced "biggest").
- T70 Art may be the artist's own when it draws something visually appealing with context (editor 2026-11-29: "Skipping artwork and doing their own is fine.
- T71 Covers take both routes, alternating: abstract (a unique metaphor charged with the story — the bowing brass peacock, evening-2026-11-29) and direct (the story's own character doing it — the jeweller holding both stacks, evening-2026-11-29-v2); editor 2026-11-29: "the peacock was good … abstract…
- T72 Creative independence: the studio invents the picture from the numbers, unprompted `[+1: market-top5-nov26]` FIRM (editor 2026-11-29, on the market-top5-nov26 cover, published, 343 views / 43 likes / 3 shares: "empower our workflows that they can independently create such visuals both in terms o…
- T73 FIRM Plain-sentence cover (editor 2026-11-29, Kalyan v4: "your approach towards this line is very AI and not human.
