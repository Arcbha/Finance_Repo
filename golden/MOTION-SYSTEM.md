# Rupee Mechanics Motion System ("Launch Language")

> **Source of truth:** `golden/golden-reel-v3.mp4` (CXMT, 28.9s). This file is its *specification*. When the words here and the golden reel disagree, **the golden reel wins**.
> Taste can't be carried in words alone, so this system carries it in five forms: **code** (components that *are* the look), **numbers** (tokens and timings), **examples** (golden frames, plus "not this / this" pairs), **grammar** (which shot tells which story beat) and **tests** (a style audit that measures every render against the golden reel).

---

## 0. The five carriers (why a fresh session will get it right)

| Carrier | Where it lives | What a new session does with it |
|---|---|---|
| **Code** | `src/launch/` (tokens, primitives, shots, objects) | Uses it. The cheap model never styles anything; it only fills inputs. |
| **Numbers** | §2–§4 below, mirrored in `tokens.ts` | Every size, weight, ease and duration is fixed. Nothing is "about right". |
| **Examples** | `golden/golden-sheet-v3.jpg`, `golden/contrast-v1-vs-v3.jpg`, `golden/golden-reel-v3.mp4` | The director and auditor *look* at these before storyboarding or judging. |
| **Grammar** | §5 shot library, §6 story → shot mapping, §7 shot-list schema | The director writes a validated **shot list (JSON)**, not code. |
| **Tests** | `npm run style-audit` (§8) | Each render is measured. If it fails, the reel isn't done. |

---

## 1. The idea in one line
**The news is a product demo.** Each reel is told through a calm, premium interface: one subject per frame, the content changing every 1–1.5s on the spoken word, a camera that makes one deliberate move per shot, and soft depth.

---

## 2. Visual tokens (from the golden reel)

**Colour**
- ink `#0d1222` · secondary text `#6b7286` · accent blue `#0a5cff` · loss `#ff3b30` · (gain `#1f9d6b`)
- light canvas: radial `#fbfcfe → #eef0f5 → #e3e6ee` (centre at 50% 38%)
- blue field (bookends only): radial `#0a3ff0 → #1f6bff → #5fa0ff`, with a drifting white bloom and a deep-blue bloom (blur 70)
- inside-object scenes (e.g. a chip die): radial `#2050ec → #0b2496 → #040a2e`, cells `rgba(150,185,255,·)`

**Surfaces**
- fill: `linear-gradient(180deg,#fff,#f6f7fb)`
- shadow stack: `0 0 0 1px rgba(13,18,34,.05), 0 1px 2px rgba(13,18,34,.04), 0 12px 28px rgba(13,18,34,.07), 0 48px 96px rgba(13,18,34,.10), inset 0 1px 0 #fff`
- radius: cards 44 · media 30 · pills = height/2

**Type (Inter variable only)**
| Role | Size / weight / tracking |
|---|---|
| Opening figure | 300px / 450 / −0.045em, white on blue, left-aligned at x=138 |
| Opening subject | 150 → 92px / 550 |
| Card title | 54px / 600 |
| Card figure | 150px / 500 |
| Hero year / digits | 170px / 500 |
| Big label inside an object | 330px / 300 ("G5") |
| Chart figures | 96px / 500 |
| Body / sub | 28–46px / 450 |
| Micro-label | 24px / 600 / +0.12em, uppercase |
| Captions | 52px / 600 / −0.025em, **no plate**; colours switch by background (light / dark / blue) |

Never use: Black/900 weights, Satoshi, centred decorative label clusters, more than one display size per frame.

**Layout:** content column x 70–887 (Instagram buttons at the right). Optical centre (478, 860). Captions sit above y = 1450. One subject per frame, plenty of space around it.

---

## 3. Motion tokens

