# Audio & SFX — The Rupee Magazine reels

## Workflow rule: never in the first draft

Audio is a **V2-only** layer. First drafts are **silent** — visuals, copy, pacing and beat structure go through many rounds of iteration, and rendering voice or SFX against a cut that is still moving wastes generation credits and locks in timings that will change.

1. **V1 (draft)** — visuals only. No voice track, no SFX, no music. Iterate freely.
2. **Green-light** — the user explicitly approves the visuals.
3. **V2 (audio pass)** — only now generate the ElevenLabs voiceover and lay in SFX against the approved beat timings.

If you are asked for audio before a green-light, say so and build the silent version first.

## Voice — ElevenLabs

The house narrator and its exact settings (see `assets/reference/elevenlabs-voice-settings.png`):

| Setting | Value |
| --- | --- |
| Voice | **Lucan Rook — Energetic Male** |
| Model | **Eleven Multilingual v2** |
| Speed | **1.09** |
| Stability | **35%** |
| Similarity boost | **20%** |
| Style | **34%** |
| Speaker boost | **Enabled** |

These values are applied by `scripts/lib.mjs` (VOICE) on every API call —
voice id `15CVCzDByBinCIoCblXo`, `voice_settings` speed/stability/similarity/
style/speaker-boost — so every take matches without anyone touching the UI.

Use these values as the default for every reel so narration sounds like the same person across the feed. Low stability (35%) with mid style (34%) is deliberate — it keeps the read energetic and varied rather than flat; do not raise stability to "clean it up."

### Writing for the voice
Narration copy follows the brand's content fundamentals (short declarative fragments, numbers over adjectives, third-person reportage) and adds explicit pauses via break tags:

```
You are NOT trapped, Arjun. <break time="0.4s" /> You are the trap yourself.
<break time="0.6s" /> Krishna warned Arjun... Overthink long enough, and the
negative thoughts starts defining you. <break time="0.5s" /> A prison needs iron.
```

- `<break time="0.4s" />` to `<break time="0.6s" />` between beats — the pause is what lets a stat land.
- Capitalise a word for emphasis (`NOT`) rather than relying on punctuation.
- One idea per breath. If a line needs a comma-splice, split it into two lines with a break.

## SFX — variety is the rule

Every reel gets a **mix** of SFX families, never one family repeated. A reel that uses three whooshes and nothing else sounds cheap. Pull from all four groups below, and do not reuse the same cue twice in one reel.

**1. Risers & tension**
Ascending risers into a reveal, descending/reverse risers into a loss or a drop, short stab risers (under 0.5s) for a quick cut, long build (2–3s) into the headline number. Pitch a riser *down* for a negative-delta beat — it reads as the market falling without a word of narration.

**2. Swooshes & whooshes**
The brand's motion vocabulary already carries directional blur on fast travel (`--blur-travel-max`), so match audio to the travel axis: a short whoosh for a sliding strip or money note, a longer swoosh for a full-frame wipe, a soft airy pass for text fading up. Sharp, dry whooshes for cuts; longer, wetter ones for transitions between beats.

**3. Machine & mechanism noises**
This is a *mechanics* brand — lean into it. Ratchets and clicks on counting numerals, servo/stepper motor whirs on charts drawing in, a metal latch or clunk when a stat locks into place, relay clicks on ticker rows, a low motor hum under a sustained data beat. Machine cues are the brand's signature; use at least one per reel.

**4. Creative / designed one-offs**
Something with character per reel so it doesn't sound like a template: coins or note-counting foley on a ₹ figure, a vault or safe-door close on a deal-closed beat, a stamp/thud on an attribution strip, a tape-stop or vinyl-brake on a reversal, a granular/glitch texture on chromatic-aberration entries, a rubber-band snap on a `pop` motion.

### Delivery: one master .wav

