# Rupee Mechanics — Studio PLAYBOOK

The studio's working memory. Per-reel agents read this file, `references/index.json` and at most 2 sheets — nothing else from memory.
Spec: `golden/MOTION-SYSTEM.md`. The golden reel is the reference for **craft** (type, calm surfaces, motion quality, no hard cuts). For **structure and ideas** the editor's taste and retention win: golden is one way to tell a story, not the only one (editor, 2026-10-19).

**Evidence tags** `[+n −m: sources]`. Sources: `G` = golden v3 · `C` = v1→v3 contrast (`golden/contrast-v1-vs-v3.jpg`, `golden/metrics.json`) · `S` = MOTION-SYSTEM spec · `<slug>` = a rated reel · `ref:<id>` = a reference card.
**Status:** Firm = ≥2 confirmations, 0 contradictions. Provisional = 1 confirmation. Demoted = contradicted (kept one line, with the reason). Learner keeps this ≤150 lines.

## Policy (owner-set — not evidence-weighted, never demoted)
- P1 Visuals first, no script approval: a script that passes `engine/script_check.py` (length, breaks, two-source data, every spoken number backed) is previewed on free estimated timings, stamped PREVIEW · ESTIMATED TIMING. A stamped preview is never published.
- P2 The voice is a later, separate step (`/reel <slug> voice`): ask once for the paid take, re-anchor on the real words, cut weak lines with `voiceCut` (never pad). Only voiced renders are published.
- P8 Look varies per reel (editor, 2026-10-19: "why is it all the same bluish tone"): `theme` launch / ember / noir / paper — never the previous reel's theme. Golden's blue values (F4, F8, F17, F25, V3, V9) describe the **launch** theme; other themes keep the same structure with their own tokens.
- P9 Subtitle play is a house option (editor, 2026-10-19: "reels will have a strong subtitle play"): `captions.style: play` — words land on their spoken time, the emphasised word in Instrument Serif italic. The serif is allowed in captions only (F7 still holds for shots). Camera `moves` (punch / whip / pull / push) are allowed over F13's one-move-per-shot, ≤8 per reel.
- P3 Director may write shots for its reel (`studio/reels/<slug>/shots/<Type>.js`, contract in `engine/MOTION-KIT.md`) whenever the idea needs one — the library is a starting point, not a ceiling (editor, 2026-10-19: "let Opus fly high"). Published reel-local shots are promoted into the library by the learner.
- P10 Netflix, not Discovery: hook in the first second, a pattern break every 3–5 s (B-roll cutaway, camera move, colour field, a new device), an open loop the end pays off. B-roll (people, products, places) is part of every reel, not a garnish: ≥ 25% of the runtime in cutaways (editor, 2026-10-20: "there has to be more B-roll"). Subtitles and camera carry the rhythm the way 'Subtitle play 1' does: a re-frame on every phrase (`captions.camera: phrase`), ≥ 3 cue styles per reel.
- P11 Fresh every reel: never reuse the previous reels' signature device or shot order (the audit's Freshness check compares shot sequences); a story's variants must differ from each other as much as from other stories.
- P4 Assets: logos SVG or ≥800px; photos ≥1200px on the short side. A fetch that fails → name it and stop. Never a placeholder.
- P5 Fresh hero visuals every reel; never reuse a previous reel's hero asset (asset ledger enforces it).
- P6 Every figure on screen is a `prices:` reference or has two sources in notes. Never typed.
- P7 Visuals only for now — no SFX or mix work.