| Primitive | Spec |
|---|---|
| `blurIn` | 0.32s, ease-out cubic, blur 14→0px, rise 24→0px, opacity 0→1 |
| `focusPull` (between shots) | outgoing 0.35–0.40s → blur 16–18px + fade; incoming mirrored |
| `morph` (object continuity) | 0.45–0.50s, ease-in-out cubic; position, size, radius, colour all interpolate (e.g. number white→red; search bar → chart card) |
| `dive` | 0.45s, exponential ease-in to ×14 zoom on the target, with matching texture on the far side. **Max one per reel.** |
| `sweep` (blue field) | 0.55s, ease-in-out, 1350px horizontal. **Opening and ending only.** |
| `countUp` | starts on the word before the figure, **lands at the end of the spoken figure** |
| `typeOn` | letters/words appear on their **spoken word timestamps** (e.g. C-X-M-T) |
| `tap` | cursor appears only where a person would really tap; press scale 0.82 for 0.12s, ripple 0.45s |
| overshoot | at most one gentle back-ease (1.4) for confirmations (✓, tile landing). No springy wobble. |

**Camera:** one deliberate move per shot (a push-in at 2–5% per second, or a single eased reposition). No chasing, roll, lean, shake or continuous tracking. Motion blur only during transitions (6 sub-frames, 0.55 shutter).

**Rhythm:** a new *content* event at least every **1.5s**, tied to words. The camera supports the content; it never replaces it.

**Transitions allowed (and nothing else):** blue sweep (bookends), focus pull, morph, one dive. **Zero hard cuts.**

---

## 4. Length & pacing rules
- Length = what the story needs. **Cut weak lines from the locked voice rather than padding.** Target 22–32s.
- Open on the hardest figure in big type in the first second; close with the bookend (blue sweep → wordmark → Follow tap) in ≤1.6s.
- Each line of the script owns one shot; the voice is the clock.

---

## 5. Shot library (each is a component with typed inputs)

| Shot | Inputs | Golden example |
|---|---|---|
| `OpeningFigure` | subject, value, unit, tailWords | 0–3s "Micron −3.9%" |
| `StatCard` (morph target) | title, sub, value, tone | 3–4s Micron card |
| `LinkLine` | label ("Same week", "Because", "Then") | 3.6s |
| `EntityCard` | letters (typed on voice), sub, tag | 4.3–6.8s CXMT |
| `HeroObject` | object id, caption, digits | 6.8–9s chip + "2026" |
| `InsideObject` | texture, bigLabel, progress pill, density morph | 9.3–14s die / G5 / smaller cell |
| `HeadlineProof` | screenshot, highlight rect, tags, source | 14–16s Mint |
| `SearchToChart` | query, series, compare toggle, verdict chips | 16–24.4s MU vs Nasdaq |
| `Dock` | players, newcomer, squeeze, metric bar | 24.4–27.4s suppliers + margins |
| `EndBrand` | — | 27.4–28.9s |

**Object library** (hero objects with real shading, reused across reels): `chip` (built). Next to build: `oilBarrel`, `rupeeCoin`, `bankCard`, `factory`, `phone`, `car`, `pill` (pharma), `tower` (telecom).

---

## 6. Story function → shots (the director's menu)

| Story beat | Use |
|---|---|
| Hook / market move | OpeningFigure (→ morph into StatCard) |
| Two linked facts | StatCard + LinkLine + EntityCard |
| Product / technology / asset | HeroObject → InsideObject (the one dive) |
| Proof of news | HeadlineProof (every reel) |
| Price vs benchmark | SearchToChart (query → morph → bars/line → verdict chips) |
| Market structure / competition | Dock |
| What it means for you | Calculator (to build) · Dock metric bar |
| End | EndBrand |

---

## 7. Shot-list schema (the only thing the per-reel AI writes)

