# Hooks & story — the first 2 seconds, the re-hook, and why anyone stays

Editor, 2026-10-22: "Netflix, not Discovery … these are not PPT presentations. There has to be **stakes for the user**,
presented around that story in the first 2 seconds. Not informational reels — a story, a FOMO factor or an advice
factor for retail investors … asking a question or making it a thriller." The screenshot is raw material: the
director finds the stake. Research notes at the end (practitioner sources — directional, not platform data).

## 0 · Design language first (editor, 2026-11-10: "I wanted all three to have totally 3 different design inspirations but all seem siblings")
Choose the hook's DESIGN LANGUAGE before any move or colour: `studio/design-languages.json` (kinetic-type · editorial-swiss ·
object-film · collage-zine · ui-world · generative-data · cinematic-photo · illustration, and growing). A language fixes what
carries the frame, the display face (engine/runtime/fonts: Anton, Archivo, Space Grotesk, Unbounded, Fraunces, DM Serif Display,
JetBrains Mono, Instrument Serif, Inter), the composition grammar and the motion grammar. Siblings happen when only the moves and
palette change inside one language on the same words and clock: the three AMD versions of 2026-11-10 were all kinetic-type,
all Anton, all the same word list in the same order. N versions = N languages, N display faces, N hero carriers, and each
version picks its own on-screen words (company by 0.5 s and the whole figure stay). `engine/hook_check.py` fails a version that
shares a sibling's language or uses one inside its 3-hook cooldown. The library expands the horizon; it never limits creativity.

## 1 · The stake (script, 0–2 s)
Every reel answers one question the viewer already has about **their own money**. Write it before anything else:
`STAKE: <what the viewer could gain, lose or miss> · QUESTION: <the one question the reel answers>`.
Find it by asking of the screenshot: *who wins, who loses, what does a retail investor do differently tomorrow?*
- **FOMO** — someone already made money; are you late? ("A stock up 206% while the market fell three days. Missed it?")
- **Fear** — your portfolio is exposed and you may not know it. ("Your SIP is paying for a war in the Gulf.")
- **Thriller** — a ticking clock, a showdown, a line that must be crossed. ("₹148. Varmora has 30 days to get back above it.")
- **Advice** — a decision the viewer faces now, framed as a question, never a call. ("Is it time to buy small caps?")
- **Contrast** — the headline vs the truth. ("Up 20% in six months — and down 25% since September.")
The first spoken line carries the stake in ≤ 8 words. The headline's news is the **evidence**, not the opening.
Never open with a company name + a number + a verb ("Varmora's profit jumped 206%") — that is a slide title.

## 2 · Story shape (25–35 s)
1. **Stake / question** (0–2 s) — the viewer's money or decision.
2. **Re-hook** (3–5 s) — the twist that makes the question harder: the contradiction, the hidden risk, the "but".
3. **Proof** — the price beat and the facts, each one answering or sharpening the question (not a list of numbers).
4. **The turn** — what the experts / the data say decides it (attributed: "KC Securities says …").
5. **Payoff** — answer the opening question honestly, or hand it back as the decision the viewer must make, with the
   one level / date to watch. Open loops close.
Each line must earn the next one: if a line could be swapped with another without the story breaking, cut it.

## 3 · Compliance (SEBI) — stakes without tips
We are not a SEBI-registered adviser. Never "buy X", "sell X", "X will go to ₹170". Questions, consequences and
attributed views are fine: "Should you buy small caps now?", "Analysts at KC Securities see ₹170 above ₹146."
The payoff hands the decision to the viewer ("the level to watch", "what would change the story"), never a call.
Single-source analyst levels may be spoken only when attributed by name; every other number keeps the two-source rule.

## 4 · The visual hook (camera, 0–1 s) — see studio/CAMERA.md for the grammar
- **Start in motion.** Frame 0 is already moving: a push on the hero (the only move allowed from frame 0), a figure
  mid-count, a line already drawing. No logo, no title card, no fade from black.
