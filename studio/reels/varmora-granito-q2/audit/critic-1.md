# critic 1/2 · varmora-granito-q2 · FIX

Preview on estimated timings. Stamp ignored; timing judged roughly.
6 blockers · 5 fixes.

## Machine checks
- ✗ Gap 1.60 s from 25.51 s. Shot 4 SampleBoard: the Kajaria count takes from the drop (25.51) to `end:percent#2` (27.107) with nothing else landing. Anchor the landing on the spoken "3" (end 26.519). After that the events are 25.51 → 26.52 → 27.19 (Somany), all under 1.0 s apart.
- All other checks pass: camera v2 with 3 accents, cadence 0.84/s, signature ×2, kiln subtitle 77%, B-roll 21%, photos upright.

## Per shot
| # | Shot | Same material? | Same calm? | One subject? | Notes |
|---|---|---|---|---|---|
| 0 | TileHook 0–3.5 | ✓ glazed tile card, Inter, soft shadow | ✓ one roll-in, one climb | ✓ +206% | Hero figure is on screen by 0.4 s and climbs to land on "206". Pass. |
| 1 | RollerKiln cold 7.5–9.6 | ✓ drawn kiln, no plates | ✓ | ✓ | ✗ The gas main and dial sit at x≈990–1020 px, outside the right safe margin (887), under the platform's buttons. ✗ The idea (burners gutter out on "shut", line coasts to a stop) gets 0.57 s before the gas photo covers it at 9.63. At 9.6 s the fire has barely dimmed, so the signature's first appearance reads as "kiln firing", not "kiln shut". |
| 2 | PalletStack 11.1–16.7 | ✓ | ✓ one stack, one count | ✓ ₹44 Cr | ✗ The "Q2 PROFIT" label and the ₹44 Cr hero sit at x≈3–16 px, cut against the left edge and outside the 70 px safe margin, with the 6% punch active. |
| 3 | HeadlineProof 16.7–19.1 | ✓ matches golden proof card | ✓ focus pull, highlight wipe | ✓ | Pass. |
| 4 | SampleBoard 19.1–29.1 | ✓ tinted tiles that read as golden's compare cards | ✓ the flip is the one move | ~ | The 1.6 s idle is the machine ✗. ✗ The card reads Kajaria −2.6% while the voice and caption say "Kajaria down 3%" in the same frame (spoken ≠ screen; notes.md: 1,190.50 → 1,159.60 = −2.6%). Somany −10.1% against "10%" and Varmora −11.2% against "11%" are close enough. T13 passes: tile makers, then Kajaria and Somany with their moves. |
| 5 | RollerKiln relit 29.1–31.1 | ✓ | ✓ kiln fires left→right, laser level set | ✓ ₹148 against ₹135.12 | ✗ The IPO price counts up from below: "₹0" shows at 30.3 s and "₹123" at 30.5 s. Both are false figures on screen, and the level reads as a moving price rather than a fixed line. ✗ Same dial and pipe outside the right safe margin (x≈1000–1020). |
| 6 | EndBrand | ✓ | ✓ | ✓ | Pass. |

## Rules
- v1 failures: no stacked clutter, no template labels, hero in the first second. The B-roll captions sit on small dark scrims over photos, which is acceptable.
- T9 signature: RollerKiln is the reel's most graphic idea and it returns at the payoff, not adjacent. On screen, though, it shows about 4.1 s, and the cold state's meaning is hidden by B-roll (blocker, fix 4).
- T9b mix: hook figure, B-roll ×2, news proof, comparison board, signature, end. A real mix, not a slideshow. Pass.
- T10 subtitle: the kiln style (conveyor roll-in, cooling to ink) is the reel's own, calm, with no chips. Pass.
- T11 camera: steps only push in inside a shot; the pull falls on the RollerKiln entry, so no in-then-out within one shot. Pass.
- T12 cadence: sense groups ("In March," / "a gas shock" / "shut Morbi's tile plants."). Pass.
- T13: "Tile makers" is followed by Kajaria and Somany. Pass.
- T14: all 4 photos upright. Pass.
- T8: the kiln is literal Morbi plant hardware, not a metaphor, and the labels state plain facts ("IPO price", "Morbi · roller kiln"). Pass.
- Novelty: roller-kiln, caption-kiln and sample-board all read as new on screen. Glaze-floor is barely distinguishable from a plain cream grid.
- Stagnation (last 3 reels: crude-oil, vodafone-idea, spacex): the shots are fresh (87% own). But the cream ground with burnt orange, the orange EndBrand and the big serif-italic payoff word ("clear:") repeat vodafone-idea-q2 ("below" in serif italic, orange end card). See note 1.
- Viewer: stays past 3 s (climbing figure) and past 10 s (kiln, gas photo). The swipe risk is about 24–26 s: the board has held since 19.1 s, and empty dashed slots plus a slow Kajaria count leave nothing new to see. Fix 1 tightens it.

## Fixes
- shot 4 (SampleBoard) · anchors.peersEnd → ["end:3", "word:10+0.66"] · because ✗ gap 1.60 s (Kajaria count idles 25.51 → 27.11)
- SHOT: RollerKiln · (a) relit state: the level value (₹148) appears whole and static at anchors.value with the laser line. No count-up, and no "₹0" or partial value before or during it. (b) Both states: move the gas main and pressure dial inside the safe area so every part sits at x ≤ 887 px (or put them on the left margin, x ≥ 70). · because false figures on screen (₹0, ₹123) + right safe margin
- SHOT: PalletStack · move the "Q2 PROFIT" label and the ₹44 Cr hero so their left edge sits at x ≥ 110 px. They must stay ≥ 70 px with the 6% punch (moves[0]) applied; today they reach x≈3 px. · because safe zone (left 70)
- broll[1] · at → ["word:tile", "word:restarted"] · because T9: the cold kiln's gutter-out needs ≥ 0.8 s on screen after "shut" (now 0.57 s). B-roll share stays at ≈20.4%.
- DIRECTOR: script.md price beat: "Kajaria down 3%" → "Kajaria down {2.6%|2.6 percent}" so the voice matches the −2.6% card (the voice is not paid yet, so the change is free) · because spoken ≠ screen

## Notes (minor)
1. captions.cues "12": "serif" puts a large serif-italic "clear:" beside a tiny "₹148." in the caption. It competes with the ₹148 hero and repeats vodafone-idea-q2's serif payoff word. Suggest deleting cue "12" so the payoff stays in the reel's own kiln style.
2. If fix 4 still reads short on the next preview, shot 1 anchors.turn → "word:shock" starts the gutter 0.4 s earlier.
