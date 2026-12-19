# desk — flow-2026-12-19 (Tata Motors PV, Q2 FY27, look A)

Read: stills/frame-0060.png (60/345), stills/layout.json, flow.json, notes.md, audit.txt
(`PASS · flowviz · look A · checks ✓ · colour gate ✓ · layout ✓ · loop ✓`), color.json.

## Verdict: PASS with 2 fixes (label + notes/caption; the mp4 is verified, 11.5 s)

## Numbers (frame-0060 vs notes.md)

| On screen | notes.md / source | check |
|---|---|---|
| ₹100 in · subtitle "Where ₹100 of Tata Motors PV revenue went · Q2 FY27" | 96,920 cr ÷ 969.2 | ✓ |
| Tata & other-brand PVs 21.07 — ₹20,422 cr, net of eliminations | 20,422 ÷ 969.2 | ✓ |
| Jaguar Land Rover 77.82 — ₹75,420 cr | 75,420 ÷ 969.2 | ✓ (21.07 + 77.82 = 98.89; the 1.11 residual from others/corporate/eliminations is only in notes.md — fine, hub reads 100) |
| Steel, parts & materials 41.77 — ₹40,480 cr | gross profit 40,480 (StockAnalysis) | ✓ |
| Other running costs 20.66 | notes table now says 30,601 cr = **31.57**, not 20.66 | ⚠ stale row, see fix 3 |
| Employee costs 15.68 | 15,200 cr | ✓ |
| Tax, interest & other items 11.13 | — | see below |
| Depreciation 5.13 | 4,972 cr | ✓ |
| Net loss, attributable to owners 5.63 (–₹5,451 cr; total incl. minorities –₹5,531 cr) | Screener 5,451 attributable, 5,531 total = StockAnalysis –55,310 mn | ✓ |
| Takeaway "₹5.63 lost per ₹100, vs a one-off profit a year ago" | Q2 FY26 ₹76,170/76,248 cr one-off (demerger gain); +34% YoY revenue | ✓, honest wording |

Right bands sum 41.77 + 20.66 + 15.68 + 11.13 + 5.13 + 5.63 = 100 exactly. Footer carries no link; source line names
companies' results (BSE) + two aggregators; note the primary filing PDF was not fetched (notes.md caveat) — the
takeaway's "one-off profit" framing correctly refuses to print the 0.1% margin. Also a units bug in notes.md: "net
income –55,310 mn = ₹5,531 cr" and "5,451 + 80 = 5,531" are off by 10× (should be ₹55,310 cr and 5,531 vs 5,451+80
don't reconcile); the screen's 5,531 and 5.63 are right, only the notes line is wrong.

## Is the 11.13 "balancing line" label honest? — YES, with one caveat

11.13 = 10,790 cr = expenses 92,054 − 40,480 − 30,601 − 15,200 − 4,972 = 801 finance cost + 9,989 of "other
expenses". The company's tax is **zero/negative on a –6,335 cr pre-tax loss** (no PBT → net differs by 0); the
label says "Tax, interest & other items" with note "finance cost, tax, exceptional items; balancing line".
So the line is honestly labelled (it names itself a balancing line), but the name leads with "Tax" when the
quarter had no tax charge and the band is ~10% unbroken "other items". Caveat, not a block: a first-time viewer
reads "tax ate ₹11 of every ₹100" on a loss-making quarter. Fix 1: rename the band **"Interest & other items"**
(keep the "financing cost + other, residual — explains the loss despite operating income" note); tax is nil,
not a cost. Colour is blue/green/red/yellow all from color.json, red on the steel band, yellow marker on the
loss — no colour fault; audit passes. SEBI-safe: no buy/sell/target, no rumour, no prediction; the loss is the
point, the one-off profit is flagged as one-off.

## Fixes (2)

1. **Slide text (label):** rename the 11.13 band from "Tax, interest & other items" to "Interest & other items"
   (or "Financing & other items") — tax is nil in a pre-tax loss quarter; keep "balancing line" in the note.
2. **Notes housekeeping:** notes.md's band table still says "Other running costs 30,601 → 31.57 / on screen
   20.66" and a "PENDING PLANNER: rebalance" line; the ₹5,511 = 5.69 band row is stale (it is now 11.13). Fix
   the table to the shipped numbers; fix the "₹5,531 cr / 5,451 + 80 = 5,531" 10× unit error. The caption says
   "₹18 on running the business" and "tax+interest ate ₹15" — update to ₹21 and ₹11 (and "₹5.70 came out as a
   loss" → ₹5.63) so caption and screen agree.
