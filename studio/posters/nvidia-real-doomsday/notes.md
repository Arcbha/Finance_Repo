# NVIDIA — "Real Doomsday" poster (portrait still, 4:5, 2160×2700)

Replicate mode (AGENTS.md, editor 2026-11-24): the editor's orange-halftone hero reference, rebuilt with our own subject, words, data and wordmark.
Nothing from the reference carries over: no brand name, logo, copy text or person.

## Data (closes, two sources, agree exactly)
| Date | Yahoo (NVDA) | Nasdaq.com | Move |
| --- | --- | --- | --- |
| 2026-11-19 | 145.98 | $145.98 | |
| 2026-11-20 (Fri) | 125.53 | $125.53 | −14.01% → "−14.0%" |
| 2026-11-23 (Mon) | 165.05 | $165.05 | +31.48% → "+31.5%" |
Sources: query1.finance.yahoo.com/v8/finance/chart/NVDA · api.nasdaq.com/api/quote/NVDA/historical (fetched 2026-11-24; Nov 24 intraday excluded).

## Asset
- Photo: "Jensen huang stanford 2026-04-30 011.jpg" by Anders Eidesvik, Wikimedia Commons, CC BY 4.0 (credit on the poster):
  https://commons.wikimedia.org/wiki/File:Jensen_huang_stanford_2026-04-30_011.jpg (frontal gaze, matching the reference's straight-to-lens model)

## Rebuild
1. Download the photo as `huang-011.jpg`. Make `mask-isnet-general-use.png` with rembg (`isnet-general-use`, only_mask). Copy `engine/runtime/fonts/Archivo.ttf` in.
2. `python3 build_layers.py <dir>`: writes figure.png (silhouette + face spotlight), bg.png (halftone + glow) and dots.png, driven by layout.json.
3. `node render.cjs <dir> out.png 1120 222 588`: DOOMSDAY fitted to 1120 CSS px, cap tops at 222 / 588, rendered at 2× → 2160×2700.
