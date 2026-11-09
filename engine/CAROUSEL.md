# Carousels — spec and copy rules

`python3 engine/carousel.py <slug>` renders `studio/carousels/<slug>/carousel.json` into 4:5 slides (1080×1350):
`out/NN.png` (stills) and `out/NN.mp4` (video slides), `contact.jpg`, `audit.txt`, `caption.txt`, and the RM Inbox
preview (Studio tab → Carousels, with a Share / Save button for the full-size files). Exit 1 = an audit gate failed.

## carousel.json
```json
{
  "story": "<news/inbox slug — the source guard reads its meta.json>",
  "title": "<working title>",
  "theme": "launch | ember | noir | paper",
  "facts": "<where the two-source facts live, e.g. studio/reels/<slug>/notes.md>",
  "slides": [ … 3–10 slides … ],
  "caption": "<the Instagram post caption>"
}
```
Text fields take the script emphasis marks: `*accent*`, `*^gain*`, `*_loss*` (one per line).

| type | fields | use |
|---|---|---|
| `cover` | `title` (≤ 9 words), `kicker`, `sub`, optional `figure` + `figureLabel` + `cite` | slide 1, always. The hook: stakes in the viewer's money. |
| `figure` | `value`, `label`, `note`, `kicker`, `tone` pos/neg, **`cite`** | one hero number and what it means |
| `chart` | `series` {`file`, `key`, `label`} (a prices.json) or {`points`, `label`}, `from`, `to`, `title`, `kicker` | the % is **computed** from the first and last point (never typed); tone follows the sign |
| `steps` | `title`, `items` [2–4 × {`text`, `value`, **`cite`** when `value` is a figure}] | a worked example, a process, a list |
| `compare` | `title`, `left` / `right` {`label`, `value`, `note`, `tone`, **`cite`**}, `vs` | before/after, A vs B |
| `statement` | `text`, `note`, `kicker` | one sentence that turns the story |
| `photo` | `image` (repo path, ≥ 1000 px short side), `title`, `note`, `kicker`, `credit` | a real asset, duotone with a scrim |
| `clip` | `src` (studio reel slug or repo .mp4), `from`, `to` (2–60 s), `y` (0 top … 1 bottom of a 9:16 source), `title` | a video slide cut from a reel, cropped to 4:5, chrome burnt in |
| `end` | `line`, `cta` | last slide, always. Brand only, no third-party marks. |

Every slide gets the top bar (wordmark + n/N), the spine line with the progress dot (it runs off the right edge into
the next slide, so the swipe reads as one strip) and the footer (Swipe → on the cover).

## Copy rules (the reel rules, adapted for reading)
- **Slide 1 stops the thumb**: the viewer's money in ≤ 9 words (T15 stakes-first, T26 arresting frame). Never a topic label.
- **One idea per slide**, ≤ 38 words a slide, headings ≤ 12 words. Each slide ends on a reason to swipe: the next slide answers it (BUT / THEREFORE between slides, never "and then").
- **Plain Indian English** (T31): clauses ≤ 10 words, no slop list (engine/script_check.py), numbers over adjectives, talk to "you".
- **One hero figure per slide, and a figure lives in one place** (V10). Every figure carries `cite` → a notes.md row with two sources; hypotheticals are framed as an example.
- **The last line loops to the cover** (V11) and the CTA grows from it (save / send to a friend). No buy/sell call.
- **Never name or show the news source** (T36) — not on a slide, not in the caption.
- Mix: 6–8 slides is the sweet spot. Use a `clip` when a reel already shows the moment moving (the round trip, a chart drawing); put it mid-carousel, never as slide 1.

## Audit (audit.txt)
Slide count 3–10 · opens on a cover · closes on the end card · cover headline ≤ 9 words · words per slide · one hero
per slide · text fits its box · safe area (72 px sides) · text contrast (WCAG AA, large ≥ 3:1) · every figure cited ·
one number, one place · source never shown · end card clean · photo resolution.
