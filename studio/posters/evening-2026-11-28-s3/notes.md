# evening-2026-11-28-s3 — slide-3 signature art

Slide 3's text: the Finance Ministry says festivals and weddings may push prices higher, and the RBI says a "rate hike or a pause" is ahead. The art is a pressure cooker on a lit gas ring, seen through a thermal camera. The whistle weight is the hottest point. Steam curls up and left toward Instagram's Follow (a natural pointer for the carousel's follow arrow). The lower-left 60% stays cold and open for the slide's text and the follow footer, which the carousel sets. No baked copy.

- Palette: the colorist's color.json for this carousel, copied unchanged (same tokens as the cover).
- Look: a thermal-camera heat image with no outlines, which differs from the cover's outlined cartoon. HUD corner brackets and a crosshair frame the cooker. The camera's spot readout "6.09%" (26 px, object print, F1: MoSPI via policyedge.in + Reuters/kfgo) is the only text, because gate "Text roles" needs one [data-t] element.
- New move: thermal-camera-posterised-object (recipe `recipes/thermal_cooker.py`).
- Loops: 1) first render; 2) added the lid handle stacked over the body handle (the pressure-cooker tell), widened the crosshair, and moved the readout clear of it. Audit PASS.
- Open doubt: the "6.09%" readout is small object print. Remove it if the carousel's slide-3 text already carries the figure and the gate allows an image with no text.
