# Belrise evening deep dive

| Slide | Slot | Idea |
|---|---|---|
| 1 | signature | Belrise plans ₹898 crore aircraft-parts deal |
| 2 | data | Aercal’s annual sales grew |
| 3 | signature-follow | Belrise shares jump ahead of approval |
| 4 | explainer | Aercal makes aircraft skins |
| 5 | wild | Belrise seeks a European supply chain |
| 6 | proof | Belrise pays a premium to annual sales |
| 7 | explainer | Spain must approve Belrise’s deal |
| 8 | end | Follow the deal beyond the headlines |

## Spacing

Selected cover a. Set pages at 1080 × 1350 px, left/right margins 72 px. The wordmark owns y 0–124; begin the slide's text at y 136. Keep the main body and chart labels inside y 136–1180 and the footer baseline near y 1256. Use the approved Sofia Sans Extra Condensed cover display, Inter body and the slide title hierarchy in `engine/runtime/grammar.css`.

| Type / pair | Planned size or gap |
|---|---|
| Date and kicker | 22–28 px |
| Cover claim | 150 px target, 120 px minimum |
| Body slide headline | 88 px (72 px for a long headline), line-height 1.02 |
| Dek / copy | 30 px, line-height 1.36–1.4 |
| Independent figure (when in plan) | 150 px maximum, one hero per slide |
| Chart labels / footer | 22–28 px / 20–24 px |
| Date/kicker → headline | 28 px; grammar starts at 24 px, increase if required by measured gap |
| Headline → dek | 24 px (grammar starts at 22 px); 32 px for body-sized copy |
| Headline → separate figure | 32 px |
| Figure → its caption | 12 px |
| Dek → chart or body block | 36 px |
| Caption → body | 24 px |
| Paragraph or list item → next item | 16 px minimum |
| Body → new section label / footer | 32 px minimum |

Use grammar's flex flow for each text zone, with the same measured gap for repeated role pairs within a layout (±16 px). Check all text against its actual bounding boxes. Keep art separate from copy, using a solid panel when necessary and keeping each picture whole. Change the open space, picture zone or line breaks to fit a long block before tightening text rhythm.

| Slide | Zone and spacing direction |
|---|---|
| 1 | Date y 136; headline follows with 28 px measured gap; dek follows the complete claim with 24 px minimum; ticker 16 px below the dek. Keep the entire stack above the fuselage and the moving tarp, clear of the sky-to-grass boundary. |
| 2 | Begin heading and dek at y 136; set the two zero-baseline bars as the main proof under the dek, allowing 36 px above the chart. Use a separate picture column or lower zone; leave the label, bar and marker text free of the picture. |
| 3 | Keep heading/dek in the calm upper band and the crane/fuselage in the lower zone. Put the follow call inside a clear footer area with at least 32 px free of body copy. |
| 4 | Keep the title/dek in an upper text zone; a large contiguous picture of the forming jig starts below the text block with at least 36 px separation. Any declared annotation goes in clear space beside the relevant part. |
| 5 | Place heading/dek above the apron art; use one uninterrupted picture zone below, separated from the text by 36 px. Any declared place labels remain legible inside the picture zone. |
| 6 | Use full title width for the long claim, then the dek. Keep the proof picture in its own column/zone and leave at least 36 px before any separate figure. |
| 7 | Headline and dek start at y 136. Reserve the lower clear area for any planned timeline rail (36 px after the preceding block); keep the gate photograph in a single picture zone. |
| 8 | Give the follow heading and CTA generous space within the upper clear graphite zone; at least 32 px between separate body blocks. Keep the rivet image within one lower picture zone and preserve the brand logo's clear area. |

Before final render, run `python3 engine/spacing.py evening-2026-12-21` and verify the contact sheet after correcting overlaps, clipping or measured spacing failures.