- P13 New every reel (editor, 2026-10-20: "20 reels must look like one studio, each with its own new thing"): ≥ 1 visual device the studio has never shown — a shot, background, texture, caption style, transition or camera idea — built in the reel's own code, declared in `shotlist.novelty`, recorded in `studio/novelty.json`. Never reuse the previous reel's texture/background (the squares grid repeated spacex ← jio). Structure stays (craft, pace, B-roll, subtitles); the vocabulary grows.
- P14 No stagnation: ≥ 35% of each reel's runtime in shots written for it; ≤ 2 stock cards that ran in 2 of the last 3 reels (HeadlineProof / EndBrand exempt). The audit and the critic both flag it.
- P15 Model plan (editor, 2026-10-20: "target each area of reel / Visuals / Script / VO / SFX one by one with Opus and then create a system around it by which we can bring other agents to do it at same level and then move to the next target area"). Spec: `studio/ROADMAP-models.md`. Every reel's tokens and $ go in `studio/TOKENS.md` (`python3 engine/tokens.py`). Cheaper models take mechanics first (Sonnet builder: compile/render/audit/fix loops — proven on bajaj-ireda-jfs-q2, ~$0.42 a fix round); idea, script, own shots and photo choice stay with Opus until a shadow run proves otherwise (Sonnet put a wind farm on the Jio line).
- P12 Licences: work as if every licence is held (editor, 2026-10-20). Never reject, flag or swap an image for licence/copyright reasons; still record the source URL in sources.json.

