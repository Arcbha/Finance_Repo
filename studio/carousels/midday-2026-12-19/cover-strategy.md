# Cover + visual strategy — midday-2026-12-19 (poster-artist + colorist, Opus) → Sol

## The news, literal (SLIDE-REVIEW § Market desk)
Vedanta Aluminium Metal, listed in June after Vedanta's four-way demerger, joins a FTSE Russell global index; Nuvama estimates
about $320 million of index-fund buying, while the stock is down about 33% in 2026. Board meets 22 December on a buyback (no terms).

## Cover words (both options)
- **Claim (9 words):** `Vedanta Aluminium fell 33%. Index funds must still buy.` — tension word **must**, in red_text. No short forms.
- **Dek (data-sub, 19 words):** `It joins a FTSE Russell global index. Nuvama estimates about $320 million of index-fund buying.`
- Kicker stays `19 December 2026 · explained` (not a pre/post edition: no Open/Close date label).
- The 33% lives in the claim only; the dek carries the event and the $320 million; nothing printed twice on the cover.
- Carousel slide 1 `title` = the claim; `dek` = the dek above (planner: replace the current title/dek with these).

## Leader face (COVER-PLAYBOOK §7h) — `leaderFace: "Anil Agarwal"` (Vedanta chairman)
- Option a carries him on the cover. Option c is a no-face wild cover; then slide 7 (the board meeting) carries his real photo.
- Likeness reference: Sol downloads a real, frontal or near-frontal, well-lit photo of Anil Agarwal from any source
  (Vedanta media page, Wikimedia Commons, news photo) → `studio/posters/midday-2026-12-19-cover/assets/agarwal-ref.jpg`, URL in notes.md.
  The editor asked for this treatment through the bookmark note ("Maybe use a CEO caricature for a news item") → drawn-likeness
  exception §7c applies to option a only. Never a photoreal AI likeness.