Every reel ships a **single** `audio/master.wav` — all voice lines and all SFX mixed down and placed at their timeline positions. The individual mp3/wav clips stay in `audio/clips/` as working files; they are never the deliverable. Cue sheet, runner script and defaults: `guidelines/audio-render-master-wav.md`.

## Generation — scripts, not downloads

`npm run vo -- <slug>` generates the take and `npm run sfx -- <slug>` the cues,
straight into `reels/<slug>/audio/`. Nothing is downloaded and re-uploaded by
hand, which retires E-004 and E-012. If the API fails, report the exact error
in one line and give the fallback download points unprompted:

```
VO:  https://elevenlabs.io/app/flows/Mftt0A7niGRs0rMlLm1L
SFX: https://elevenlabs.io/app/sound-effects
```

Files dropped in by hand must be named `vo-full.mp3` / `sfx-NN-<family>.mp3`.

## Continuity — one performance, not stitched paragraphs

The most common audio defect is a voice track that sounds assembled: each line
starting at the same pitch, landing at the same volume, separated by identical
silences. It reads as a machine reading a list, and it undoes the visual work.

**Generate long, cut short.** Generate the whole script as **one continuous
take**, not one generation per line. A single generation carries its own
intonation arc — the model drops pitch into a full stop and lifts into the next
clause, which is exactly what per-line generation destroys. The pipeline
does not split it at all: `vo.mjs` reads per-word timestamps from the same
take, and `mix.mjs` places the whole take once — so there are no voice seams. If a single line must
be re-taken, regenerate it **with its neighbours as context** in the prompt
text and cut it back in, rather than generating that sentence alone.

**Let `<break>` carry the rhythm, and vary it.** Uniform breaks are the
tell. Use the length as punctuation:

| Break | Where |
| --- | --- |
| 0.15–0.25s | Inside a line, before a number, for emphasis |
| 0.3–0.45s | Between clauses of one thought |
| 0.6–0.8s | Between beats, normal |
| 1.0–1.2s | Before the single most important number in the reel |

Never two identical breaks in a row. Never a break longer than 1.2s — that is
a visual breather's job, not the voice's.

**Butt-join, don't gap.** When assembling clips into `master.wav`, join them
on the breath, not on silence. Trim each clip to the last sample of speech,
then place the next clip so the gap is exactly the intended break. Leftover
head and tail silence from separate generations stacks up and produces the
stop-start feel.

**Crossfade every seam.** 15–30ms crossfade at every join. Long enough to kill
the click, short enough to be inaudible. Never a hard butt cut on a waveform.

**Match room across seams.** All voice clips must come from the same
generation session and the same settings. A re-take generated hours later with
a different model version will sit at a different level and brightness, and
the join will be audible however well you crossfade. If you re-take one line,
listen to the two seams around it before accepting it.

**Level continuity.** Normalise the voice track as a **whole**, after
assembly, never clip by clip — per-clip normalisation flattens the
performance's dynamics and makes every line the same loudness, which is the
stitched-paragraph sound. Target −16 LUFS on the voice bus.

**Continuous ambient bed.** Run one quiet bed under the entire reel — a low
room tone or a sustained sub, −34 to −28 dBFS. It is inaudible in isolation
and it is the thing that makes the voice feel like one recording in one space
rather than clips in a row. It never stops, including under the visual
breathers.

**Audit:** play the voice track alone with your eyes closed. If you can hear
where the cuts are, the joins are wrong.

## Mixing
- Voice is always forward; duck SFX 6–9 dB under narration.
- SFX ride *across* seams, not on them. A cue that starts exactly where a voice
  clip starts advertises the join; offset it 80–150ms either side.
- One accent per beat. Two cues landing together read as a mistake, not emphasis.
- Match the cue to the motion curve: `enter` (ease-out reveal) → transient cue on the settle, `draw` (continuous push) → sustained cue that fades, `pop` (sine up-down) → short two-part cue.
- Land the transient on the frame the motion *settles*, not the frame it starts.
- End card: let the last SFX tail ring out under the wordmark; no cue over the "Follow us →" pill.
