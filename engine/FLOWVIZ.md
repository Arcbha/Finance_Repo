# FLOWVIZ — the daily flow chart reel (editor 2026-12-10)

> "I want to exactly replicate these graphs visualisation with our context. Each day this should be generated for one topic — maybe a large cap company which everyone knows or is in headlines, or about a macroeconomy topic pertaining to India economy." · "Fifth daily slot at 11 AM" · "Take the reference colours exactly so that we can check our content matches 100% to his, which is the agenda" · "9:16 reel".

**Replicate mode, permanently.** The three reference reels are the template: same chart grammar, type, colours, paper, particles, layout. Ours: the subject, the words, the data (two sources) and the brand mark. Code-built end to end, with no image model.

## 1 · The three looks (studio/flowviz/looks.json)
| Look | Grammar | Reference | Use for |
| --- | --- | --- | --- |
| **A** | breakdown: sources → one total (dark hub bar) → uses, horizontal | Ryanair €80.14 a passenger | a company's P&L per unit (per passenger, per order, per ₹100 of revenue) |
| **B** | split: one or two inputs on top → hub line → 4–6 uses fanned below, vertical | US $1 of tax → $1.37 | "for every ₹1…": Budget, GST, a ₹100 bill, fuel price |
| **C** | rank: two dated columns, bands cross as the order changes | oil producers 2014 vs 2024 | top-10 tables that moved: states, trade partners, market caps, sectors |

Calibration replicas (their figures, never published): `studio/flowviz/calibration/{ryanair,usbudget,oil}` with `compare.jpg` / `compare.mp4` (reference | ours). A change to the runtime must keep all three matching: re-run `render` + `compare` on them.

## 2 · Topic (every day 11:00 IST, weekends too)
- **Companies only, with high consumer recall** (editor 2026-12-15: "only for companies for now which have higher recall value among consumers like Adani, Reliance, Zomato, Ather, Tata, Indigo etc. as these are mainly for engagement metrics"): the subject is ONE company an ordinary Indian consumer already knows by name and uses, sees or argues about daily (Reliance/Jio, Tata group names, Adani, Zomato, Swiggy, Ather, IndiGo, Maruti, Paytm, Nykaa, Amul-class household brands…). Not a niche, B2B, bank-balance-sheet or low-recall name, however large its market cap. **No macro topics for now** (Budget, GST, RBI, fuel tax, states…): paused, not deleted; the editor will lift this. Pick by recall first, then today's headlines. `flowviz.py topics` lists the last 30 days; its `side` is always `company`.
- No subject twice in 30 days; don't use the same look three days running.
- The subject must be a flow: amounts that add up (A/B) or one ranked list at two dates (C). If the numbers don't add up, it's the wrong topic.

## 3 · Spec — `studio/flowviz/<slug>/flow.json`
Design space 720×1280 px (captured ×1.5 → 1080×1920). `columns` (pos, thick, align center|start|end|justify, gap, labelMin, labelSide, header) · `nodes` (col, value, color = palette key, label = lines of runs `{t, s, c, img}`, `labels` for a second label such as the value inside a rank band, `hub`, `segmented`) · `links` (from, to, value, valueTo for rank charts) · `scale` px per unit · `particles` · `title` (`**x**` = highlighter, `__x__` = regular weight) · `subtitle` · `footer` · `brand` · `sources` (two) · `topic` · `look`. Type ladders are measured off the references (`times` = A, `lora` = B/C with `styles` overrides). Flags: `{"img": "flags/in.png"}` (round, from flag-icons).

## 4 · Gates (`flowviz.py render`)
spec check (bands balance per node, each printed number = its bar, two sources, brand) → **colour gate** (color.json = the look's palette, chosen_by editor) → capture → **layout** (no text overlap, all inside the frame) → **loop** (frame N ≡ frame 0, seam step ≈ normal step) → audit.txt → preview (RM Inbox → Studio). The reels end ~1075 px (design) like the references, below the usual 1500/1920 safe line: replica wins.

## 5 · Motion
Dash particles only; the chart never moves. Each dash travels a whole number of laps per loop plus a periodic wobble, so the clip loops without a seam. Speed ≈ 30–45 design px/s along the band, as in the references. Silent track (the editor adds music in Instagram).

## 6 · Built by code (`engine/flow_build.py`, switch `16_flow_build` in studio/model-routing.json)
On for every reel since 2026-12-23 (test flow-2026-12-23-v3): code makes the reel and the planner never starts: **facts** (flow_facts.py picks the company and reads Screener; flow_filing.py confirms every figure in the company's own exchange filing, one column, one unit) → **words** (one DeepSeek call for headline and caption; a line that fails its check is the code's own) → **chart** (look A or B, refitted by measurement) → **desk** (one Sonnet look at the frame; at most one headline fix) → **render** (the gates of §4). Two calls, three or four with a fix. Each step keeps its file, so a retry goes on from the first one missing.
- No company confirmed → the planner runs the reel as before. Look C and an editor's note about anything but a listed company stay with the planner.
- **Filing links:** `studio/flowviz/filings.json`, by quarter and symbol. A wrong link only fails the check. When a new quarter is out (late January, May, July, October) add its links, then `python3 engine/flow_filing.py probe`; companies without a link come last.
- The cost total and so the operating profit must agree too: where Screener counts a one-off among the costs and the filing does not (Trent, Nestlé, Britannia in the September 2026 quarter), the company is skipped.
- After two look A days a company look B fits is taken first; if none fits, look A runs again.
- A live reel that stops at any step goes to the planner.
- Test: a `-vN` slug never enters topics.json and stops instead of going to the planner.
