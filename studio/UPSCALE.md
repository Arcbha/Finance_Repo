# UPSCALE — the SOP for small pictures and clips (editor 2026-12-01, FIRM)

Editor, on the motocross cover redo: "This is fine, that's how it should be done. Establish rules and SOP of upscaling. Don't spend
tokens going online finding something." And: "Implement these rules for images, videos, carousel, reels."

**The rule:** a picture or clip we have is upscaled and used. Never search the web for a bigger copy of it (no reverse image search,
no hunting the artist's page) and never swap it for another one because it is small. Never redraw it in code (E-086, V-06).
Applies to every pipeline: carousels, posters, studio reels, Remotion reels, B-roll and video slides; editor art, bookmarks,
photos, logos, archive prints, frames and clips.

## Targets (short side, after upscaling)
| where it shows | target |
|---|---|
| carousel slide / poster (rendered at 2×, 2160×2700) | shown width × 2 ÷ 1.25 (full-bleed: ≥ 1728 px wide) — gate "Picture resolution" (poster.py: no `<img>` blown up past ×1.25) |
| carousel photo slide / clip slide | ≥ 1000 px — gate "Photo resolution" (carousel.py, images and clips) |
| studio reel (1080×1920) photo, frame or clip | ≥ 1080 px — gate "Picture resolution" (style_audit.py) |
| Remotion reel photo | ≥ 1080 px |
| fetched photo (engine/assets.py) | ≥ 1200 px — a smaller one is upscaled on download, never rejected |
| logo | ≥ 800 px long side (an SVG logo needs nothing) |

## Steps — images
1. **Keep the original** untouched (`<name>-original.*` or the bookmark copy).
2. **Upscale ×4:** `python3 engine/upscale.py <file> -o <name>-x4.png --scale 4` (Real-ESRGAN x4plus, this machine, no paid API, no
   Claude tokens). Still short of the target → a second pass on the cleaned ×4 (`--scale 2` or `--min-short <px>`), as the motocross
   cover did (246 px → ×4 → clean → ×2 = 1968 px).
3. **Clean on the ×4** (before the second pass, so the fix is upscaled too): old labels, dates, data, copy text, signatures,
   watermarks, logos burnt in (AGENTS.md: no signatures). On flat ground fill with the picture's own ground colour; on texture
   copy a patch from the same texture shifted along its grain (stripes vertical → shift vertically) through a feathered mask —
   a blur/inpaint smudge reads as a stain. A frame edge that cuts a shape (dust, cloud) is feathered into the ground.
4. **Look at a 100 % crop.** Faces, lettering and fine repeats are where the model smears; if one part fails, fix that part
   (patch, crop tighter, show it smaller) — never drop the picture.
5. **Use its pixels** as a visible `<img>` (`coverTest.base` for an editor-art cover), crops and cut-outs from the same file for
   the other slides (one artist, one series).
6. **Log** the chain in notes.md: original size → passes → final size, what was removed.

**Exception — cover pictures the studio buys** (editor 2026-12-23, chose it from a side-by-side): a Seedream cover picture that needs less
than ×2 (1280×1600 → 2160×2700) is enlarged with Lanczos + light unsharp in about 2 s (`engine/cover_build.py` `sharpen`, switch
`14_fast_cover_upscale`), not with Real-ESRGAN (about 12 min on GitHub). The editor's art, photos and smaller pictures keep the steps above.

## Steps — video (B-roll, video slides, reel clips)
- Default, any length: `python3 engine/upscale.py <clip> --min-short 1080` → ffmpeg Lanczos + light unsharp (fast).
- Hero clips ≤ 4 s that carry a face, a product or type: add `--model` (Real-ESRGAN on every frame, same fps, audio kept). Longer
  clips fall back to Lanczos by themselves.
- Then crop to the frame (9:16 or 4:5) — crop after the upscale, so the crop keeps its detail.

## Never
- Search the web for a higher-resolution copy, or swap a picture for being small.
- Redraw a small picture in code (SVG/canvas) — stopped 2026-12-01 (E-086).
- Ship a picture blown up by the browser (> ×1.25) — the gates fail it.