- **Readable silently.** The first frame states the stake on screen (most Reels are watched muted): the stake's key
  word or number is on screen by 0.5 s, in the hero size.
- **One accent at 0.2–0.5 s.** A short decisive push or punch lands on the stake word — then holds (v2).
- **Match the promise.** What the first line says, the first frame shows — the same subject, not a montage.

## 5 · The re-hook (visual, 3–5 s), and every 5–8 s after
- A **pattern interrupt** lands between 2.5 and 5 s: a shot change to a new world (the signature's first look, a
  full-frame photo, a colour field), a scale jump, or a sound-led cut — paired with the script's twist line.
- After that, a new device every 5–8 s (the audit's 1.5 s event gap keeps the micro-rhythm; this is the macro one).
- The signature's first appearance is the best re-hook; its return is the payoff.
Audit: "Hook" — a non-step camera move or a counting figure from ≤ 0.4 s, and a cut or B-roll start in 2.5–5 s.

## 6 · Kinetic-typography hook (0–3.5 s) — T43–T46, ref:ig-DfEBI1SFOQS (editor 2026-11-10)
The library expands the horizon; it never limits creativity. The hook is type that moves, not a graphic. Inspiration, not copy: take timing from the reference's `motion/spec.md`, never its words or layout.
**Write lines this grammar can carry (storyteller)**
- Hook line = ≤ 3 words per impact beat, 2–4 beats: WHO (company, one word, letter-built) → WHEN/WHAT (one context word) → the number → the twist. Each beat is a whole word or figure that can hit on its own.
- A **stake word** that takes the one whole-word impact (the director invents the impact per reel): a short, heavy, concrete word (DROP, MONDAY, TRAPPED) not an abstraction.
- The **number lands whole** ("-8.8%", "3.8x"): one figure, <= 5 characters on screen, never a range or a sentence; it is a `prices:` reference (P6).
- No filler ("Wait", "Look"), no setup clause before the company name; company on screen by 0.5 s (T41); every word declared in `opener.texts` (T42).
- Say the hook in ~3.5 s of voice; the spoken line and the impact words are the same words (match the promise, §4).
**Visual grammar (director/builder)**
- GRAMMAR, every hook: heavy type ≥ 50–60 % frame width that is the image; one emissive accent the colorist chose for this story; build → peak (one whole-word impact on the stake word) → exit that hands energy on; a change every 0.07–0.13 s; real depth and light. MOVES, every hook new: the director invents leader / impact / ground / exit / type for this story from the families in studio/hook-motifs.json and beyond them, never a family a registered hook used in the same slot, never a reference's motif (the comet, splat and slam-flash of ig-DfEBI1SFOQS are its moves, not ours).
- Hook -> second frames (to ~9 s): still kinetic A-roll carrying the energy into the story world; tiles, charts and diagrams enter only after (T46).
**Move library — what has been USED (move away from it) and what has never been tried (grow toward it).** The machine copy is
`studio/hook-registry.json` (moves + picture fingerprint, checked by `engine/hook_check.py` and `engine/hook_novelty.py`); this table is the
director's reading copy. Add a row when a hook is accepted or rejected. The library expands the horizon; it never limits creativity.

| Reel | Verdict | Leader | Impact | Ground | Exit | Type |
| --- | --- | --- | --- | --- | --- | --- |
| nvidia-huang-nasdaq-rebound · SplatHook | accepted | red comet leading each hit (travelling-light) | splat with specks and drips (splat-spray) | near-black halftone dot-matrix (dot-ground) | 3.8× zoom slam + white flash (zoom-slam, flash-cut) | letter by letter, bottom-up (letter-build) |
| amd-google-epyc-rally · LithoHook | rejected — "repeat of the neon dot moving" | green pulse running circuit wires (travelling-light) | flood-fill stamp + shock ring (stamp) | circuit board (wire-board) | whip down the board + mint flash (whip, flash-cut) | printed letter by letter, hot edge (letter-build) |
| amd-google-epyc-rally · VitrineHook | awaiting sign-off | a swinging key lamp — words exist only where its light reaches (light-sweep) | museum glass case bursts toward the lens in 3D shards (glass, shatter) | dark gallery, one lamp pool, reflective floor | foreground shard wipe | lit-metal type; AMD swings into a vertical spine, L layout |
| amd-google-epyc-rally-a · CrucibleHook | rejected — "all three seem siblings" (kinetic-type, Anton) | macro snap out of a white-hot letter | JUMPED stands out of a molten pool, 3D depth grows | furnace hall, amber heat bloom | "+" opens as a glyph door | Anton cast as metal |
| amd-google-epyc-rally-b · FoldoutHook | rejected — siblings | crease and accordion openings | pop-up rise off a paper sheet, ink wicks up | bone paper factsheet | ink soak-through | Anton die-cut paper |
| amd-google-epyc-rally-c · BeltHook | rejected — siblings | conveyor belt and stickers | chiplet collage burst, spring off the belt | petrol server-hall fog | belt surge sideways | Anton behind the belt line |
| amd-google-epyc-rally-c · TearHook | **accepted** (collage-zine) | scissor-cut pieces hand-pasted in stop-motion on 2s, tape in three poses | the riso sheet tears in four accelerating steps and rips away to uncover "jumped" | teal riso sheet on newsprint, kraft spread | page peel from the corner | DM Serif stake word, wide black Archivo on tape, Instrument Serif slips |
| amd-google-epyc-rally-a · LidLift | rejected (object-film) — editor chose C | rack focus down a chip lid | lid lifts, figure etched on its underside | graphite product stage | reassembly orbit | small Space Grotesk markings |
| amd-google-epyc-rally-b · PingHook | rejected (ui-world) — editor chose C | push notification + thumb tap | app row lifts, price steps once | daylight product studio, light app | app push navigation | JetBrains Mono + Inter |
| amd-google-epyc-rally-d · GridCover | rejected (editorial-swiss) — editor chose C | column rules draw, one-column masks | cells snap open, digits roll | warm-black 12-col grid | regrid to a 2-column spread | Space Grotesk |
| — | rejected openings | tile fall · WallPoster · split-flap board | | | | |

**Never tried yet (grow toward these, invent past them):** liquid / ink in water · paper fold, cut and tear · stop-motion
material (clay, wood, stamps) · fabric and cloth sim · pixel sort / datamosh · mechanical (gears, pistons, a press) · x-ray /
scan · thermal camera · mirror and kaleidoscope · typographic architecture (words as a building you fly through) ·
scale journeys (macro → orbit) · shadow play · neon tube bending · weather (rain, fog, snow on type) · light-painting ·
mask reveals through a photo of the story · split-screen collision · morphing letterforms · lens tricks (rack, tilt-shift,
fisheye) · particle assembly · hand-drawn line animation · UI-as-world (a phone screen you fall into).


## 6½ · THE TURN (~3 s) — a second, related language (T47, editor 2026-11-11, FIRM)
"The first 3 second will be visual hook … after 3 second it needs be of different visual but related language, it cannot be same like balrampur chini else we lose people. There should be surprise in visual language but not random."
- The hook owns 0–~3 s in its language (to its stake word, never past 4.5 s). Between 2.5 and 4.5 s the EXPLAINER takes over in a second language from `studio/design-languages.json`.
- **Different:** ≥ 2 of ground/luminance (a light↔dark flip is the strongest surprise), hero carrier, composition grammar, display face, motion grammar.
- **Related:** ≥ 1 thread from the hook, visibly transformed — the accent colour, the story's material or object, a motif. The story motivates the jump (the hook's object becomes the explainer's world, the transformation the script says). A new look with no thread is random; the hook's material carried on is the same language — both fail.
- The switch is a designed transition that lands on a word. Charts, graphs and market graphics live in the explainer language.
- Declare `explainer {design_language, shot, threads, differs, motivation}` in the shot list; `python3 engine/turn_check.py <slug> --plan` before rendering, without `--plan` after (structure similarity hook↔explainer — tone, lit chroma, layout — ≤ 0.45, and the colour thread visible).
- Calibration: balrampur v1 MeltHook → LevelRise (pink liquid on molasses on both sides of 5.29 s) measured structure 0.65 (tone overlap 0.93) — the editor's "same like balrampur chini"; v2 MeltHook → PrintBed (light print bed, pink filament thread) 0.28.

## 7 · Second frames (the explainer's first frames, from the turn to ~10 s) — T45, T46, T47
The second frames are the explainer's first frames, in the SECOND language (§6½): they carry the hook's energy and one thread into a new
world, still kinetic (story assets snap in at ≥ 0.8 swaps/s), and the explainer's facts (price, chart, mechanism) arrive here. Never the hook's
material continued (balrampur v1, rejected 2026-11-11), never a cold restart with no thread.
**Second-frames library (add a row per accepted section 1; references routed "Second frames" add rows from /study):**

| Reel | Shot | What it does | Hand-in from the hook |
| --- | --- | --- | --- |
| nvidia-huang-nasdaq-rebound | GreenSlam | green field bursts from centre, a giant ▲ slams down, six up-ticks at uneven offsets, NASDAQ 100 chips snap; the −8.8 % folds into one red chip | cuts in on the hook's white flash |
| amd-google-epyc-rally-c | CutArgument (accepted) | Sundar Pichai's riso cut-out, Google scrap and paper TPUs; the gutter is cut on "but", AMD's paper CPU slapped on, ransom-note PICKED, marker arrow, the hook's AMD scrap pasted onto the chip | the paste-up page peels off onto the kraft spread |
| balrampur-chini-pla-plant v1 | LevelRise (rejected 2026-11-11: "cannot be same like balrampur chini else we lose people") | pink level in a vessel, slate Nifty tube, drains to slate, becomes the plant | same language as the hook — the molten pink just continued on the same molasses ground (turn similarity 0.61) |
| amd-google-epyc-rally | GlassPick (rejected with Vitrine) | GOOGLE, then PICKED; a TPU chip and glass panes, light bridge to the AMD case | a foreground glass shard wipes the lens |

**Never tried yet:** the hook's object becomes the story's world (the shard is a window into the data centre) · a real
photo of the story's place revealed through the hook's type · the camera pulls back to reveal the hook was inside a
phone / a screen / a newspaper · the figure becomes a physical object the next scene uses · the viewer's rupee enters
(an INR price card, a SIP app screen).

## Research notes (2026-10-22)
- The opening frame acts as a headline; break the scroll with motion, a bold overlay, a fast cut or an unusual angle;
  a quick zoom 0.2–0.5 s in is a common tactic (skeepers, clipspeed, gofaceless).
- Reels are often watched muted: the first frame and on-screen text carry the hook; the visual must match the first
  spoken claim (gofaceless, postiz).
- Timed structure: visual interrupt 0–1 s, verbal hook 1–3 s; re-grab attention throughout with pattern interrupts
  — a framing change, a silence-to-sound shift (vumo, viral academy, capcut).
- FOMO hooks work by envy and the fear of being left behind; finance shorts often omit the risk — say it (Swiss Life).
Sources: community.skeepers.io/blog/scroll-stopping-hook-ideas-visual-verbal · clipspeed.ai/blog/hook-first-second-video-retention.html ·
gofaceless.ai/en/blog/mastering-first-impressions-two-second-rule · postiz.com/blog/why-your-reels-arent-going-viral-hook-framework ·
dealervideos.vumo.ai/blog/anatomy-of-a-viral-hook-the-first-3-seconds · viralacademy.beehiiv.com/p/what-most-creators-get-wrong-about-holding-attention ·
capcut.com/create/pattern-interrupt-technique-short-form-video · swisslifeselect.cz (TikTok a Reels investování, 2025-10-29)
