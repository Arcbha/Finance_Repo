# Film styles — Lemo-Opuscar library

99 code-made film styles, downloaded from [lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (commit `00a7f9e`, 2026-11-17), the repo shown in reference `ig-Df2MObBNaak`. Files: `lemo-opuscar/styles/<folder>/` → `STYLE.md` (the style prompt), `DEMO.md` + `demo/` (how its demo film was built in code), `poster.jpg`, `style.json`.

**How we use them:** one section of a reel (usually S2 explainer or S3 set piece) may be built in one of these styles. Same house rule as every reference: learn the style's grammar, then make our own frames for our story — never rebuild the demo film. Their own agent instructions are kept as `lemo-opuscar/UPSTREAM-AGENTS.md` for reading only; our AGENTS.md and studio rules win.

**Licence:** code MIT; style prompts (`*.md`) CC BY-NC 4.0 plus an extra permission to follow and adapt them for our own films, commercial ones included (LICENSE, 'Additional permission for the docs'). Films we make are ours, no credit needed. Don't resell or republish the style docs. Clawd (the orange mascot) and third-party marks are not licensed — skip `living-screencast`'s character.

**Choosing one:** the `film-style` skill (`.claude/skills/film-style/SKILL.md`) — `python3 engine/film_style.py suggest <slug>` ranks all 99 for the story and blocks styles still resting (a style rests 12 reels after use, its category 3). Fit tags: `fit.json`.

## Shortlist for The Rupee Magazine

| Style | Folder | Why it fits a markets reel |
|---|---|---|
| Broadcast News Package | [`news-package`](lemo-opuscar/styles/news-package/STYLE.md) | Market round-up: rundown, headline strap, price board. Closest to our day-to-day news reels. |
| Caption News | [`caption-news`](lemo-opuscar/styles/caption-news/STYLE.md) | A data short that works muted — figures carry the story. Hook or explainer section. |
| Spreadsheet Film | [`spreadsheet`](lemo-opuscar/styles/spreadsheet/STYLE.md) | The sheet itself tells the story (unhide a column, the answer flips). Results, valuations, 'the total lies'. |
| Bauhaus Shapes | [`bauhaus-shapes`](lemo-opuscar/styles/bauhaus-shapes/STYLE.md) | Shapes do the maths — compounding, doubling. Made for finance explainers. |
| Data Storytelling | [`dataviz`](lemo-opuscar/styles/dataviz/STYLE.md) | The chart is the narrator. Price-history or long-run data beats. |
| Data Physicalization | [`data-physical`](lemo-opuscar/styles/data-physical/STYLE.md) | Years of numbers stacked as real objects. Results, capex, order book. |
| Blueprint | [`blueprint`](lemo-opuscar/styles/blueprint/STYLE.md) | Shown in your reel as 'Animated Blueprints'. A machine draws, explodes, assembles — the business mechanism set piece. |
| Whiteboard Explainer | [`whiteboard`](lemo-opuscar/styles/whiteboard/STYLE.md) | Shown in your reel ('Einstein in Your Pocket'). Marker draws the idea while the voice explains. |
| Copperplate Engraving | [`engraving`](lemo-opuscar/styles/engraving/STYLE.md) | Shown in your reel. A plate engraves itself — heritage companies, 'how it began'. |
| Projection-Mapped Model | [`white-model`](lemo-opuscar/styles/white-model/STYLE.md) | Shown in your reel as 'Isometric Worlds' (city model, years ticking). Real estate, infra, city data. |
| Isometric Infographic | [`iso-infographic`](lemo-opuscar/styles/iso-infographic/STYLE.md) | One isometric world from source to customer. Supply chains, how a company makes money. |
| Assembly-Line Diagram | [`assembly-line-diagram`](lemo-opuscar/styles/assembly-line-diagram/STYLE.md) | A process as a factory line, station by station. Value chains, how an IPO or a fund works. |
| 3D Map Explainer | [`map-explainer`](lemo-opuscar/styles/map-explainer/STYLE.md) | Globe down to a strait or port. Oil, shipping, trade, geopolitics stories. |
| Transit Map | [`transit-map`](lemo-opuscar/styles/transit-map/STYLE.md) | A network grows line by line. Growth over time — stores, branches, routes. |
| Comic History Cartoon | [`comic-history`](lemo-opuscar/styles/comic-history/STYLE.md) | Turf changing hands. Market-share and rivalry stories. |
| Sports Telestrator | [`telestrator`](lemo-opuscar/styles/telestrator/STYLE.md) | Freeze, draw, split screen. Annotate a price chart like a match replay. |
| Blob Simulation | [`pip-simulation`](lemo-opuscar/styles/pip-simulation/STYLE.md) | Agents racing for a resource. Markets, queues, why prices move. |
| Dark Tech Keynote | [`dark-keynote`](lemo-opuscar/styles/dark-keynote/STYLE.md) | Launch-film polish. Product/IPO launch stories. |

## All styles, by category

### Instruments & Evidence (8)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 86 | Satellite Briefing | [`satellite-briefing`](lemo-opuscar/styles/satellite-briefing/STYLE.md) | *The Map Still Says Sea* — A satellite follows the map to the Aral Sea and finds a desert; only the part someone dammed came back. | Climate, News explainers, Geography |
| 87 | Engineering Briefing Board | [`briefing-board`](lemo-opuscar/styles/briefing-board/STYLE.md) | *The Ship Decides* — Four bridge types are tested on one briefing wall, and the ship that must pass under picks the winner. | Engineering, Option comparisons, Briefings |
| 88 | LiDAR Survey | [`lidar-survey`](lemo-opuscar/styles/lidar-survey/STYLE.md) | *The Fields Under the Forest* — A laser survey strips the canopy off a Connecticut forest and finds 3.4 km of old farm walls. | Heritage, Environment, Site surveys |
| 89 | Under the Microscope | [`microscope`](lemo-opuscar/styles/microscope/STYLE.md) | *Measured Blue* — One continuous move from a liver slide to a single nucleus; two circles, counted pixel by pixel, differ 2.4 times in blue. | Biomedicine, Materials science, Skincare science |
| 90 | Archive Light Table | [`archive-lighttable`](lemo-opuscar/styles/archive-lighttable/STYLE.md) | *Two Seconds Short* — The telegram said 57 seconds; under a loupe, the Wrights' glass negatives and the archive say 59. | Brand history, Archive stories, Museums |
| 91 | Security X-ray | [`security-xray`](lemo-opuscar/styles/security-xray/STYLE.md) | *Night Shift at Lane 3* — One night at an airport screening console: a power bank, a bottle of water, and six live crabs that move in the CT. | Airport and customs screening, Parcel and cargo inspection, Product internals |
| 92 | Radar Sweep Documentary | [`dark-documentary`](lemo-opuscar/styles/dark-documentary/STYLE.md) | *Catching the Moon* — A storm at Parkes, 21 July 1969: a 64-metre dish tipped to its limit holds on and catches the moonwalk for the world. | History of science and engineering, Archaeology, sites and reconstructions, Astronomy, deep space and survey |
| 93 | Thermal Camera | [`thermal-camera`](lemo-opuscar/styles/thermal-camera/STYLE.md) | *A Building on a Winter Night* — A thermal camera circles an old apartment block on a snowy night: a leaking window, pipes inside the walls, a cat asleep on a warm bonnet, and the same block a year after its retrofit. | Building and energy inspection, Wildlife at night, Machines and electrics |

### Graphic & Type (8)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 36 | Swiss Motion Graphics | [`swiss-motion`](lemo-opuscar/styles/swiss-motion/STYLE.md) | *Five Rules for a Poster* — A concert poster lays itself out by five Swiss design rules; the fifth is to break just one. | Brand identity, Events, Design education |
| 37 | 60s Spy Title Sequence | [`spy-titles`](lemo-opuscar/styles/spy-titles/STYLE.md) | *The Velvet Cipher* — Opening titles for an imaginary 1964 spy film: a chase for a stolen key until the shapes lock into the title. | Title sequences, Event openers, Trailers |
| 38 | Art Deco | [`art-deco`](lemo-opuscar/styles/art-deco/STYLE.md) | *Midnight at the Starlight Hotel* — A grand hotel, 1930: a bellboy races lifts and revolving doors to deliver one letter before midnight. | Luxury & hospitality, Galas, Invitations |
| 39 | Pictogram Motion | [`pictogram-motion`](lemo-opuscar/styles/pictogram-motion/STYLE.md) | *Left Behind* — A yellow umbrella left on a bus waits out a sunny day on the lost-property shelf, then opens with 312 others when the storm comes back: objects, vehicles, weather and signs as beat-locked geometric pictograms. | Public services and city stories, Brand and event identity films, Explainers told through signs and objects |
| 40 | Bauhaus Shapes | [`bauhaus-shapes`](lemo-opuscar/styles/bauhaus-shapes/STYLE.md) | *COMPOUND* — One dot doubles every ten years: 128 after seventy, 6.02 without compounding, and the last ten years are worth all the rest. | Finance and economics explainers, Mechanisms and principles, Titles and chapter cards |
| 41 | Scale Zoom Explainer | [`flat-space-explainer`](lemo-opuscar/styles/flat-space-explainer/STYLE.md) | *The Long Way Down* — A little probe whose eye is a zoom lens fires a dotted sight line at each next stop and takes us from the Milky Way down to a virus. | Science explainers, Scale and size, Classroom |
| 42 | Text Flash Cuts | [`text-flash-cuts`](lemo-opuscar/styles/text-flash-cuts/STYLE.md) | *Behind You* — A letter, a phone call, a wall of windows, thirteen steps: the girl who told him not to look back is always one step closer, until she turns her head. | Suspense & drama trailers, Title sequences, Manifesto films |
| 43 | Silhouette Rhythm | [`silhouette-rhythm`](lemo-opuscar/styles/silhouette-rhythm/STYLE.md) | *Half a Beat* — A flock of flamingos moves on every beat, and one young bird is always half a beat late; the ripples the others left on the water teach it the beat. | Music videos, Sports and team films, Nature and festival openers |

### Film & Tape (5)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 62 | CRT ASCII Terminal | [`ascii-crt`](lemo-opuscar/styles/ascii-crt/STYLE.md) | *Tranquility.log* — A moon-base AI wakes after forty years to a signal from Earth, and replies by drawing “home” in characters. | Developer tools, Sci-fi, Tech brands |
| 63 | 1920s Silent Film | [`silent-film`](lemo-opuscar/styles/silent-film/STYLE.md) | *The Runaway Loaf* — A baker's boy chases a runaway loaf downhill, then breaks it in half for a hungry girl. | Comedy, Retro brands, Silent storytelling |
| 64 | Liminal Found Footage | [`backrooms`](lemo-opuscar/styles/backrooms/STYLE.md) | *Night Shift Orientation* — A new night-shift hire films their first night in an endless yellow office, following the rules on the wall. | Horror, Mystery & ARG, Game teasers |
| 65 | Scratch Film | [`scratch-film`](lemo-opuscar/styles/scratch-film/STYLE.md) | *The Night Climb* — A finger-long lanternfish climbs half a kilometre in the dark, hides its shadow with its own lights, and turns out to be one of countless animals rising every night. | Things that happen in the dark, One mark to a whole system, Small adventures told in light and shadow |
| 66 | Double Exposure | [`double-exposure`](lemo-opuscar/styles/double-exposure/STYLE.md) | *Mountains and Seas* — From the mountains to the sea as night falls: a stag, a wolf, an eagle, a salmon and a whale, each carrying its own place inside its silhouette, until the whale's harbour lands on the real shore. | Brand and city films, Documentary and series openings, Music video intros |

### Line Diagrams (8)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 44 | Blueprint | [`blueprint`](lemo-opuscar/styles/blueprint/STYLE.md) | *Patent Pending: The Cloud Catcher* — An inventor's blueprint draws, explodes and assembles a cloud-catching machine, and its revision cloud starts to rain. | Engineering, Hardware launches, Tech explainers |
| 45 | Isometric Infographic | [`iso-infographic`](lemo-opuscar/styles/iso-infographic/STYLE.md) | *From Bean to Cup* — A coffee's journey from the plantation to your hands, across one isometric world. | Process explainers, Supply chains, Annual reports |
| 46 | Exploded Teardown | [`teardown`](lemo-opuscar/styles/teardown/STYLE.md) | *21 Keys, Opened* — Half an open-source keyboard comes apart in one orbit, down to the chip, then closes with its real dimensions. | Hardware launches, Product pages, Spec explainers |
| 47 | Line-Art Cutaway | [`hardcore-info`](lemo-opuscar/styles/hardcore-info/STYLE.md) | *Where Is Your Phone's Antenna?* — A phone loses signal when held by the corner; taken apart, its metal frame turns out to be the antenna, cut into pieces your hand can bridge. | Hardware explainers, Product engineering, Science education |
| 48 | Color-Coded Mechanism | [`precise-mechanism`](lemo-opuscar/styles/precise-mechanism/STYLE.md) | *Three Systems Keep the Time* — A watch with no battery is cut open: its three systems are dyed one by one, the train races when the escapement is pulled out, and one slowed tick lets it all out again. | How machines work, Product and engineering explainers, Science teaching |
| 49 | Instruction Manual Art | [`instruction-manual`](lemo-opuscar/styles/instruction-manual/STYLE.md) | *Step Ten* — Two first-timers build a crib from a flat-pack manual, ten steps on one 45° page; step ten was never in the manual. | Assembly and set-up guides, Safety instructions, Product onboarding |
| 50 | Pen Plotter | [`pen-plotter`](lemo-opuscar/styles/pen-plotter/STYLE.md) | *8848.86* — At night under a desk lamp, a pen plotter draws Mount Qomolangma from real elevation data with four pens, and writes its height last. | Maps and terrain, Measurements and records, Generative and data drawings |
| 51 | Assembly-Line Diagram | [`assembly-line-diagram`](lemo-opuscar/styles/assembly-line-diagram/STYLE.md) | *The Disassembly Line* — A body cut open as a factory that runs backwards: a 12:30 sandwich is taken apart station by station, and six hours later it runs for the bus. | How a process works, Biology and medicine, Supply chains and pipelines |

### 3D & Miniature (8)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 78 | Brick Toy | [`brick-toy`](lemo-opuscar/styles/brick-toy/STYLE.md) | *Rocket from Spare Parts* — A brick astronaut builds a rocket from spare parts and flies to a brick moon. | Toys & kids, Product builds, Space |
| 79 | Paper Pop-up Book | [`paper-popup`](lemo-opuscar/styles/paper-popup/STYLE.md) | *Pip's Paper Adventure* — A pop-up book opens on a desk; a sprite named Pip adventures through paper worlds and jumps out into ours. | Children's books, Game trailers, Story films |
| 80 | Tilt-Shift Miniature | [`tilt-shift`](lemo-opuscar/styles/tilt-shift/STYLE.md) | *Toy Town Rush Hour* — Morning rush hour in a town that looks like a model: traffic, trains and tiny people. | City promos, Real estate, Transport |
| 81 | Low-poly Isometric Island | [`lowpoly-island`](lemo-opuscar/styles/lowpoly-island/STYLE.md) | *The Island That Grew* — An island and its village grow tile by tile from an empty sea, each tile a note, into a starry night. | Game trailers, World building, Calm content |
| 82 | Glass Product Render | [`glass-product`](lemo-opuscar/styles/glass-product/STYLE.md) | *Aura — Hear the Light* — Unboxing and close-ups of Aura, fictional glass earbuds, in strip-light sweeps and caustics. | Product launches, Consumer tech, Beauty |
| 83 | Memphis Diorama | [`memphis-diorama`](lemo-opuscar/styles/memphis-diorama/STYLE.md) | *Four Seasons in Pomelo Town* — One river bend, four seasons, one take; each turns when the big tree squats and springs back. | Web heroes, Ambient loops, Seasons |
| 84 | Isometric People Scene | [`isometric-picture-book`](lemo-opuscar/styles/isometric-picture-book/STYLE.md) | *Seventy-Two Seats* — Travellers board an isometric plane, and the order shows why one way is nearly twice as fast. | Everyday rules, Queues, Comparisons |
| 85 | Crayon World 3D | [`crayon-world`](lemo-opuscar/styles/crayon-world/STYLE.md) | *The Butterfly* — A first-person flight over a crayon village to one flower in an old man's garden; then his eyes, and what he says. | Short stories, Tributes, Journeys |

### Edit & Documentary (8)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 01 | Caption News | [`caption-news`](lemo-opuscar/styles/caption-news/STYLE.md) | *The Bee Ledger* — America lost 1.3 million bee colonies, yet the count rose 6 %: a news short that works with the sound off. | Social news, Report explainers, Data shorts |
| 02 | 1920s Newsreel | [`newsreel`](lemo-opuscar/styles/newsreel/STYLE.md) | *Knock-Knee Alert* — 1926: the papers say the Charleston will ruin America's knees; at Ford's own picnic the kids dance it anyway. | History stories, Fads & eras, Anniversaries |
| 03 | Live Countdown Split-screen | [`countdown`](lemo-opuscar/styles/countdown/STYLE.md) | *Counting Itself Down* — The last minute of the Artemis II launch, uncut: one cell opens to nine, and they merge into one at ignition. | Launches, Countdowns, Live events |
| 04 | City Symphony | [`city-symphony`](lemo-opuscar/styles/city-symphony/STYLE.md) | *One Day in New York* — One day in New York in time-lapse: rivers of light, a grid on the sixteenths, 1899 beside today. | City films, Music montages, Openers |
| 05 | Visual Investigation | [`visual-investigation`](lemo-opuscar/styles/visual-investigation/STYLE.md) | *The Hindenburg: Four Minutes, 32 Seconds* — Newsreel, photos, testimony and the 1937 inquiry on one clock: five sources point to the same spot. | Reconstructions, Fact-checks, Incident reports |
| 06 | Constructivist Montage | [`kino-montage`](lemo-opuscar/styles/kino-montage/STYLE.md) | *410 Days* — The Empire State's 1931 brochure credits its builders; the site film and Hine's photos answer: 2,500 a day. | Industry histories, Milestones, Collective effort |
| 07 | Sports Telestrator | [`telestrator`](lemo-opuscar/styles/telestrator/STYLE.md) | *Freeze Frame* — Down 3–0 at half-time, Fenerbahçe scored three in 12 minutes: freeze, draw, split screen, shot map. | Sports analysis, Match recaps, Coaching |
| 08 | Broadcast News Package | [`news-package`](lemo-opuscar/styles/news-package/STYLE.md) | *The Week in AI* — Four AI stories from one week in a full on-air package: rundown, headline strap, price board, spec card. | News round-ups, Bulletins, Market updates |

### Cartoons (6)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 52 | 1930s Rubber Hose Cartoon | [`rubber-hose`](lemo-opuscar/styles/rubber-hose/STYLE.md) | *Coffee Cup Chase* — A coffee cup chases a runaway sugar cube around the kitchen, 1930s-cartoon style. | Food & drink, Retro ads, Kids |
| 53 | 80s Cel Anime | [`cel-anime-80s`](lemo-opuscar/styles/cel-anime-80s/STYLE.md) | *City Lights, 1987* — A courier girl rides through a rain-soaked neon city to deliver a tape before the dawn launch. | Music videos, Game trailers, Nostalgia |
| 54 | Sci-Fi Sitcom Toon | [`scifi-toon`](lemo-opuscar/styles/scifi-toon/STYLE.md) | *Coffee Run* — A jaded genius opens a portal just to buy coffee and tumbles through ever-stranger universes. | Comedy, Tech brands, Social shorts |
| 55 | Mid-century Cartoon | [`midcentury-toon`](lemo-opuscar/styles/midcentury-toon/STYLE.md) | *Meet Pip* — A robot vacuum set up in three steps, told like a 1950s classroom film. | Set-up guides, Help centres, How-to |
| 56 | Comic History Cartoon | [`comic-history`](lemo-opuscar/styles/comic-history/STYLE.md) | *One Piece of Paper* — Alsace-Lorraine changed hands four times between 1871 and 1945: each time someone tore off the paper and pasted a new piece, and the woman living on it never moved. | Territorial changes in history, Light explainers on geopolitics, Market share and turf-war stories |
| 57 | Manga Panels | [`manga-panels`](lemo-opuscar/styles/manga-panels/STYLE.md) | *KOMA ONE: Thirty Frames a Second* — A street photographer chases a running light to the moment the pigeons rise; her pocket camera splits that second into thirty panels. | Music videos, Product launches, Anime openings |

### Sketch & Board (7)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 14 | One-line Drawing | [`one-line`](lemo-opuscar/styles/one-line/STYLE.md) | *The Line That Never Lifted* — One unbroken line draws a whole life, then the pen passes to a child. | Brand stories, Life milestones, Minimal ads |
| 15 | Whiteboard Explainer | [`whiteboard`](lemo-opuscar/styles/whiteboard/STYLE.md) | *Einstein in Your Pocket* — How your phone knows where you are: GPS, atomic clocks, and the 38 microseconds relativity adds every day. | Explainers, Online courses, Science |
| 16 | Chalkboard | [`chalkboard`](lemo-opuscar/styles/chalkboard/STYLE.md) | *The Story of Chinese Characters* — Chalk writes a popular claim about two characters, wipes it, and traces 射 back three thousand years. | Word origins, Myth-busting, Lessons |
| 17 | Sketchnote | [`sketchnote`](lemo-opuscar/styles/sketchnote/STYLE.md) | *How Bees Make Honey* — One bee makes 1/12 of a teaspoon of honey in her life; the pen follows one yellow drop from flower to jar until the whole page is a poster. | Lecture notes, Science explainers, One-page summaries |
| 18 | Stick-figure Explainer | [`stick-explainer`](lemo-opuscar/styles/stick-explainer/STYLE.md) | *Six Hands Away* — A chain of hands from you to a stranger: tested with letters in 1967, explained by rings that outgrow the Earth, closed around the globe. | Science explainers, Networks & social ideas, Data comparisons |
| 19 | Tablet Sketch Explainer | [`ipad-sketch`](lemo-opuscar/styles/ipad-sketch/STYLE.md) | *From Cherry to Cup* — The coffee in your cup turns into a red cherry, then walks back to the cup: ripening, drying, roasting and grinding, one colour change at a time on a single pencil page. | Food & drink explainers, Craft and how-to, Lifestyle science |
| 20 | Marker on Paper | [`marker-paper`](lemo-opuscar/styles/marker-paper/STYLE.md) | *How Far Can You See?* — A felt-tip marker works out how far the horizon is from a beach, then shows that climbing a hundred times higher only lets you see ten times farther. | Worked problems, Science explainers, Lessons |

### Light & Lines (5)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 73 | Circuit Board | [`circuit-board`](lemo-opuscar/styles/circuit-board/STYLE.md) | *Seven Milliseconds* — Rivers become copper traces as current runs 2,080 km from a dam to a phone charger. | Energy, Supply chains, Devices |
| 74 | Firefly Pointillism | [`firefly-pointillism`](lemo-opuscar/styles/firefly-pointillism/STYLE.md) | *Shine Back* — A firefly's blink is a question: a girl gets her answer as a deer, loses every light in a storm, and asks the whole dark with the last one. | Picture-book stories, Many becoming one, Night and nature lyric |
| 75 | Flow-field Wind Lines | [`flow-field`](lemo-opuscar/styles/flow-field/STYLE.md) | *Typhoon Yagi over Qiongzhou* — Thousands of ink wind lines, computed from the best track, draw Super Typhoon Yagi: the eye opening over the South China Sea, the landfall on Hainan, the spiral coming apart in Vietnam, and a whole week folded into one last line. | Storms, monsoons and other weather, Ocean currents and river floods, Any flow measured against a threshold |
| 76 | Oscilloscope Math | [`oscilloscope-math`](lemo-opuscar/styles/oscilloscope-math/STYLE.md) | *The Gibbs Phenomenon* — How do you roll a square out of circles? Spinning circles stack into a square wave, until a dive into one corner finds the 9% spike that never goes away. | Maths and physics lessons, Signals and electronics, Science explainers |
| 77 | Neon Tubes | [`neon-tubes`](lemo-opuscar/styles/neon-tubes/STYLE.md) | *Midnight Snack* — A neon cat goes out for the goldfish on the sign at the end of the street, cracks its bowl, and runs the fading fish home through the rain to the goblet on its own sign. | Shop openings and mascot stories, Nightlife and city-pop music videos, City and festival night idents |

### Painting & Illustration (5)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 09 | Crayon Picture Book | [`crayon-book`](lemo-opuscar/styles/crayon-book/STYLE.md) | *The Moon Can't Sleep* — The moon can't sleep, so a little girl climbs onto the roof to sing it a lullaby. | Picture books, Bedtime stories, Kids' learning |
| 10 | Watercolor Brush | [`watercolor`](lemo-opuscar/styles/watercolor/STYLE.md) | *Follow the Rain* — Follow the rain from Australia's red desert heart to its green coast in one unbroken painted walk. | Nature documentary, Travel, Science explainers |
| 11 | Impasto Oil Painting | [`impasto`](lemo-opuscar/styles/impasto/STYLE.md) | *The Colour of Rain* — In a grey, rainy square one red umbrella opens, and a waltz paints the whole plaza in colour. | Music videos, Art & culture, Emotional ads |
| 12 | Urban Sketch · Pen & Wash | [`urban-sketch`](lemo-opuscar/styles/urban-sketch/STYLE.md) | *Where the Wind Went* — A park that is only a pen sketch; wherever the wind carries her straw hat, colour follows. | City & travel, Architecture, Lifestyle brands |
| 13 | Colored-Pencil Science Illustration | [`colored-pencil`](lemo-opuscar/styles/colored-pencil/STYLE.md) | *The Other Half* — Do trees feed each other? A pencil drawing sinks below the grass, follows one grain of sugar along a fungal thread to the next tree, and pulls back over a whole wood joined underground. | Natural-science cutaways, Picture-book explainers, Hidden structures and processes |

### Screens & Interfaces (6)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 67 | Dark Tech Keynote | [`dark-keynote`](lemo-opuscar/styles/dark-keynote/STYLE.md) | *Room to Think* — Launch film for Tidy, a fictional app: one buried cursor snaps hundreds of windows back into place. | Product launches, SaaS, Keynotes |
| 68 | Mascot Screencast | [`living-screencast`](lemo-opuscar/styles/living-screencast/STYLE.md) | *Clawd Moves In* — Clawd hops out of the terminal into the Claude app and acts out plan mode and self-checks in one take. | Product tutorials, Feature launches, Onboarding |
| 69 | Sci-fi Hologram HUD | [`hologram-hud`](lemo-opuscar/styles/hologram-hud/STYLE.md) | *Volt · Spec Scan* — An e-bike is scanned into a hologram; target boxes lock onto the battery, motor and brakes. | Spec walkthroughs, Launch videos, Trade shows |
| 70 | Tabletop App Flythrough | [`desktop-flythrough`](lemo-opuscar/styles/desktop-flythrough/STYLE.md) | *Before the Ding* — A cat photo hops across app cards on a sunlit desk, from one phone to a friend's. | App explainers, Workflows, Products |
| 71 | Spreadsheet Film | [`spreadsheet`](lemo-opuscar/styles/spreadsheet/STYLE.md) | *The Hidden Column* — The total says treatment B; unhide the stone-size columns and A wins every group. Simpson's paradox told in one sheet, 1 cell = 1 patient. | Data literacy, Finance & costs, Analytics explainers |
| 72 | 1-bit Dither | [`one-bit-dither`](lemo-opuscar/styles/one-bit-dither/STYLE.md) | *The Moon's Fax* — February 1966: the first close-up of the Moon arrives at an English radio telescope as a newspaper fax, printed one line at a time in two inks, a day early and stretched too tall. | History told through a chain of media, Printing, scanning and signals, Night scenes and space |

### Data & Maps (6)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 94 | Data Storytelling | [`dataviz`](lemo-opuscar/styles/dataviz/STYLE.md) | *A Hundred Summers* — A hundred years of summer temperatures, where the chart itself tells the story. | Data journalism, Reports, Climate & science |
| 95 | Projection-Mapped Model | [`white-model`](lemo-opuscar/styles/white-model/STYLE.md) | *How a Flattened City Grew Back* — A projector paints Rotterdam's white model layer by layer, from the 1940 gap to today's towers. | Urban planning, Exhibitions, City data |
| 96 | Data Physicalization | [`data-physical`](lemo-opuscar/styles/data-physical/STYLE.md) | *Two Spirals* — Twelve years of wind and solar stacked as real plates, spiralling round a walnut dial until solar overtakes. | Annual reports, Investor decks, Energy data |
| 97 | Transit Map | [`transit-map`](lemo-opuscar/styles/transit-map/STYLE.md) | *6 Kilometres* — A printed metro map grows from one 6 km line in 1993 to 21 lines and 906 km. | Transport, Growth over time, Networks |
| 98 | 3D Map Explainer | [`map-explainer`](lemo-opuscar/styles/map-explainer/STYLE.md) | *Strait of Hormuz* — From the globe down into the strait a fifth of the world's oil squeezes through: two lanes, a cut through the sea floor, and pipelines that can carry only a fraction of it around. | News and geopolitics, Energy, trade and shipping, Rivers, borders and terrain |
| 99 | Blob Simulation | [`pip-simulation`](lemo-opuscar/styles/pip-simulation/STYLE.md) | *Is Faster Better?* — 160 flocked Pips race for beans: the fast ones eat first and run dry first, and after 20 generations the board turns blue. | Evolution and natural selection, Game theory and agent-based models, Epidemics, queues and markets |

### Print & Printmaking (8)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 28 | Risograph Print | [`risograph`](lemo-opuscar/styles/risograph/STYLE.md) | *Sunday Ride* — A Sunday-morning bike ride through the city — bakery, park, riverside — each stop adding an ink until three misregistered plates overprint. | Indie brands, Zines, Lifestyle |
| 29 | Halftone Dossier | [`halftone-dossier`](lemo-opuscar/styles/halftone-dossier/STYLE.md) | *Case File: Chubby* — A chubby orange cat stands trial for testing gravity and 4 a.m. parkour, and walks free. | Humour, Pet content, Social shorts |
| 30 | Woodcut Print | [`woodcut`](lemo-opuscar/styles/woodcut/STYLE.md) | *The Bell Founder* — A village spends a whole winter casting one bell; the first time it rings, the snow stops. | Folk tales, Craft brands, Book trailers |
| 31 | Copperplate Engraving | [`engraving`](lemo-opuscar/styles/engraving/STYLE.md) | *The Honeybee, Plate VII* — A natural-history plate engraves itself: the burin cuts the copper, the bee builds up line by line, and a watercolour wash brings it to life. | Museum labels, Science explainers, Brand heritage |
| 32 | Silkscreen Travel Poster | [`silkscreen-poster`](lemo-opuscar/styles/silkscreen-poster/STYLE.md) | *The Long Way Home* — A traveller crosses the world one full-bleed screen print at a time, a ticket stub counting the distance from home, until the far side turns into the way back. | Destination guides, Tourism, Event posters |
| 33 | Scratchboard Long Take | [`printed-long-take`](lemo-opuscar/styles/printed-long-take/STYLE.md) | *Thirty-Three Cranes* — Red-crowned cranes in a Hokkaido valley, one scratchboard take, counted back from 33 to 1,927. | Journeys, Wildlife, Landscapes |
| 34 | Pop Art | [`pop-art`](lemo-opuscar/styles/pop-art/STYLE.md) | *The Same Banana* — Almost every banana in the shops is one plant, copied: a wall of identical prints, an old banana eaten black by dots, and a wave of colour that turns into many bananas. | Everyday-object explainers, Brand and product posters, Small data stories |
| 35 | Vintage Engraving Collage | [`vintage-collage`](lemo-opuscar/styles/vintage-collage/STYLE.md) | *The Inverted Jenny* — A 1918 airmail sheet printed with its plane upside down: bought for $24, cut up and scattered, and number 66 is still missing. | The history of an object, Magazine-style explainers on ideas and society, Archive and collecting stories |

### Games (4)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 58 | 16-bit Pixel RPG | [`pixel-rpg`](lemo-opuscar/styles/pixel-rpg/STYLE.md) | *The Last Save Point* — At the final boss door a hero saves the game, and the save screen replays the whole journey. | Game trailers, Recaps, Nostalgia |
| 59 | 2.5D Pixel Art | [`hd-2d`](lemo-opuscar/styles/hd-2d/STYLE.md) | *The Lampbearer* — The lighthouse goes dark; a girl carries the last flame through a night forest and up the storm cliffs. | Game trailers, Fantasy, Story films |
| 60 | Microgame Frenzy | [`microgame`](lemo-opuscar/styles/microgame/STYLE.md) | *Five-Second Astronaut* — A clumsy cadet survives a five-second boot camp, faster and faster, until the boss: landing home. | Game trailers, Onboarding, Social shorts |
| 61 | Rhythm Game Show | [`game-show`](lemo-opuscar/styles/game-show/STYLE.md) | *Rhythm of AI, 1997 → 2026* — The history of AI as a rhythm game: models take the stage on the beat, and a report card closes the show. | Tech timelines, Year in review, Variety shows |

### Traditional Crafts (7)

| # | Style | Folder | Demo film — one line | Good for |
|---|---|---|---|---|
| 21 | Chinese Ink Wash | [`ink-wash`](lemo-opuscar/styles/ink-wash/STYLE.md) | *The Swordsman and the River* — A swordsman crosses the river on the water and splits the current with a single stroke. | Wuxia, Cultural brands, Poetry |
| 22 | Shadow Puppetry | [`shadow-puppet`](lemo-opuscar/styles/shadow-puppet/STYLE.md) | *Hou Yi Shoots the Suns* — Ten suns scorch the earth until the archer Hou Yi draws his bow, told with leather puppets on a lit screen. | Myths & folklore, Heritage, Festivals |
| 23 | Ukiyo-e | [`ukiyoe`](lemo-opuscar/styles/ukiyoe/STYLE.md) | *Toward the Mountain* — A traveller walks toward a distant mountain; every shot is a woodblock print, a great wave at the climax, the mountain and the whole scroll at the end. | Travel, Japanese culture, Poetry |
| 24 | Red Paper-cut | [`papercut-red`](lemo-opuscar/styles/papercut-red/STYLE.md) | *Nian Comes to Town* — On New Year's Eve the beast Nian comes to town, and one girl's giant paper-cut lights up the village to scare it off. | Lunar New Year, Festive greetings, Folk tales |
| 25 | Paper-cut Lightbox | [`paper-lantern`](lemo-opuscar/styles/paper-lantern/STYLE.md) | *The Last Night Train* — An old night train makes its last run, from a snowy mountain halt through a long tunnel to the sea, its lit windows going out one by one at the end of the line. | Journeys and travel, Farewells and anniversaries, Places and their stories |
| 26 | Stained Glass | [`stained-glass`](lemo-opuscar/styles/stained-glass/STYLE.md) | *The Dragon of the East Window* — Sunlight crosses a cathedral window from dawn to dusk, waking each pane of a knight-and-dragon tale. | Legends, Heritage, Holiday stories |
| 27 | Gilded Illumination | [`gilded-illumination`](lemo-opuscar/styles/gilded-illumination/STYLE.md) | *Borrowed Light* — In a painted world where only gold shines, the sun goes out; a girl carries the last lamp up the mountain and gives it its light back. | Fables and picture-book stories, Holiday and festival shorts, Brand and origin stories |

