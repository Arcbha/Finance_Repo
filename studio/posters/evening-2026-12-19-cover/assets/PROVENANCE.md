# Cover asset provenance · evening-2026-12-19-cover (option a, chosen)

- **Chosen concept:** a — "The seaman walks inland" (studio pick, concepts.json `chosen: "a"`, editor authorised the studio selection).
- **Plate:** `assets/seedream/option-a.png` · 1280×1600 RGB · sha256 a853e0c7ba046714ed6f8a7dd73a52d0c5a199ea9604770261a8edbe9e47f429
- **Model / receipt:** `assets/seedream/option-a.seedream.json` → dola-seedream-5-5-261028 (Seedream 5.5), request_sha256 5f75f32af8f77969f6c467dd8a9bf6ff7c0d317a692b4602f10853bda205a3cd
- **Lineage (editor artwork):** `studio/editor-assets/evening-2026-12-19/cover-bm-20261128-191440-shots-16-evening-2026-12-19.jpg`
  (artwork bm-20261128-191440-shots-16; sha256 79eb402e2003e89a…), upscaled ×4 with `engine/upscale.py --scale 4`
  (Real-ESRGAN x4plus, 500×404 → 2000×1616) to `assets/refs/cover-bm-20261128-191440-x4.png`
  (sha256 d1e23278f2fe81e5…) and passed as `--ref` to Seedream for the reimagine (i2i).
- **Brief:** cover-strategy.md option-a Seedream paragraph verbatim + `color.json` `seedream` style string. No text baked in.
- **Inspection (measured on the plate):** top 130 px 99.9% plain cloud-blue sky (wordmark room); art ends at row ≈1183 (0.74 h),
  below it 99.9% plain cream paper F3EEE2 to the bottom edge (text zone); yellow oilskin subject centred at x 0.48; brick rails
  run to both frame edges and cross behind the boots; no lettering/numbers/logo pixels in the paper band.
- **Next:** headline/dek are engine typeset by poster.py (Art 120 px Fraunces 800, "first inland" #9E2F22) — not rendered in this stage.
