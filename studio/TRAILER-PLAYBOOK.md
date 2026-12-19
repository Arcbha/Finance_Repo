# TRAILER PLAYBOOK: the cinematic narrated news trailer (golden, editor 2026-11-24)

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). This playbook is the level to start from, not a
template to copy: every new trailer keeps the grammar below and adds something the last one never showed.

**The bar:** `studio/reels/nvidia-comeback-trailer` **v8** (49 s), which the editor called "the level we wanted to achieve" (2026-11-24).
Exemplar card: `studio/exemplars/nvidia-comeback-trailer-v8.md`. Category numbers (scene counts, A/B/K mix per 30 s):
`studio/categories/launch-trailer-vibe/README.md`. B-roll taste: `studio/BROLL.md` + the **broll-artist** agent. Colour: the **colorist** (iron gate, E-043).

How we got here: v1 neon chart → v2 type pair, 3D camera → v3 seven aesthetic upgrades → v5 blueprint rebuild → v6 words that hold →
v7 mnowak transitions, cosmic B-roll, colour journey → v8 voice, full sentences, the new ending, synthwave. Every editor note on the way
is a rule below.

## 1 · Story and script: narrate a great event, never small written sentences
- **Full spoken sentences, said aloud and shown in the subtitles word for word** (editor: "But zoom out and you will notice that it is 31%
  still below its October price — this is how full sentences should be spoken out and used in subtitles"). Write for the ear; the same
  sentence lands on screen.
- **Structure = the golden rulebook** (`studio/SCRIPT-RULEBOOK.md`). In a trailer:
  - **Hook:** subject + stake + number in ≤ 8 words ("In one day, Nvidia added $951 billion.").
  - **Lock-in:** contrast ("Not for a new chip. Not for a product. For one man.").
  - **Body 1:** the fall, plus what it did to *your* money.
  - **Rehook:** before the drop ("Then, on Monday morning, the board voted him back.").
  - **Body 2:** the turn, plus the honest catch ("But zoom out, and you'll notice it's still 31% below its October peak.").
  - **Closing:** the title line ("He's back.").
  - **CTA:** "Follow The Rupee Magazine, and catch the next big market story before the crowd does."
- **No AI English.** "If you held Nvidia, you felt it" was rejected. Give the feeling a concrete subject and verb: "your portfolio bled for
  weeks", "your portfolio felt that comeback, but it still has ground to make up".
- **The honest catch is part of the hype**, not a disclaimer: a +31% day that is still 31% under the peak is the second insight.
- **USD only for a US stock** (editor: "work only in USD"). Never mix ₹ and $ figures in one trailer.
- 100–120 spoken words make ~45 s of voice at house speed. The reel runs ≈ voice + 3 s for the follow screen.

## 2 · Voice
- **House voice** Lucan Rook (`15CVCzDByBinCIoCblXo`), Multilingual v2, **one continuous take**, `<break>`s per AGENTS.md (vary them;
  0.8 s before the drop line).
- **With an API key:** `scripts/lib.mjs` VOICE settings + `/with-timestamps` (see `tools/vo8.mjs`).
- **Without a key:** use the ElevenLabs connector (`creative_generate_speech`, voice id above, `eleven_multilingual_v2`). It can't set
  voice_settings or return timestamps. Apply speed 1.09 with `ffmpeg atempo=1.09` (pitch kept). Get word times with faster-whisper
  (base.en, decode with ffmpeg to f32 16 kHz: the `av` decoder bug).
- **Transcribe every take and diff it against the script before using it** (E-045). In v8 take A garbled "it's still up to you"; take B
  was word-perfect. Paid: ask once (CLAUDE.md); the connector makes 2 takes by default.
- **Offset the voice** so the drop line's first word lands exactly on the drop beat (v8: `VO_OFF = .45` → "the board" on beat 49).

## 3 · Subtitles and type
- **One sans, sentence case, no tracking:** Inter Tight (P16).
  - Subtitles 52 px / 500, centred, max 2 lines (the CTA may use 3).
  - Number punches 150–250 px / 600 with one overshoot.
  - Giant words 190–540 px / 800.
  - Small tags 28 px.
- **Every word appears on the moment it is spoken** (word time −0.06 → +0.26 s, soft blur-in). A cue holds until the next sentence
  starts; it exits with a 0.22 s blur-fade, never a snap.
- **Cues are whole sentences.** Split only at a comma nearest the middle when a sentence is over 70 characters, or at a held breath of
  ≥ 0.7 s (before the drop). Never at the TTS clause splitter's fragments ("…market / story before the crowd does").
- **Words are a separate track from the pictures** (E-044): text moves at reading speed while the pictures cut fast; a sentence carries
  across cuts. (Editor: "there is motion in images/videos but text remains at easy speed since that gives the context".)
- Voice emphasis in CAPITALS becomes **bold lowercase** in the subtitle. Gains get the mint accent and losses the counter colour, one per
  sentence.
- **Big number punches** sit above the subtitle band ($951 billion, −48%, +31%, 31%). They appear on the spoken number, not before.
- **Type as scenery:**
  - "him back." 210 px behind Huang's rembg cutout (depth).
  - Footage playing inside the letters of the giant 31%, which **snaps from full-frame footage into the letters on the word "31"**.
  - A typed line with a cursor on black, typed on the voice's own word times.

## 4 · Edit and pacing
- **Cut on the spoken word, snapped to 16ths of the 128 bpm grid** (`v(word) = round((t + VO_OFF) / (BEAT/4)) · BEAT/4`). Scene
  lengths vary from 0.5 to 3 s; ~24–30 scenes per 45 s.
- **Arc:** cosmic cold open → the past in B&W → a typed black card + silence → **the drop** (colour floods back) → data proof → the
  honest catch → the colourful end → the title → the follow screen.
- **Every frame moves.** Camera drifts never stop, plus ambient life (motes, fog, sheen, floor). Dark UI screens read as still in the
  gate unless something bright moves (E-046).
- **Gates:**
  - still seconds ≤ 20 % and **longest still run ≤ 1.5 s**
  - metronome ≤ 26 %, longest gap ≤ 1.5 s, contrast 2–15
  - linear moves ≤ 15 %
  - v8: 4 % · 1 s · 15 % · 1.37 s · 6.8 · 3 %

## 5 · Transitions: mnowak's kit, one per cut, each with its sound
Measured frame by frame (each 2–10 frames):

| Transition | Sound |
|---|---|
| colour-bar wipe (incoming shot tinted 2 frames) | whoosh |
| negative blink (1 frame) | shutter |
| halftone dot ring → white flash | riser + stinger |
| datamosh smear blocks | glitch |
| light-leak through black | airy whoosh |
| defocus-in | deep whoosh |
| shockwave rings | low boom |
| UI push | UI zap |
| white drop flash | taiko + big whoosh |
| **bloom** (zoom into a glowing point that fills the frame) | shimmer |

Never the same transition twice in a row. Text persists across transitions.

## 6 · B-roll: larger than life, metaphorical (`studio/BROLL.md`)
Two layers: **literal** A-roll and B-roll (the person, the chip, the board, the building, the ticker) and **metaphorical** B-roll that has no
literal link but carries the line's idea at a bigger scale (nebula, deep field, aurora, launches, sparks, Earth at night). The
broll-artist picks per sentence. Sources: NASA (images-assets.nasa.gov), Coverr, Wikimedia Commons, Internet Archive. Prep: 9:16 crop,
Real-ESRGAN ×4 for small sources, frames to `build/frames-section/<name>` (`prep*.sh`).

## 7 · Colour: a journey, chosen by the colorist (iron gate)
- **Start → end must mean something:** cold cosmic blue → B&W past → colour floods back at the drop (warm) → a premium midnight-indigo
  glass UI → the brand moment.
- **One accent thread** (mint #6df2a6 = "up", from the chart to the sparkline to the follow button) and **one counter** (apricot #ff9f7a =
  loss, dawn). It may survive the B&W as a single "wound" (the bleeding portfolio line).
- **Grade:** bright, never pale. True blacks, +22 % saturation, vibrance, warm highlights and teal shadows, CAS sharpen, light halation
  (`grade.sh`). Ease saturation for UI sections (`eq … :eval=frame`). Every colour is in `color.json`; `engine/color_gate.py` blocks the encode.

## 8 · Data and proof scenes
- **3D price chart** (three.js `gl.js makeRise`): glass ribbon, curtain, reflection, bloom, a counter stepping through real intraday
  bars, the % computed from closes. The camera cranes out and keeps drifting after it lands.
- **Our own portfolio app** (generic, no broker branding), labelled "Illustrative portfolio". Figures are **computed in the page** from
  real closes plus a stated weight (15.3 % NVDA, the rest flat): bled −12.2 % to Friday, +4.60 % Monday, −7.9 % since the peak. Glass cards
  slide in, sparklines draw, values count, sheen sweeps.

## 9 · The ending: the last 10 s drive to the brand
- **The title gets a creative entrance** (not a hard switch). Zoom into the glowing head of the portfolio sparkline; the dot blooms into a
  mint glow; the subject's cutout and the title emerge from it, the type behind the person; the last frames scale and blur into the
  glow, which becomes the follow screen's core.
- **Follow screen ("very sexy coloured", colorist):**
  - The Rupee Magazine wordmark, letter by letter, with a light sweep.
  - The tagline from `engine/brand.json`.
  - A Follow pill tapped by a fingertip (press, ripple) → "Following ✓".
  - Glass next-story cards gliding.
  - A neon synthwave floor scrolling under a sodium horizon, plus motes.
  - The CTA sentence as the subtitle, key words brighter.
  - It holds ~7 s with motion to the last frame.

## 10 · Music: composed in code, scored to the cut (`tools/synth8.py`, CC0)
- **Learned from the trailer references** (librosa): loudness swing 11–12 dB, 3–5 hits/s, a quiet open → peak at 60–75 % → **a true
  silence before the drop** → a final hit that rings out.
- **v8 = synthwave in a neo-noir (2049) mood** (editor: "more trendy synthwave like from 2049 movie inspired"). The film is a mood
  reference only; nothing from its score.
  - **Open:** CS-80-style brass swells that fall in pitch, sub foghorns, fog pads, a filtered 16th pulse.
  - **Past:** a cold drone, the clock, a falling piano, a sub downer, heartbeats.
  - **Silence**, then the drop: an 80s drive (four-on-the-floor kick, gated snare, 16th bass, ping-pong arps).
  - **"Zoom out":** a breath.
  - **The 31%:** half-time.
  - **App screens:** G major.
  - **The title:** a brass bloom.
  - **Follow screen:** the full groove with a short lead hook, then the last hit.
- **Key follows the colour journey:** minor through the past and the drop, major for the colourful end.

## 11 · SFX and mix
- **SFX:** Epidemic Sound (editor's paid account), one family per transition type, **aligned on each file's measured transient peak**
  (`PEAK` table in `tools/mix8.py`). The MP3s stay out of git; their ids are in `audio/es/manifest.json`.
- **Mix:**
  - voice −16 LUFS alone
  - music −3 dB, **sidechain-ducked by the voice** (threshold .04, ratio 5, attack 20 ms, release 320 ms); the voice sits ~8–10 dB over it
  - SFX 3 dB under v7 levels
  - master −14 LUFS (linear gain + `alimiter=0.7`) → true peak ≤ −1 dBFS after AAC (v8 −2.2)

## 12 · Production pipeline (copy the exemplar folder's tools)
```
script.md (locked, ## Structure)          → colorist "choose" (color.json)        → broll-artist "pick" (broll.md)
voice: connector or tools/vo8.mjs          → audio/vo-full.wav (+ atempo 1.09)
words: faster-whisper → audio/vo-words.json → python3 tools/captions8.py → audio/captions8.json
page: index.html (T = cuts on words, TR = transitions, KEYS = colour journey, CAPS = subtitles, shots)
stills: node render.cjs stills <s,s,…> noblur  → look at a contact sheet before the full render
frames: node render.cjs frames build/frames a,b  (4 workers in parallel; ~1,500 frames ≈ 12 min)
music: python3 tools/synth8.py · mix: python3 tools/mix8.py → audio/master.wav
encode: ./grade.sh build/frames audio/master.wav renders/<slug>.mp4   (runs the colour gate)
gates: engine/pacing_check.py --video · engine/transition_check.py --video · ebur128 loudness/peak
```

## 13 · Pitfalls already paid for (error-log E-043–E-047)
- Picking colours without the colorist (E-043).
- Words that leave before they're read (E-044).
- Using a TTS take without transcribing it (E-045).
- A dark end screen that reads as still for 7 s (E-046).
- Hashing or re-encoding a 133-byte LFS pointer after `git checkout --ours/--theirs` (E-047): restore from `.git/lfs/objects/<oid>` first.
- **Merging main into the branch:** verify main's copy of each conflicted file equals the branch's own last commit before `--ours`; keep
  main's version for files another session changed (e.g. `.gitignore`, `engine/color_gate.py` in #120).
- **Sync before resetting:** `git fetch` before `git checkout -B <branch> origin/main`; a stale ref silently drops the last merge.