## Taste & motion — editor verdicts (owner-set, 2026-10-19/20; apply from the first draft, don't relearn)
- T1 Netflix, not Discovery. The editor rejected all-A-roll cards ("discovery mode"), one-device reels ("ember only stretched the word play") and re-skins ("the same CXMT 3 squares + a 4th"). Liked: jio-ipo-netflix's own "lot tile" idea, CXMT v2's photo beats + faces from the headline.
- T2 B-roll is a quarter of the reel: 20–28% (vodafone-idea-q2's 31% / 5 photos read as "a bit too much and repeated", 2026-10-22), ≤ 4 photos, none twice: full-frame photo beats on the words that name a place/person/product, cameos with name tags, faces lifted from the headline that names them. Make room by cutting A-roll, never by covering a figure as it lands.
- T3 Subtitles carry rhythm like 'Subtitle play 1' — a reference, not a template (see T10): serif only for the feeling word; wipe over photos (one line); karaoke for short lines; run for asides. Chips (zig-zag) at most once, if ever: "looks a bit cartoonish" (vodafone-idea-q2).
- T4 Camera hooks (levels now a ratchet under T11): `captions.camera: phrase` + ≤6 moves. Stacking phrase steps on photo entries/whips over-drives motion (jio pass 2: 5.41) and reversals (cxmt: 1.18) — keep whips ≤0.3, inset ≈0.1–0.15, one inset per reel. `[+1: vodafone-idea-q2]`
- T5 Opus writes its own signature shots (reel-local) — the library is a floor. Each reel must look unlike the previous ones (Freshness ≤0.6). `[+2: vodafone-idea-q2, varmora-granito-q2]`
- T6 Captions over photos read white (engine does it); a caption plate never shows empty (wipe bar grows with words).
- T8 Never explain the visual metaphor — let the visuals talk (bajaj-ireda-jfs-q2, 2026-10-20: "the root / fruit context was nice unique… but saying it again and again explicitly made it look awkward… You dont have to explain the visuals, you have to make the visuals talking"). The script says the facts in plain words ("loans up 26%, profit up 29%"); the metaphor lives only in the picture. No narration line that decodes it ("X is the root"), no metaphor words repeated as labels, no B-roll photo that illustrates the metaphor itself (a banyan-roots photo) — B-roll shows the real world (people, places, products). `[+2: vodafone-idea-q2, varmora-granito-q2]`

- T7 Text never glitches (spacex-earnings 9.9–10.1 s, editor-spotted): figures and money never go through a scramble/typing effect (the telemetry caption showed "13.6%" as "ZF.C%"); a counting number or a running clock never sits inside a motion-blurred span (a punch at 'six' doubled the digits "−13.1%"/"T+20:28:08") — land counters before a punch/whip, or punch after the count settles.

- T9 Signature shot returns (vodafone-idea-q2, 2026-10-22: "The TV tower graphics … was cool. Similar to Starlink one … it should be appearing maybe twice and for a bit more seconds (not too much though)"). The editor's pick was the tower-and-rings field, not the speed dial the director called its signature — the signature is the reel's most *graphic* idea (a world drawn for the story: Starlink shells, the radio tower). Declare it in `shotlist.signature`; show it ≥ 2× (not back to back — once early, once as a return/payoff), 4–9 s in all. Audit: "Signature returns". `[+1: varmora-granito-q2]`
- T9b The mix, not a slideshow: every reel mixes news proof (headline), stock performance (chart/price), a competitor or benchmark comparison, the signature, and B-roll photos — roughly news 10–15% · price/graphs 20–25% · comparison 10–15% · signature 15–25% · B-roll 20–28%. No kind runs twice in a row except a photo pair on one line. `[+1: varmora-granito-q2]`
- T10 Signature subtitle (vodafone-idea-q2, 2026-10-22: "Figure out Subtitle play also a signature shot. Have Signature subtitle as well concept for the videos"). Each reel invents its own caption style as a reel-local `E.capStyle` (engine/MOTION-KIT.md) drawn from the story's world (a ticker tape, a flight board, an oil-gauge readout…), carrying ≥ 60% of cues; house styles (serif/wipe/karaoke/run) only as accents. Calm, legible, premium — never cartoonish. Audit: "Signature subtitle". Recorded in novelty.json as kind `caption`. `[+1: varmora-granito-q2]`

- T11 Camera grammar v2 (crude-oil-sensex-nifty, 2026-10-22: "each image keeps getting in and out … robotic output"). `shotlist.camera: "v2"`, spec `studio/CAMERA.md`: one zoom direction per shot (phrase steps only creep in, reset under the cut), pushes/punches hold to the cut, pull = reveal, whip only on a shot change, accents ≤ 4 and ≥ 5 s apart, photos one Ken Burns direction each. Audit: "Camera grammar". Supersedes T4's alternating phrase levels. `[+1: varmora-granito-q2]`
- T12 Subtitle cadence (same reel: "subtitle occurrence basis words are spoken … gives a nausea"): sense groups, not word by word; the emphasised word is the cue's one beat. ≤ 1.6 reveals/s (audit: "Subtitle cadence"); v2 does it in compile. `[+1: varmora-granito-q2]`
- T13 A named sector is followed by its players (same reel: "Airline and Paint Margins … should be followed with stock names of top 2–3 players … and their stock performance"). When the script names an affected sector or industry, the next beat shows its 2–3 largest listed players by market cap with their move over the reel's window — two-source closes in prices.json like any price, % computed, never typed. `[+1: varmora-granito-q2]`
- T14 Photos render as checked (same reel: the BSE tower showed sideways — an EXIF rotation tag Chrome obeys and the contact sheet ignored). assets.py bakes the rotation; the audit fails any tag ≠ 1 ("Photo orientation"); the director confirms every photo upright on contact.jpg. `[+1: varmora-granito-q2]`

- T15 Stakes, not slides (editor, 2026-10-22: "Netflix not Discovery … not PPT presentations … there has to be stakes for the user … in first 2 seconds … a story or FOMO factor or advice factor … asking a question or making it a thriller"). Spec `studio/HOOKS.md`. Every script opens with the viewer's stake in ≤ 8 words (FOMO / fear / thriller / advice-question / contrast), a re-hook twist at 3–5 s, proof that answers or sharpens the question, an attributed turn, and a payoff that closes the loop or hands the decision back. `STAKE:` and `QUESTION:` lines head script.md. Never open on "Company + number + verb". SEBI: questions and attributed views, never buy/sell calls.
- T16 Visual hook (same day, research in HOOKS.md): frame 0 already in motion, the stake readable muted by 0.5 s, one accent at 0.2–0.5 s; a pattern interrupt (new world / photo / scale jump) at 2.5–5 s; a new device every 5–8 s. Audit: "Hook".

- T17 Netflix, not Discovery — measured (ai-credit-spreads, 2026-10-23: "the beige background is similar to last time … signature shot and signature subtitle were not that enticing … didn't look like Netflix vs Discovery"). Spec `studio/NETFLIX.md`: a world, not a canvas (≤ 50 % flat-canvas seconds), deep light and a graded palette (cinema ≥ 1.75), a new ground every reel (Δ ≥ 25 from the last 3), the signature a full-frame set piece (cinema ≥ 2.2), the subtitle as title design. Audit: "Cinematic", "Look differs", "Signature is a set piece".

- T18 End card and name tags read on any world (ai-credit-spreads, 2026-10-23: "fix the tagline and name tags"). Dark themes (`endField: canvas`, e.g. noir) keep the end card in the reel's world with a soft falloff behind the wordmark; B-roll name tags sit in the upper third on a scrim, and drop the name (keep the role) while the caption already says it. Engine does it under camera v2.

- T19 Scripts by the house skill (editor, 2026-10-29: "the script is still off … create your own video script skill … so that we bring further for analysis and keep improving … not make AI slop … only Insta Reels of 30–60 secs and TikTok-level concepts"). `.claude/skills/reel-script/SKILL.md`: brief (STAKE / QUESTION / ANGLE / AUDIENCE / CTA), 3 hook options, HOOK → RE-HOOK → PROOF → TURN → PAYOFF → one CTA, an AV VIDEO|AUDIO table, banned slop phrases, a self-score. Feedback → `studio/script-lab.md`.

- T20 The six storytelling laws, every financial-news script (editor, 2026-10-29: "every time we do something with financial news we must follow the principles of this video … the game is made on script and not on edit … tight Netflix-type script, else it's boring"). From "How to become a master storyteller": (1) the dance — BUT / THEREFORE between beats, never AND THEN; (2) rhythm — jagged sentence lengths, one long builder; (3) tone — a voice note to one close friend; (4) direction — write the last line first, it loops to line 1; (5) story lens — a category of one; (6) hook — name the plot and show it. Owned by the **storyteller** agent; checklist in `.claude/skills/reel-script/SKILL.md`; `script_check` enforces the mechanics. Execution check (fed-fomc-2027-schedule 2026-10-29, "hook concept wasn't followed … end should close the initial hook"): law 4 closes in the *visuals* too (V11), and law 6's hook must carry its context (via subtitle/voice, T25; old V12).

- T21 Full spoken sentences, a hook that names the subject (editor, 2026-10-29, on polymarket v4: "How does the user get hooked with this line?" [Your cricket bet still goes through. That's the problem.] · "I don't want this type of sentence framing consisting of short words … that's not how proper reels/YouTubers speak"). The first line says the subject and the viewer's stake in one listen (6–16 words, no riddle); the script talks in full sentences (average ≥ 8 words, at most one ≤ 4-word punch fragment). Skill law 7; script_check enforces.
- T22 Text cards hold long enough to read (editor, 2026-10-29, on polymarket-india: two quote cards flashed 0.8–1.0 s before the next photo covered them). Any on-screen text card, quote or burned line stays uncovered ≥ max(1.2 s, 0.3 s + words/3.5) from its landing; no B-roll, cut or replacing line covers it inside that window. On a photo/card intercut the photo carries the setup (on the person's name) and the card cuts in on the quoted words, never the reverse. Budget it when planning: holds come out of the A-roll window, so find the B-roll share elsewhere (a cutaway on a long A-roll shot) rather than shaving a hold. evidence: polymarket-india 2026-10-29 (1) Audit: "Text holds long enough to read" (style_audit.py).

- T23 On-screen word budget (editor, 2026-10-30, alphabet-q3-cash-burn: "Too much text along with subtitles. Fix a rule how much word count can come on screen at once … the visual should have maybe only very few words as a heading"). Shot text (everything that is not the subtitle) ≤ 6 words visible at once, in at most 2 short labels: a heading of ≤ 4 words + one figure/tag (a figure counts as one word). Definitions, explanations and footnotes go to the subtitle/voice, never to on-screen text. Applies to every shot, the signature included; T22 hold times still apply to what remains. Audit: "On-screen words" (max shot-text words per frame ≤ 6, style_audit.py). `[+1: alphabet-q3-cash-burn]`
- T24 No scale or method notes on screen (same reel: "Don't have to explain scales" — the QuarterWell footnote "one lamp per quarter · green lamps not to scale · red bars to scale with each other"). If a visual would need a note to be read honestly, change the visual (equal-height lamps beside a −$9.1 bn bar was the fault), never caption the flaw. Extends T8. `[+1: alphabet-q3-cash-burn]`
- T25 Visuals and subtitles explain; a label is a heading, not a sentence (same reel; supersedes V12's on-screen glosses). The picture shows the idea, the subtitle/voice says the plain-word definition ("the cash left after paying for everything"), the on-screen label stays a ≤ 4-word heading ("FREE CASH FLOW"). No gloss stacks, subtitles-under-titles or two-line descriptions on cards (CashTerm "cash coming in / − spent on … / = what's left over", the fund card's two description lines). Context on first appearance (old V12) is still owed — through the subtitle/voice. `[+1: alphabet-q3-cash-burn]`
- T26 Hook creativity (same reel, on the CashGauge diagram opening at 0:06: "The opening shot is not interesting"; "enhance creativity for hook"). Frame 0 is an arresting image or idea that stops a muted thumb: a surprising object, action or contrast, not a diagram with labels (a gauge, scale or chart with a title is a diagram). The stake reads from the image itself within T16's 0.5 s, with ≤ 4 words of text (T23). Director: write 3 distinct frame-0 images in notes.md and pick the most surprising, not the most explanatory. A passing audit "Hook" (motion + re-hook) does not prove it is interesting: the critic judges the first frame as a thumbnail on its own. `[+1: alphabet-q3-cash-burn]`
- T27 Asset count (editor, 2026-10-30, on ref x-sol-launch-1m: "see the number of assets introduced, you should have a count of assets also as a check. I am liking the new things introduced in it"). ≥ 1 distinct asset per 3.5 s of runtime (min 12), never > 5 s without a new one; every drawn asset carries `data-asset`. Reference: ~47 assets in 104 s (11 new per 10 s in the first 21 s, 1.4 per 10 s by the end). Audit: "Asset count" (style_audit.py; targets in `studio/audit-targets.json`). `[+1: ref:x-sol-launch-1m]`
- T28 Kinetic energy + repeatable assets (same verdict: "kinetic motion … we tend to keep the assets repeatable and some kinetic energy like this motion video would be good"). ≥ 1 kinetic beat per reel (`props.kinetic`): a pinned word/object that never moves while 4–8 assets snap beneath it every ~0.5 s, ending on a 1–3 s still read (ref 5.0–18.5 s; 2-frame flicker bursts likewise end on a still). Snap cuts are allowed only inside it; seams between beats stay smooth. Amends F17 (zero hard cuts) and F15's 4.0 ceiling inside kinetic beats only; T11 still holds elsewhere. Also ≥ 1 repeatable asset that returns ≥ 3× changing state (badge 7 → hero → pile → pedestal → app icon). Audit: "Kinetic energy". `[+1: ref:x-sol-launch-1m]`
- T29 Type ladder + hand-off (same verdict: "font size play of typography when on signature shots it matches and then text coming up on subtitle … harmony between typography / subtitle and visual assets"). ≤ 4 type sizes reel-wide: hero · heading · subtitle size · tag (ref 200 / 80 / 36 px = 5.5 : 2.2 : 1). Statements inside a shot sit at the subtitle size and hand off word by word to the subtitle band, never the same words in both at once (V10); type may become the asset (the pinned word is the montage's anchor). Within T23's word budget. Audit: "Type ladder". `[+1: ref:x-sol-launch-1m]`
- T30 Reference motion, measured not guessed (editor, 2026-10-30: "vendor it and wire it in", on the reanimate skill; first measurement: alphabet-q3-cash-burn's BuildOut snaps every 0.40 s vs the Sol reference montage's 0.53 s). When a reel borrows a beat from a reference card, build it from the card's `motion/spec.md` (reanimate: frames.ts + easing.ts — durations, stagger, cadence, still read, curves as E.bez) and declare it in `shotlist.motionRef`. Audit "Motion vs reference" (`engine/motion_check.py`, run inside style_audit) passes when snap cadence is within ±0.08 s of the reference, snap rate ≥ 70 % of it, and the reference's still read is kept. Motion-faithful, never pixel-faithful: the look stays ours. Workflow: `.claude/skills/reanimate/STUDIO.md`. `[+1: editor 2026-10-30]`

## Firm — idea & frame
- F1 The news is a product demo: a calm, premium interface tells the story. `[+2: G, C]`
- F2 One subject per frame, with plenty of space around it. `[+2: G, C]` (v1 stacked a card, link and second card at full weight)
- F3 One display size per frame. `[+2: G, C]`
- F4 Light canvas = radial `#fbfcfe → #eef0f5 → #e3e6ee` at 50% 38%. Blue field only at the bookends. `[+2: G, C]` (v1 used a blue wash behind every shot)
- F5 Surfaces: white→`#f6f7fb` fill, five-layer soft shadow, radius 44 for cards / 30 for media / h/2 for pills. `[+2: G, S]`
- F6 Content column x 70–887; optical centre (478, 860); captions above y 1450. `[+2: G, S]`

## Firm — type
- F7 Inter variable only. Never Satoshi, never Black/900. `[+2: G, C]` (v1's bold, all-caps labels read as "template")
- F8 Opening figure 300px/450/−0.045em, white on blue, left-aligned at x 138. `[+2: G, S]`
- F9 Captions 52px/600/−0.025em with **no plate**; colour switches by background (light/dark/blue). `[+2: G, C]` (v1's caption plates were rejected)
- F10 Micro-labels 24px/600/+0.12em uppercase, used sparingly; minimum text size 24px. `[+2: G, S]`
- F11 No centred decorative label clusters (date eyebrows, brand pills above content). `[+2: G, C]`

## Firm — motion
- F12 Every element enters with `blurIn` (0.32s, ease-out cubic, blur 14→0, rise 24→0). `[+2: G, S]`
- F13 One deliberate camera move per shot: a 2–5%/s push-in or one eased reposition. No chasing, roll, lean, shake or tracking. `[+3: G, C, vodafone-idea-q2]` (v2 panned on 69% of frames → "wobbly")
- F14 Camera pan frames ≤25% (golden 11%). Direction reversals ≤1.0/s (golden 0.66). `[+3: G, C, vodafone-idea-q2]`
- F15 Mean frame-to-frame motion 2.0–4.0 (golden 2.3). Below 2.0 reads static (v1 1.84, 47% still frames); above 4.0 reads frantic (v2 7.45). `[+3: G, C, vodafone-idea-q2]`
- F16 A new content event at least every 1.5s, tied to a spoken word. The camera supports content; it never replaces it. `[+3: G, C, vodafone-idea-q2]`
- F17 Transitions: blue sweep (bookends only), focus pull, morph, one dive per reel. **Zero hard cuts** (except inside kinetic beats, T28). `[+3: G, C, vodafone-idea-q2]`
- F18 Morph keeps object continuity (the figure becomes the card; the search bar becomes the chart). `[+2: G, C]` (v1 cut between unrelated cards)
- F19 Counts land at the **end** of the spoken figure. Typed letters land on their own spoken word. `[+2: G, S]`
- F20 Motion blur only in transitions (6 sub-frames, 0.55 shutter). `[+2: G, S]`
- F21 At most one gentle back-ease overshoot (1.4) per confirmation. No springy wobble. `[+2: G, C]`

## Firm — story
- F22 Open on the hardest figure, in big type, in the first second. `[+3: G, C, vodafone-idea-q2]` (v1 opened on a date and a notification card)
- F23 Every reel has a HeadlineProof shot (a real article crop with the highlight drawn on the spoken words). `[+3: G, S, vodafone-idea-q2]`
- F24 Price beats are verdicts: compare against the benchmark and say stock move vs market move. `[+3: G, S, vodafone-idea-q2]`
- F25 Close with blue sweep → wordmark → Follow tap in ≤1.6s. `[+2: G, S]`
- F26 Length 30–60 s (editor, 2026-10-29: "we need only Insta Reels of 30–60 secs and TikTok-level concepts"; was 22–32 s). Voice end + ≤1.8s. Scripts follow `.claude/skills/reel-script/SKILL.md` (T19).

## Provisional — 1 confirmation (needs a second reel to firm up)
- V1 Cursor appears only where a person would really tap (search send, toggle, Follow). Press 0.82 for 0.12s, ripple 0.45s. `[+1: G]`
- V2 Use a dive (×14 exponential zoom into a hero object) for product/technology stories, with matching texture on the far side. `[+1: G]`
- V3 Inside-object scenes use the deep-blue radial + cells palette; captions switch to dark mode. `[+1: G]`
- V4 Market-structure stories: Dock with a newcomer tile landing + squeeze, then a metric bar that drains to loss red. `[+1: G]`
- V5 SearchToChart: type the query on the spoken words, tap send, morph the pill into the chart card, toggle the benchmark on its word. `[+1: G]`
- V6 Hero object enters inside the card that introduces it, then lifts out to become the hero. `[+1: G]`
- V7 Push-in per shot ≈7–15% total across the shot (golden: 1.0→1.11, 1.0→1.15, 1.2→1.36). `[+1: G]`
- V8 Each script line owns one shot; ~10 shots in 29s. `[+1: G]`
- V9 Captions: one accent word per line, in blue (`*word*`) or loss red (`*_word*`). `[+1: G]`
- V10 One number, one place (editor, 2026-10-29, fed-fomc-2027-schedule: "distracting to see 12% in two places: if you show the number bigger, place the text after it so it becomes the subtitle"). While a hero figure is on screen the caption never repeats it; the cue continues after the figure ("since January") or is held back. Audit: "One number, one place" (style_audit.py). `[+1: fed-fomc-2027-schedule]`
- V11 Every frame leads to the next and adds meaning to the previous; the hook loop closes on the final frame (editor, same reel: "each frame should lead to the last frame … the hook loop should close at the final frame"). The last visual answers the opening visual (same device or framing, now with the payoff), not just the last line of script. `[+1: fed-fomc-2027-schedule]`

## Story → shot menu (from §6; extend only when engine/ gains a shot)
| Story beat | Shots |
|---|---|
| Hook / market move | OpeningFigure (`oversize` for the hardest hits) → morph StatCard |
| Two linked facts | StatCard + LinkLine + EntityCard |
| Product / technology / asset | HeroObject → InsideObject (the one dive) · otherwise PhotoHero |
| Results / guidance / deal terms | NumberStack (2–3 figures, YoY, gain/loss tone) |
| The run of numbers that matters most (once per reel) | FieldFigure — mid-reel blue grid interlude; carries most of a reel's motion energy (jio-ipo: 1.03 → 2.23) |
| Dividend / bonus / split / payout per holder | SplitFigure (total → share chips) |
| Proof of news | HeadlineProof (every reel) |
| Price vs benchmark | SearchToChart |
| Market structure / competition | Dock |
| Any story's hero (person, product, plant, logo) | PhotoHero |
| End | EndBrand |

Objects available: `chip`. Anything else → PhotoHero + request (P3).

## Demoted
- V12 (old wording: every person, term and date on screen carries its own who/what/why gloss) `[+1 −1: fed-fomc-2027-schedule, alphabet-q3-cash-burn]` — followed on alphabet-q3-cash-burn it produced gloss stacks and footnotes; editor: "Too much text along with subtitles … explanation has to be made from visuals and subtitles". The need (context on first appearance) survives via T25: through subtitle/voice, not on-screen text.

## Open questions (learner turns these into rules once reels give evidence)
- Q1 Does a second dive-less reel hold attention as well as CXMT? (no evidence)
- Q2 Best opening for RBI/policy stories with no single price move: rate figure or decision verb?
- Q3 NumberStack vs SearchToChart for results reels — which reads faster?