## Artwork decision (60/40)
`coverTest.artwork = {"offered": 78, "looked": "20261128-191440-shots-34, 20261128-191440-shots-47, 20261128-191440-shots-42",
"chose": "bm-20261128-191440-shots-34-midday-2026-12-19", "why": "the editor's own note on it — a CEO caricature for a news item — and
Vedanta has a public-facing founder; its one-flat-colour face can carry the 33% fall in red", "taste": {"from": ["20261128-191440-shots-34"],
"took": "two-tone brush portrait: one flat skin colour, black brush hair/shadow, white flicks, flat ground"}}`.
`art use` done → `studio/editor-assets/midday-2026-12-19/cover-bm-20261128-191440-shots-34-midday-2026-12-19.jpg`. Shots-47 ("who scared
them") and shots-42 ("portfolio dancing") were set aside: both about the reader's mood, not this one company.

## Palette (color.json, both files written, gate ✓) — "brush ink on aluminium"
aluminium `#CDD3D8` (main ground) · mill `#EEF0F1` (light ground + plates) · steelmist `#CFDCE6` (index-fund slides) · ink `#111214` ·
soft `#3D4246` · red `#D9291F` (painted face / fall objects, display ≥ 48 px) · red_text `#A3140E` (the fall as text) · steel `#2E6A93`
(index funds' block, chips with white text) · steel_text `#1D5078` (index-fund figures). Red = the fall; steel blue = passive buying;
grey = the metal. Light grounds only; black brush is the only dark mass. Seeds p0002 + p0467, reshaped.

---

## Option a · same-art (reimagine) — the red-faced chairman
- **Route:** reimagine. Seedream 5.5 image-to-image, base = the bookmark (style anchor), second image = `agarwal-ref.jpg` (identity).
- **Medium/hand (kept):** the bookmark's two-tone digital brush painting — thick black ink strokes for hair, brows, suit, shadow planes;
  the whole face ONE flat red `#D9291F` with a darker red shadow plane; a few white specular flicks; dry-brush edges; no gradients.
- **Fresh (ours):** Anil Agarwal's likeness (grey-white hair and moustache rendered as black brush outline + bare ground, glasses
  if in the reference); dark suit in black brush; he holds a single brushed aluminium ingot flat against his chest with both hands,
  ingot painted in flat greys with black edges and one white flick. Ground = flat aluminium `#CDD3D8` (the bookmark's grey made cold).
- **Framing:** 4:5, chest-up portrait, head and ingot in the right/lower 60 %; head top at ~y 420 px, ingot across y ~1000–1180.
  Three-quarter to frontal, gaze slightly past the lens, unsmiling, same steady intensity as the bookmark. Camera at eye level.
- **Negative space for copy:** the upper-left block (x 72–560, y 140–700) stays plain aluminium ground — claim there in ink, 2–3 lines,
  ≥ 120 px; dek below it at body size. Top 124 px and bottom 92 px plain ground. No type over the face or the ingot.
- **Seedream prompt core:** colour.json `seedream` + "chest-up portrait of the man in image 2, likeness from image 2, painted in the exact
  brush style of image 1; he holds one aluminium ingot to his chest; empty flat grey space in the upper left third; no lettering".
- **Better than the reference in one named way:** the reference is a face; ours makes the face colour the data (red = the fall) and
  gives him the company in his hands.
- **Motion (`motion`):** `action` = "the ingot's bright highlight slides slowly across its brushed face and back, and his shoulders rise
  and settle with one slow breath" · `still` = "the grey ground, his head outline, all type" · `loop` = `pingpong`. No blink, no mouth
  movement, no head turn (no invented actions for a real person).

## Option c · wild — the index board takes a new name
- **Route:** new. Real-photo medium (Seedream 5.5 text-to-image, colour.json `seedream_c`), grade cool/neutral.
- **Subject:** a vintage split-flap departure board, matte black housing in a cold aluminium frame, seven rows of blank light-grey
  flaps (the index), ONE row mid-flip — its flaps a motion blur — with a small red `#D9291F` lamp lit beside it. Blank flaps only;
  Sol typesets the six still row names (real FTSE-style Indian constituents are NOT needed — use generic "INDEX" rows or leave
  them blank flaps; never invent tickers) and nothing on the flipping row.
- **Framing:** 4:5, board seen straight-on, slightly low, filling the lower 58 % (y ~560–1258); upper area is the station wall in flat
  aluminium grey for the claim. Flipping row = the focal point, on the right-hand third.
- **Negative space for copy:** claim on the wall above the board (x 72–1008, y 140–520), ink on aluminium; dek on a mill plate
  over the board's still housing, never over the flipping row.
- **Wild because:** the story becomes a place — an index is a board that changes one line, and today the line is turning.
- **Motion:** `action` = "the flaps of the one row keep flipping over in a steady clatter, and the red lamp beside it blinks on and
  off" · `still` = "the board housing, every other row, the wall, all type" · `loop` = `cycle`.
- Leader face moves to slide 7 if c is picked.

---

## Slide art briefs (Sol, Seedream 5.0 Flash from slide 3; slide 2 on 5.5). One fact per picture (`artFact`), no corner props.
If **a** is chosen, every slide is the same brush hand (one artist, one series); if **c**, every slide is the same cool real-photo hand.

| # | picture (subject · framing) | a · brush hand | c · photo hand | copy space |
|---|---|---|---|---|
| 2 | three ingot stacks of falling height = 2026 / 3 months / 1 week bars (engine bars carry the numbers; red bars) | flat painted ingots, black edges, aluminium ground | studio photo of real ingot stacks, side light | rows left half, art right; ≥ half the slide is data |
| 3 | signature-follow, coverEcho: a = Agarwal in a new pose at a factory gate, one ingot on a pallet; c = the same board seen from a platform, one commuter-scale figure from behind, the row now settled | brush | photo | text top on mill; follow footer steel_text |
| 4 | the index as a list: a wall ledger, one new line being added by a hand | brush hand + ruled sheet | photo of a printed sheet + pen | bullets left, art right |
| 5 | wild: balance scale, two identical ingots level, a steel-blue weight on one pan | brush | photo | cards over still ground |
| 6 | 52-week range as an ingot ladder: tall at ₹537, short at ₹334, close near the bottom | brush | photo | para top |
| 7 | the board room: 22 December on a desk calendar, an empty chair; c = Anil Agarwal real photo (steel duotone cut-out) beside it | brush | photo | date in red_text |
| 8 | solo follow: one ingot on aluminium ground, nothing else | brush | photo | centred line + cta |

## Desk notes for the planner (copy is final; flagged, not changed)
- **Duplicate numbers:** 33% on cover, slide 2 and slide 8 dek; $320 million on slide 4 heading and bullet 3; ₹349.15 in slide 3 dek
  and slide 6's fact. Give each one home: cover = 33%, slide 2 rows = the falls, slide 4 = $320 million once.
- **Named baselines (slide 2 rows):** label them `since 1 Jan 2026 −33%`, `3 months −16%`, `1 week −6%` (signed, Nuvama/Mint per
  `fall_33`). The −33% is the article's figure; listing-close math gives −29.6% (notes.md) — keep "about 33%" and cite both sources.
  marketMoves (pre/post only) do not apply to this deep dive.
- **Slide 3 dek:** "Friday ₹349.15" vs BSE ₹349.80 — print the NSE figure and say NSE.
- **Effective date of inclusion:** unverified — never print one.
