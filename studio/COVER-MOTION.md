# Cover motion: the motion language of a cover loop (editor, 2026-12-02)

> "For the cover art movement, we are getting stuck at only close in close out … which is a camera angle. What we should aim for is
> something like more motion/animation like the stock market board in the Buffett post spinning numbers/alphabets and then coming;
> dirt bike animations, bike moving slightly or smoke coming up."
> "I gave examples of how you need to think and not how you need to limit yourself. Expand the motion language for cover art."
> "The motion of close in close out of the Buffett post came over text, which should never happen. Don't render again the post but
> keep in learnings."

Every carousel cover is a 3–5 s loop (SHAPES §5). This page is how the poster-artist thinks about that loop. The examples are
directions, never a menu: learn the grammar, then make the move this story's picture is asking for (CLAUDE.md, "the library
expands the horizon").

## 1. Think: what in this picture would move if it were alive?
Look at the cover's world, not at the frame. A stock board flips. An engine idles, so the bike trembles and the exhaust breathes.
A tortoise blinks, a candle gutters, a flag lifts, gold catches light, a chart line draws itself, paper money flutters, steam rises
off chai, a ticker crawls, a stamp comes down. The move is a piece of the story's world doing its own thing. The camera is not the
idea.

1. Name the picture's **one living thing** and what it does (the lead move).
2. Add at most **two supports** from other families: air (smoke, dust, light), depth (a foreground layer passing), or a small
   camera drift.
3. Write it in one line in `poster.json` → `"loop": {"moves": ["<id>", …], "idea": "the bike idles; exhaust smoke rises; dust drifts across"}`.

## 2. Hard lines (gated: `engine/poster.py loop`)
- **Words stay clear.** Nothing moves into, over or behind a text box, 8 px around it included, on any frame. If the picture runs
  behind the headline, the part behind the words holds still (mask the moving piece, or put the words on their own plate). Gate
  "Words stay clear" (floor, every cover loop). This is the Buffett lesson (E-089): a 1.22× push on the LED wall carried the
  board past the headline's top and moved under the "Warren Buffett, 1930–2026" caption.
- **Kinetic type is the only type that moves.** Type that animates on purpose (a split-flap headline, an odometer price) is marked
  `data-kinetic` (PK.flap and PK.roll do it) and sits still and readable for ≥ 40 % of the loop.
- **Not a camera move alone.** Something IN the picture moves, covering ≥ 3 % of the frame at its peak. A push-in, pull-out or pan
  of the whole picture may support it (≤ 1.06× scale, ≤ 24 px travel), never carry it. Gate "Not a camera move alone" (floor,
  covers made from 2026-12-02).
- **Moves come from the vocabulary.** `loop.moves` lists 1–3 ids from § 3, at least one not a camera id. Gate "Moves from the
  vocabulary". A move the vocabulary lacks: add it to § 3 with its family, then use it.
- t = 0 is the finished poster, and the loop returns to it (grid thumbnail = the still). Pixels, not drawings (E-086): a moving
  part is cut out of the picture (`cutout` recipe, upscaled), a photo/3D/shader layer, or particles over the picture. Code never
  draws a figure to animate it.
- Rotation (signal): the lead move's family is not the lead family of either of the last 2 covers (`loop.json` → `families`).

## 3. Vocabulary
Format: `- **id** (family) what it is · how to build it`. Families: mechanical · figure · air · light · liquid · graphic · depth ·
surface · type · camera.