```json
{ "slug": "cxmt-memory-shock", "duration": 28.9,
  "voiceCut": [[0,9.25],[9.45,16.35],[16.6,24.9],[27.98,30.95]],
  "shots": [
    {"type":"OpeningFigure","props":{"subject":"Micron","value":-3.9,"unit":"%","tailWords":["in a","single","session"]},
     "anchors":{"value":"word:3.9"}},
    {"type":"StatCard","in":"morph","props":{"title":"Micron","sub":"MU · Nasdaq · 12 Oct","valueFrom":"prices:MU"}},
    {"type":"LinkLine","props":{"label":"Same week"},"anchors":{"in":"word:same"}},
    {"type":"EntityCard","props":{"letters":"CXMT","sub":"ChangXin Memory · China","tag":"Server DRAM"},
     "anchors":{"letters":"words:C,X,M,T","tag":"word:dee"}},
    {"type":"HeroObject","in":"morph","props":{"object":"chip","caption":"Target launch · end of","digits":"2026"},"anchors":{"digits":"words:twenty,twenty,six"}},
    {"type":"InsideObject","in":"dive","props":{"bigLabel":"G5","pill":"Mass production","date":"Sep 2026","densityLabel":"Smaller cell"}},
    {"type":"HeadlineProof","in":"focusPull","props":{"image":"assets/mint.png","highlight":[186,62,603,50],"tags":["Shanghai","10 Oct"]}},
    {"type":"SearchToChart","in":"morph","props":{"query":"MU vs Nasdaq","series":["prices:MU","prices:^IXIC"],"verdict":["Stock move","Market move"]}},
    {"type":"Dock","in":"focusPull","props":{"players":["SAMSUNG","SK hynix","Micron"],"newcomer":"CXMT","metric":"Memory makers’ margins"}},
    {"type":"EndBrand","in":"sweep"} ] }
```
Rules:
- Every figure is a **reference into `prices.json`** (`prices:MU`), never typed.
- Every anchor is a **spoken word** resolved from `timings.json`.
- The schema validator rejects unknown shot types. A new shot type is a Claude Code job, never improvised.

---

## 8. Style audit (`npm run style-audit -- <slug>`)
Measured on the preview render and compared with `golden/metrics.json`:

| Check | Target |
|---|---|
| Camera pan frames | ≤ 25% (golden 11%; reference film 39%) |
| Direction reversals | ≤ 1.0 per second (golden 0.66) |
| Mean frame-to-frame motion | 2.0–4.0 (golden 2.3) |
| Longest gap between content events | ≤ 1.5s (from the shot list's resolved anchors) |
| Hard cuts | 0 |
| Fonts / weights | only §2 values (DOM scan) |
| Minimum text size | ≥ 24px |
| Figures | equal `prices.json`; the spoken figure matches the on-screen figure |
| Length | voice end + ≤ 1.8s |
| **Visual comparison** | the auditor (vision model) gets a sheet: golden frames on the left, this reel's frames on the right, and answers per shot: same material? same calm? one subject? (pass/fail with a reason) |

---

## 9. The automated loop (news → reel)
```
screenshot / link
 → director: script (rules) ............................ human gate 1: approve script
 → VO (ElevenLabs) → cut weak lines to fit content
 → director: shot list JSON (§7, validated)
 → engine: preview stills (fast, no motion blur) → style audit
 → engine: final render (motion blur in transitions) → SFX auto-cued from shot events → mix
 → human gate 2: watch on phone → publish
```
Cheap models: script draft, shot list, captions. Claude: new shots and objects, engine fixes. The quality comes from the engine and the golden reference, not from whichever model writes the shot list.

---

## 10. Sound (to complete the language)
A sound for every content event, from a fixed kit made once:
- **UI:** tap, toggle, type tick, check
- **Motion:** sweep whoosh, focus-pull air, dive charge + whoosh, morph swish
- **Accent:** count ticks → landing chime, drop thud, squeeze, confirm bubble

Cues are generated from the shot list (anchors = event times). Density 0.7–1.2 cues per second; ≥80ms clear of word onsets; ducked under the voice.
