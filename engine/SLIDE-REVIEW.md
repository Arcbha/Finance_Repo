# Carousel review from the export

Before commissioning art, read the original editor message, any Astra feedback and the applicable house rules. Carry each correction into the writer, artist and desk briefs, including on retries. Record which line or visual changed for each correction. Flag unavailable feedback honestly.

1. Write the story in one sentence for someone who missed the news. Name the company, what happened, why and the financial effect the sources support. Put the subject and expense on the opening screen. For a freight story, say “shipping parts by air” or “air freight” up front. Replace “Rico paid this” with “Rico spent [verified amount] shipping [verified goods] by air in [period]” only when the sources establish all four facts. Distinguish total freight from extra cost. Never infer the cause, payer, profit impact or comparison. Remove placeholders before render.
2. Prefer a picture when it explains the point faster. On a single-story carousel, slide 2 shows the evidence. Use a graph for comparable figures, including Rico's freight costs if verified. Use labelled bars from zero for costs or a line for a time series. Label units, periods, values and the takeaway. Verify each mark against notes.md. Never substitute a stock chart or invent a baseline. With only one verified figure show the actual process, route or document and explain the data gap. Preserve explicit multi-story assignments.
3. Slide 3 explains the consequence with a concrete image. Inspect the exported slide at phone size. Reject empty or obscured art, clipped lines, orphan fragments, surprise text entrances and a follow prompt competing with the explanation. Keep the complete sentence visible while it is read.
4. For machinery lock the housing, mounts, perspective and lettering. Specify only physically possible motion, such as a fan spinning on its fixed shaft. Watch the final MP4 through the seam, step through the beginning, middle, end and fastest movement. Reject twisting, detached parts, melting edges, flicker or text drift even if motion scores pass. Use the existing code fallback on a damaged take, preserving rigid pixels. Never approve a bad take to save a render.

After rendering, the desk reads the exports without the brief first, then checks against the sources. Run
`python3 engine/slide_review.py <slug>` and fill its JSON in `studio/carousels/<slug>/slide-review.json` before jobs.py done. Keep the export hash. Reinspect after changes. Each field needs a distinct concrete observation.

- readerTakeaway gives the standalone story in the reader's words.
- rulesApplied names the editor or house rules and specific changes made.
- comparableFigures is true when the sources give like-for-like figures for the central claim, otherwise false.
- proofKind is graph, diagram, photo or document. proofEvidence identifies the plotted values, units, periods and notes row, or why comparable values are unavailable and what the picture proves.
- slide3Visual describes the visible subject, its relationship to the words and whether the full line stays readable.
- motionN describes what moved, which landmarks stayed fixed and what happened across the seam on slide N.

Fix defects before signing. Keep the existing desk.md final verdict and cold read. If review is impossible, report the missing evidence and leave the job open.

## Market desk and cover options

Before art, write a literal sentence naming the event and the affected market. Give every subsequent line a different job. Read without the art. If a reader has to decode a visual pun to identify the event, replace the pun. Delete a strapline that paraphrases the headline. Separate coincident news unless the sources establish a causal link. Use “US tech shares fell after the inflation report” when supported. Avoid cooling chips, escaping heat and trades that “let go”.

Read adjacent sentences aloud. What question did the first raise? The next must answer it. Use a plain description if a term adds no value. When rate expectations matter, explain what investors thought the US central bank might do and why it mattered, only if sourced. Never insert a standalone glossary sentence to satisfy the jargon check. Remove unrelated target prices and commodity quotes from a slide on rates.

Give figures one home per slide. The table shows levels, signed moves and bases. The paragraph gives the supported interpretation without repeating a single table value. Verify every printed row against the final image and include it as one complete string in slide.copy for raster slides. Inspect the cover headline and every supporting line together, including the actual letter positions over the artwork. Move copy into clear space or add an approved opaque backing before offering either option.

For premarket and postmarket slide 2, put marketMoves on the slide. Each key holds the underlying positive prices and a notes.md citation covering both values. Compute 100 × (value − baseline) / baseline, round half up to two decimals and include a sign except for zero. The following are synthetic format examples.

- Before trading use the same GIFT Nifty contract's previous close, with timestamp and expiry checked. Example `{"GIFT Nifty":{"previousClose":26000,"value":25885,"cite":"F1"}}` prints “GIFT Nifty 25,885 −0.44% vs previous close”. Label it indicative. Never pass off futures versus yesterday’s cash index as the actual opening change.
- After trading use Nifty 50, Sensex and Bank Nifty rows. Example `{"Nifty 50":{"open":20000,"value":20125,"cite":"F2"}}` prints “Nifty 50 20,125 +0.63% vs open”. Keep the daily change versus previous close separately labelled where required. If reporting the opening gap, compare the actual cash open with the same index's prior close. Retrieve missing inputs before writing a directional claim.

The final desk checks the explanation, all repeated claims, the precise comparison period and the source rows. Record corrections under rulesApplied. A technical pass alone cannot assess whether the story makes sense.