### Mechanical (the world's machines)
- **split-flap** (mechanical) a departures/stock board whose tiles flip and land on the news · board tiles as pixels from the picture; tile text with PK.flap, the flip as a scaleY squash per tile
- **ticker-crawl** (mechanical) an LED tape crawling across a board in the picture (not the slide's chrome) · a strip inside the picture, translateX, one whole wrap per loop
- **odometer** (mechanical) a counter or price drum rolling to the figure · PK.roll inside the art's display
- **gear-turn** (mechanical) wheels, cogs, a clock hand, a turbine rotating · a cut-out layer, rotate by whole turns per loop
- **wheel-spin** (mechanical) a bike/car wheel spinning, with motion blur on the spokes · a cut-out wheel, rotate + blur filter
- **press-stamp** (mechanical) a stamp, gavel or press coming down and lifting · a cut-out layer, translateY with a squash on impact
- **needle-swing** (mechanical) a gauge, meter or speedometer needle swinging and settling · a cut-out needle, rotate around its pivot
- **lever-pull** (mechanical) a lever, switch or slot handle pulled · a cut-out layer, rotate from its base

### Figure (living things)
- **idle-tremble** (figure) an engine idling: the machine shakes a few px and its rider sways · PK.jiggle on the cut-out, hz 10–14
- **suspension-bob** (figure) a bike or car body dipping on its springs · translateY on the body layer only; wheels stay planted
- **blink-breathe** (figure) a character blinks once and its chest or shoulders breathe · two eye frames (pixels) + a 1–2 % scaleY on the torso layer
- **head-turn** (figure) a figure turns its head or looks up to the claim · a 3D/photo layer, rotateY few degrees, or two pixel poses crossfaded
- **gesture** (figure) the character's one gesture: a raise, a point, a flick of the hand · a cut-out limb rotating from the joint
- **tail-flick** (figure) an animal's tail, ear or fin moving · a cut-out part, rotate from its root
- **hair-cloth-wind** (figure) hair, a scarf, a flag or a sari edge lifting in the wind · a displacement shader or a 2-frame pixel crossfade

### Air (what floats)
- **smoke-rise** (air) exhaust, chimney or incense smoke rising and thinning · PK.particles kind smoke, origin at the source
- **steam-curl** (air) steam off chai, coffee or a hot surface · PK.particles kind steam
- **dust-drift** (air) dust kicked up by wheels or hooves drifting across · PK.particles kind dust, low and wide
- **spark-shower** (air) sparks from a grinder, a firework or a short circuit · PK.particles kind sparks
- **ember-float** (air) embers drifting up from a fire · PK.particles kind embers
- **paper-flutter** (air) banknotes, ticker tape or pages fluttering down · PK.particles kind confetti with note sprites, or cut-out notes on paths
- **snow-rain** (air) snow, rain or ash falling · PK.particles kind snow; rain as streak sprites

### Light
- **glint-sweep** (light) a highlight running across metal, gold, glass or a screen · PK.sweep on the object's layer
- **neon-flicker** (light) a sign or tube flickering on and holding · opacity steps on the glow layer
- **scanline** (light) an LED wall or screen refreshing, a scan bar passing · a band layer moving down the screen area only
- **spot-search** (light) a spotlight beam sweeping, then landing on the hero · a radial-gradient mask moving
- **day-shift** (light) the light changes: dawn warming, a cloud's shadow passing · a gradient or shadow layer drifting over the picture
- **lamp-breathe** (light) a candle, diya or bulb breathing in brightness · opacity + blur on the glow layer

### Liquid
- **fill-rise** (liquid) a glass, tank or jar filling, its level rising · a clip-path on the liquid layer
- **ripple** (liquid) water rippling, reflections wobbling · shader.js ripple on the water area
- **pour** (liquid) liquid, coins or grain pouring from a source · a sprite stream or particles along a path
- **drip** (liquid) a slow drip forming and falling · a cut-out drop on a path with a squash

### Graphic (the picture's own data)
- **line-draw** (graphic) a chart line or route drawing itself in the art · a stroke-dashoffset on a line that IS the data (charts only on `medium: chart` art)
- **bar-grow** (graphic) bars or a stack growing to their values · scaleY from the base
- **tear-reveal** (graphic) paper tears or peels to reveal a layer · a clip-path edge on a pixel paper layer
- **assemble** (graphic) pieces fly in and lock into the picture, then the loop scatters them · cut-out tiles on short paths
- **mask-wipe** (graphic) one picture wipes into another through a shape in the story · a clip-path or mask moving
- **stamp-ink** (graphic) an ink stamp lands and the ink spreads · a scale + opacity on an ink layer

### Depth
- **parallax-layers** (depth) foreground, subject and background slide at different speeds (no zoom) · 3 cut-out layers translating by different amounts
- **foreground-pass** (depth) something passes close to the lens: a leaf, a hand, a bird, a train · a blurred cut-out crossing a frame edge, never across the words
- **focus-pull** (depth) focus moves from the background to the hero · blur filter swapped between two layers
- **stage3d-turn** (depth) a real 3D object turns a few degrees under its light · engine/runtime/stage3d.js

### Surface
- **heat-haze** (surface) heat shimmer over a road, a furnace or a desert · shader.js displacement on a band
- **halftone-shift** (surface) the halftone dots breathe or the print registration slips · a riso/halftone recipe layer offset
- **grain-burn** (surface) film grain and a light leak drifting · a texture layer moving; light leak opacity
- **liquid-chrome** (surface) a reflective surface flowing · shader.js

### Type (only `data-kinetic` type)
- **flap-headline** (type) the headline itself is a split-flap row that spins and lands · PK.flap on the headline; readable ≥ 40 % of the loop
- **counter-roll** (type) the cover's figure rolls up to its value · PK.roll
- **type-on** (type) the claim types on behind a cursor, then holds · characters revealed in order; holds ≥ 40 %

### Camera (support only, never the lead)
- **push-in** (camera) the picture moves closer · ≤ 1.06× scale, never past a text box's halo
- **pull-out** (camera) the picture moves away · same limits
- **pan** (camera) the picture slides sideways · ≤ 24 px
- **tilt** (camera) a slow rotation of the picture plane · ≤ 1.5°
- **dolly** (camera) a push with parallax between two layers · prefer **parallax-layers**
- **rack-focus** (camera) see **focus-pull**

## 4. Building it
- `engine/runtime/poster-kit.js` loop helpers: `PK.wave`, `PK.seg`, `PK.flap`, `PK.roll`, `PK.jiggle`, `PK.sweep`, `PK.particles`
  (seeded, seamless). GSAP (paused, driven by t), stage3d.js and shader.js work the same way (engine/MOTION-KIT.md § Libraries).
- Moving parts are cut-outs of the picture: `engine/poster_recipes/cutout.py`, upscaled first (`engine/upscale.py`), and saved as
  separate layers (`assets/part-<name>.png`) stacked exactly over the still.
- Keep the moving layers out of text boxes: plan the text boxes first and give each moving part a lane that never crosses them.
- `python3 engine/poster.py loop <slug>-cover` (once, last) prints the motion lines: visible motion, "Words stay clear", "Not a
  camera move alone", "Moves from the vocabulary", and writes them to `loop.json`.

## 5. Examples of the thinking (not templates)
- **Buffett / pre-market board (2026-12-02)**: we shipped a 1.22× push on the LED wall. It should have been: the board's tiles flip
  through the morning's tickers and land on the day's names (split-flap), a scanline passes the photo panel, the words untouched.
- **Motocross / post-market (2026-12-01)**: we shipped an 8.5 % push. It should have been: the bike idles (idle-tremble), exhaust
  smoke rises behind it (smoke-rise), dust drifts across the bottom (dust-drift).
- A gold story: a glint runs over the bar (glint-sweep) while a coin drops into the stack (drip/press-stamp family).
- An inflation story: a price tag's number rolls up (odometer) while steam rises off the chai (steam-curl).
- A crash story: the board's lights flicker (neon-flicker), paper flutters down (paper-flutter), the camera stays still.
