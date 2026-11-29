# Music library (editor 2026-11-18: "open source synthwave audio embedded … which can be boosted")

**Carousels never use it** (editor 2026-11-29: "dont put sound in carousals we will do manually from insta"): no `music` in carousel.json; gate "No sound". The library stays for reels.

Music embedded in our own video files, so a post can be **boosted** (paid promotion): Instagram's in-app music library usually
blocks boosting, our own track doesn't. Only licences that allow commercial use and edits: **CC0 · public domain · CC BY · CC BY-SA**.
Never NC (non-commercial) or ND (no derivatives), and never a "CC0 vinyl rip" of a commercial album (mislabelled uploads are common
on the Internet Archive: The Midnight, Perturbator… are NOT free).

One folder per track: `studio/music/<id>/track.mp3` + `meta.json` (title, creator, licence, source, `credit` line, loudness map,
sections). `python3 engine/music.py ia <archive.org identifier>` fetches one (licence-checked) · `python3 engine/music.py scan <id>`
maps its loudness so you pick the section · `python3 engine/music.py list`.

Use in a carousel: `"music": {"track": "<id>", "start": 80, "gain_db": 0}` in carousel.json → `engine/carousel.py` lays one continuous
stretch of the track across the video slides in order (each swipe continues the song), normalised to Instagram loudness
(−14 LUFS, true peak −1 dB), `gain_db` boosts or trims on top, short fades at each slide edge, and the `credit` line is appended to
the caption for CC BY / BY-SA. Audit gate "Music licence".

## Our own cues (editor 2026-11-19: "the audio has to be rendered as well, something synthwave")
`python3 engine/synthwave.py <id> --bpm 96 --key A --bars 24 --seed N` composes and renders an original synthwave cue in code (kick, gated snare, hats, sidechained saw bass, detuned pads, delayed arp lead, risers; i–VI–III–VII) → `studio/music/<id>/` with meta.json (CC0, no credit needed). A new seed or key gives a new cue; give every post its own.

## Trailer taste (editor's references, 2026-11-24 — measured with librosa; details in studio/reels/nvidia-huang-comeback/notes.md)
A launch / trailer cue is not a loop. Aim for: tempo 108–144 · 3–5 hits per second · sub (< 80 Hz) under ~45 % · ~11 dB loudness swing
(p90–p10 of half-second RMS) · quiet open → peak at 60–75 % → a dip or a hard silence (0.2–0.3 s, true digital silence) before the last push →
one final hit that rings out into silence. Score it to the shot clock (sting on frame 0, silence before the drop, hits on the cuts).
Worked example: `studio/reels/nvidia-huang-comeback/tools/trailer_cue.py` → `studio/music/nvidia-trailer/` (CC0, built on engine/synthwave.py's instruments).
