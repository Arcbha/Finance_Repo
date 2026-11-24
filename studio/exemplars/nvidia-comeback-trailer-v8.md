# Exemplar: nvidia-comeback-trailer v8 (2026-11-24) — the cinematic narrated trailer

Editor: **"This is the level we wanted to achieve."** Start every trailer from `studio/TRAILER-PLAYBOOK.md`; B-roll from `studio/BROLL.md`.

- **Render:** `studio/reels/nvidia-comeback-trailer/renders/nvidia-comeback-trailer.mp4` (49.2 s, 1080×1920, LFS) · contact sheet
  `renders/contact.jpg`.
- **Story:** Nvidia +31% in a day ($951 bn) as Jensen Huang returns as CEO; still 31% below the October peak. USD only.
- **Built from:** `index.html` (24 scenes on the voice, mnowak transitions, colour journey, subtitles), `gl.js` (three.js chart),
  `script.md`, `color.json` (colorist), `tools/` (vo8.mjs · captions8.py · synth8.py · mix8.py · sr.py), `prep*.sh`, `grade.sh`, `render.cjs`.
- **Gates:**

  | Gate | Result |
  |---|---|
  | Still seconds | 4 % |
  | Longest still run | 1 s |
  | Metronome | 15 % |
  | Longest gap | 1.37 s |
  | Contrast | 6.8 |
  | Linear moves | 3 % |
  | Loudness / true peak | −14.1 LUFS / −2.2 dBFS |
  | Colour gate | ✓ 34 tokens |

- **What made it the level:**
  1. Narration in full sentences, the same words in the subtitles, word by word on the voice.
  2. Words at reading speed while pictures cut fast.
  3. Metaphorical, larger-than-life B-roll per sentence.
  4. A colour journey that means something.
  5. The drop on the line that turns the story.
  6. The honest catch as the second insight.
  7. A creative title entrance (bloom).
  8. A brand follow screen with motion to the last frame.
  9. An original score whose key follows the colour.
- **Path to the level:** v1–v8 editor notes, each now a rule in TRAILER-PLAYBOOK §1–§13 (notes.md has the per-version log).
