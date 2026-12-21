# Cover asset provenance · premarket-2026-12-21-cover (option a, chosen)

- **Chosen concept:** a — same-art reimagine, STUDIO PICK (cover-strategy.md; `carousel.json coverArt.pick "a"`).
- **Plate:** `assets/seedream/option-a.png` · 1280×1600 RGB · sha256 cc66e15c042f74f7cdd96d53fa034d102b399818d1726161a7e53ca3da0f1736
- **Model / receipt:** `assets/seedream/option-a.seedream.json` → dola-seedream-5-5-261028 (Seedream 5.5), request_sha256 1b321c9c12501a08b65e0f2150e56dbe681222c5e606f2455cb02295d9ee7942 (0.028 USD).
- **Lineage (editor artwork, untouched):** `studio/editor-assets/premarket-2026-12-21/cover-bm-20261207-172447-shots-12-premarket-2026-12-21.jpg`
  (artwork bm-20261207-172447-shots-12-premarket-2026-12-21, 1028×2000, sha256 31ca7628bf1f72055b80ba3d366450e7ed8c65184ab2b44ddc071c4ca7a503db).
  FunRun panel crop x 45–360, y 1268–1662 → `assets/funrun-ref.png` (315×394), upscaled ×4 with `engine/upscale.py --scale 4`
  (Real-ESRGAN x4plus → 1260×1576) → `assets/funrun-ref-x4.png`, passed as `--ref` to Seedream (i2i). Panel lettering not carried over.
- **Brief:** cover-strategy.md option-a Seedream paragraph (three rising ridges, runner leaping off the third, lime marker trail from a
  star, two doodle ticks, empty sky top-left; placement per strategy) + color.json palette steer (#9CCBEA / #3F6B3A · #23401F /
  #FAFAF7 / #D4F03C). No text baked in; headline/dek set in type by the layout engine later.

## Slide plates (Seedream, ref = funrun-ref-x4.png, 1280×1600, receipts beside each file)

| slide | plate | model | sha256 (12) | subject |
|---|---|---|---|---|
| 2 | `studio/carousels/premarket-2026-12-21/assets/seedream/slide-2.png` | 5.5 | cdff88555167 | three hills scaled to Nifty 50 / Bank / IT, lime line on tallest, doodle flag each |
| 3 | `…/assets/seedream/slide-3.png` | 5.0 Flash | fadb2875a1fd | headland, strait, runner passing doodle baton to far-shore figure, lime trail |
| 4 | `…/assets/seedream/slide-4.png` | 5.0 Flash | ea6d8285bf12 | ₹10 coin on gravel path, chalk line rolled downhill |
| 5 | `…/assets/seedream/slide-5.png` | 5.0 Flash | a66cd3bc5ae1 | runner carrying amber jerrycan up steep slope, steeper lime trail |
| 6 | `…/assets/seedream/slide-6.png` | 5.0 Flash | ec98b967e7a3 | unbranded memory stick + unbranded running shoe on rock, doodle droop lines |
| 7 | `…/assets/seedream/slide-7.png` | 5.0 Flash | 37e92bd7b049 | blank wooden trail signpost on ridge, lime trail leading to it |
| 8 | `…/assets/seedream/slide-8.png` | 5.0 Flash | e3a30a43cd71 | runner sitting on crest tying shoelace, next ridge behind |
