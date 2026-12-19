# Desk final · midday-2026-12-19 — Vedanta Aluminium Metal: FTSE Russell inclusion vs a 33% fall in 2026

**Verdict: NOT PASS — 3 fixes** (plus the technical gates below that the desk does not own). The story is right,
safe and readable; the arithmetic on one slide contradicts the headline number, and the fresh reader (E-105) failed.

## What the exports say (my read, then checked against notes.md)

Bar-by-bar against notes.md (all F rows have two sources):

| slide | claim on screen | notes.md row | verdict |
|---|---|---|---|
| 1 | 33% in 2026; joins FTSE Russell; $320 mn Nuvama | `fall_33`, `ftse_inclusion`, `passive_320` | OK; "must still buy" is the mechanism, not a call |
| 2 | −33% 2026 / −16% 3-month / −6% 1-week | `fall_33` (Mint: YTD −33%, −6% 1w, −16% 3m) | figures match; bars/labels differ (audit) |
| 3 | listed 15 Jun; first close ₹495.90; Friday ₹349.15 | `listing_jun15`, `fall_33` | **FIGHT**: 349.15/495.90 = −29.6%, not −33% |
| 4 | Nuvama est. $320 mn; labelled estimate | `passive_320` | OK — estimate is on the slide |
| 5 | weight example 1% of ₹100; 22 Dec buyback separate | mechanism / `buyback_dec22` | OK; example framed as example |
| 6 | 52-wk high ₹537 (June) → 35% below; low ₹334 (Oct) | `high_537`, `low_334` | 349.15/537 = −35.0% ✓. But conflicts with s1's −33% and s3's ₹495.90 |
| 7 | board meets 22 Dec, no terms; FTSE date to come | `buyback_dec22`, `ftse_inclusion` | OK; date unverified is handled honestly |
| 8 | joins FTSE Russell, buying by weight; follow CTA | `ftse_inclusion` | OK; no view on price |

- **Cause**: the post never says the inclusion caused the fall, and slide 5 explicitly says index funds buy to a weight,
  not because of the 22 December meeting. Clean.
- **Who pays / who benefits**: index-fund investors are the buyers by weight; shareholders are the ones down 33% and
  waiting on the buyback. Both are named on the who line. Clean.
- **SEBI**: no buy/sell/target, no guaranteed outcome, "$320 million" flagged as an estimate on slide 4. Clean.
- **Follow/CTA**: slides 3–8 carry the house follow line and the closing line makes no claim of a view on price. Clean,
  except slide 3's CTA competes with the listing figures under it.
- **Calendar**: 22 December is ahead of this post (19 Dec, a Saturday) — not stale. "before the bell" on a weekend
  post is slightly odd but not a calendar hook that has gone by.

## Contradiction the desk must hold (fix 1)

Slide 3 prints **first close ₹495.90** and **Friday ₹349.15**, then says **"the stock is down"** and the deck sells
**33% down in 2026** on cover, slide 2 and title. From ₹495.90 to ₹349.15 is a **29.6% fall**. The −33% is against
the 31 December 2025 reference/listing price (`fall_33`, Mint), a different baseline from the listing-day close.
A reader cannot get both to be true. **Fix 1 (slide 3):** say what the 33% is measured against — e.g.
"**First close:** ₹495.90 on 15 June. **Friday:** ₹349.15. The 33% fall is measured from the 31 Dec 2025 reference price,
not from the listing close." (or drop the listing close from slide 3 and keep it as a separate line).
Same fix carries to the cold read's slide 3 confusion.

## Fixes (at most 3 — slide, words)

1. **s3** — state the baseline: the 33% is year-to-date from the 31 Dec reference price; ₹495.90 → ₹349.15 is about 30%.
2. **s2** — label the three bars as windows of one fall with their baselines ("2026 so far −33%", "3 months −16%",
   "1 week −6%") and make the bar widths match the values (audit: bar widths differ from rows). The graphic must not
   read as three independent comparable events.
3. **s7** — "Next: the FTSE Russell index date, still to come." The date was never given, so "still" reads as a repeat;
   rewrite to "The FTSE Russell inclusion date has not been announced." and, if the follow line stays, keep "before the
   bell" off a weekend post.

## Technical gates (planner/engine, not the desk)

From `audit_digest.py`: Script rulebook (REHOOK 1/2 sentences not word-for-word), Type case (slide 7/8 ALL-CAPS),
Type ladder (slide 1 116px + 34px), Cover moves (slide 1 is a still — no loop), Spacing (slide 1 text outside safe area),
Edition copy (slide 2), Follow on slide 3 (no coverEcho), Sameness review (freshness agent must remap — sameness.md is
text-only and says it never eyeballed pictures; the "no sameness.md" gate needs `sameness.py record`).

## Cold read: FAIL (E-105) — score 2/5 (engine `cold_read.py run`, sonnet)

The fresh reader contradicts the desk on one thing and agrees on the rest. Engine flags (verbatim from
`cold_read.py check`): the cover says "Vedanta" where every slide means Vedanta Aluminium; slide 2's 2026 fall of 33%
cannot sit next to a 15 June listing on slide 3 without a baseline; the first close ₹495.90 against ₹349.15 is ~30%,
not 33%; "weight" is explained only after the line that uses it and the index is never named; the 1% weight example
does not explain why a lower price buys more shares; the buyback is named on slide 5 with no explanation and slide 7
adds no terms; the index inclusion (the key trigger) is stated for the first time on the last slide. Repeats of 33%,
$320 million and 22 December across slides. My own blind read scored 3/5 with the same slide 2/3/4/7 confusions. **Both
below the 4 floor.**

A score of 2 is not a copy-only problem: the deck's spine (a "shape") is supposed to lead with the event — the
inclusion — and the cold reader only learns it on slide 8. The 3 fixes above do not cover that. The planner must:
(a) decide whether the "inclusion" event goes on the cover/slide 2 (my recommendation: yes, it is the story; slide 2's
numeral is a fall, not the event), (b) fix the 33% baseline on slide 3 and slide 2, (c) name the index the first time it appears — slide 8's "a FTSE Russell index" is
vague; notes.md `ftse_inclusion` only confirms "FTSE Russell global index" (announcement page, no primary effective
date), so say that and say the effective date is unconfirmed, not "still to come". Then re-run the fresh reader.

## Evidence vs effects

- The effect shown is the estimated index buying ($320 mn, labelled estimate) and the 35% drawdown from the 52-week
  high. No projected price, no "will rise" claim. Clean.
- Slide 2 is the weak evidence slide: the three fall figures are all in notes.md but are not comparable independent
  bars; the desk would prefer the ₹495.90 → ₹349.15 path or the 52-week high → low path as the one graph.

## Files

- `desk.md` (this file), `slide-review.json` written from the current exports (export hash bound).
- `cold-read.json` written from my fresh-reader run (`cold_read.py save`, reader `flash-deskeditor`).
- `carousel.json` not edited by the desk (`slide-review.json` export hash intact).
