# Rendering the master .wav

One reel ships **one audio file**: `reels/<slug>/audio/master.wav` — 48 kHz
stereo, every voice word and every SFX cue at its timeline position. Remotion
plays it under the video automatically once `reel.json.master` is set (the mix
script sets it).

```
npm run mix -- <slug>
```

## What the script does (`scripts/mix.mjs`)

| Step | Value |
| --- | --- |
| Voice | `vo-full.mp3` — the single continuous take — loudness-normalised as a whole to **−16 LUFS**, placed at `voiceOffset` (0.35s) |
| SFX | each cue from `sfx.json`, placed at its resolved `at`, trimmed by `gain` dB |
| Duck | SFX bus drops **−7 dB** under every voice span (words merged across gaps < 0.35s), 120 ms ramps |
| Bed | brown-noise room tone, 30–160 Hz, **≈ −31 dBFS RMS**, under the whole reel |
| Tail | 0.5 s pad after the end card |
| Peak | **ceiling −1 dBFS** — attenuate only. (The old spec normalised *up* to −1 dBFS, which lifted the voice to ≈ −12 LUFS and pushed the bed out of its −34…−28 range.) |

It writes `audio/mix-report.json` (the audit reads it) and sets `reel.json.master`.

## Rules

- The cue sheet (`sfx.json` + `timings.json`) is the source of truth. Re-run the
  mix on any change; never edit `master.wav` in place.
- Keep `audio/` complete — a master with no clips behind it can't be revised.
- One accent per beat: cues within 0.1 s of each other are flagged by
  `npm run sfx -- <slug> --check`.
- If the voice changes, re-run `npm run mix`; `at` expressions like
  `"price+0.4"` or `"word:₹3,600-0.1"` follow the new timings automatically.
