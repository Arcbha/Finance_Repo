# reanimate in the Rupee Mechanics studio

Vendored from github.com/NiazMorshed2007/reanimate (MIT, LICENSE kept) on 2026-10-30 at the editor's request.
The skill is written for websites; the studio uses it on **reference videos** to measure motion and to check that our
reels move the way the reference moves. The look always stays ours: **motion-faithful, never pixel-faithful**.

## Studio patches (re-apply if the skill is updated)
- `scripts/package.json`: playwright pinned **1.63.0** (upstream 1.64.1) — the machine's browsers in /opt/pw-browsers
  match 1.63; never run `playwright install` / setup.sh's Chromium download.
- Setup is `npm run motion:setup` (bun install only). `scripts/node_modules/` is git-ignored.

## What we use, and what we don't
| reanimate step | studio use |
|---|---|
| 2 Capture — `capture.ts` (live pages) | not used; references are video files |
| 2 Capture — `frames.ts` | ✓ reference windows and our render windows, 15 fps |
| 3 Motion spec — `spec.md`, `easing.ts` | ✓ the studier writes `references/cards/<id>/motion/spec.md` |
| 4 Build — CSS / Framer | ✗ **forbidden** (E-013: every frame is a pure function of t). Build in a reel-local `E.shot`; the spec's curves go in as `E.bez(x1,y1,x2,y2)` or `E.springEase(...)`. GSAP is allowed only as a paused timeline seeked to t (`E.gsapTL` + `E.seek`, shotlist.libs ["gsap"], engine/MOTION-KIT.md § Libraries) |
| 5 Verify — `compare.ts`, `sheet.ts` | ✓ `engine/motion_check.py` (activity curve: cadence, snap rate, still read); `sheet.ts compare` for the critic's eyes |

## Commands
```bash
npm run motion:setup                                     # once per machine
S=.claude/skills/reanimate/scripts
bun $S/frames.ts --in references/inbox/<id>.mp4 --out references/cards/<id>/motion/frames/<beat> --fps 15 --start 0:05 --end 0:09 --width 480
#   carousel video slide: --in references/inbox/<id>/02.mp4 (and motionRef "card": "<id>/2")
bun $S/sheet.ts filmstrip --frames references/cards/<id>/motion/frames/<beat> --out references/cards/<id>/motion/sheets --cols 8 --per-sheet 32 --width 200
bun $S/easing.ts --series '[[0,0],[67,40],[133,78],[200,96],[267,103],[333,101],[400,100]]'   # t_ms,value read off the frames → best-fit curve
npm run motion -- <slug>                                 # our beats vs the reference beats in shotlist.motionRef (also run by style-audit)
```

## The flow
1. **Studier** — for a reference whose note asks for motion: pick the 2–4 beats worth borrowing, extract them, read the
   filmstrips, and write `motion/spec.md`: per beat one row per element/property — trigger, start, duration, from → to,
   easing (fitted with easing.ts, written as `E.bez(...)`), stagger, cadence, still read. Commit spec.md + sheets, not frames.
2. **Director** — when a reel borrows a beat, build it from the spec (durations, `E.bez` curves, stagger, cadence) and
   declare it: `"motionRef": [{"card": "<id>", "ref": [start, end], "reel": "<ShotType>|index|[s, e]", "what": "…"}]`.
3. **Audit** — `style_audit.py` runs `motion_check.py` when `motionRef` exists ("Motion vs reference", PLAYBOOK T30):
   cadence ±0.08 s, ≥ 70 % of the reference's snap rate, its still read kept.
4. **Critic** — reads `audit/motion.json`; for a failing beat looks at `bun $S/sheet.ts compare --ref … --clone …` built
   from `build/motion/<k>/{ref,reel}` and names the timing fix (`SHOT:`), never a pixel copy.

First measurement (2026-10-30): alphabet-q3-cash-burn BuildOut snaps every 0.40 s vs the Sol montage's 0.53 s (5–9 s).
