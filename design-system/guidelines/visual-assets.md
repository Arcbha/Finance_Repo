# Visual assets — make it enriching, not documentary

## The problem this solves

A reel built only from type, numbers and a ruled background is *correct* and
*dull*. It reads as a documentary title card: accurate, unmemorable, and it
gets scrolled. What makes a business reel feel alive is **real-world
specificity** — the actual CEO's face, the actual company mark, the actual
building, the actual product. One recognisable image does more work than three
more animated statistics.

The rule: **every reel carries at least two real visual assets** beyond type
and background. A reel with none is not finished.

## What to source, in priority order

Take them in this order and stop when the frame is rich enough.

1. **The person.** If a named individual is in the story — a CEO who resigned,
   a founder, a regulator, a minister — get their photograph. This is the
   single highest-impact asset. Faces stop thumbs.
2. **The company mark.** The logo of the company the story is *about*. Used to
   identify the subject, not to brand the reel.
3. **The second company.** Acquirer, buyer, counterparty, rival. Two marks in
   one frame make a deal legible instantly.
4. **The thing itself.** The product, the plant, the storefront, the HQ, the
   aircraft, the ship. Concrete and photographable.
5. **The document.** The filing header, the exchange announcement, the
   newspaper masthead the claim came from — a crop, treated, as evidence.
6. **The place.** A skyline, a map, an exchange floor, if geography is part of
   the story.

## Source it from the internet first

**Do not ask the user for assets before you have tried to find them.** The
sequence is:

1. **Search the web** for the asset — the person's name plus "photo", the
   company name plus "logo svg" or "logo png". Company logos are almost always
   available; press photographs of executives usually are, via company
   newsrooms, exchange filings and press releases.
2. **Fetch and copy it into the reel's folder**, `reels/<slug>/assets/`. Copy
   it in; never hotlink an external URL from the scene file — the render must
   work offline.
3. **Prefer SVG for marks, high-resolution raster for faces.** A logo scaled up
   from a 200px PNG looks like a mistake on a 1080px frame.
4. **Note the source** for every asset in `notes.md`, so provenance is
   auditable later.

### When you can't find it

Only after searching, ask — and ask precisely. Not "do you have any images?"
but a named list the user can act on in one pass:

> Need for this reel: (1) photo of <name>, <role> — couldn't find one above
> 600px; (2) <company> logo, SVG or large PNG. Drop them in and I'll place them.

Say what you searched and what you found at insufficient quality. Then build
the reel with the assets you *do* have and leave a marked placeholder — never
stall the whole reel waiting on one image.

## How assets are treated

Assets are never dropped in raw. They enter the brand's register:

- **Photographs** always go through `DuotoneImage`. A full-colour press photo
  next to duotone type is the fastest way to make a reel look assembled from
  parts. Tint the ramp toward the beat's colour — `shadow="#2a0d10"` on a loss,
  neutral ink for context.
- **Faces**: crop tight — top of head to collarbone. A press photo's original
  framing is almost always too loose for a 9:16 frame. Slow push (≤3% over the
  frame) so the face is never still.
- **Logos** stay full-colour and untreated — a duotoned logo is unrecognisable,
  and recognition is the entire reason it is on screen. Place them on a small
  neutral plate if the canvas fights the mark. Keep them small; a mark is a
  label, not a hero.
- **Documents** get a hard crop to the one line that matters, duotoned, with
  the relevant phrase left legible. Never a full-page screenshot.
- **Everything** sits on the canvas structure, never edge-to-edge over the
  whole frame unless the beat is explicitly a full-bleed image beat (and then
  `pattern="none"`).

## Placement in the beat structure

- **Hook** — the face or the mark, entering as the headline lands. This is
  where the asset earns the most.
- **Context** — the thing itself, or the two marks side by side.
- **Price action** — no imagery. The chart is the image.
- **So-what** — the document crop, or the face returning smaller.
- **End card** — wordmark only. No third-party assets.

Two to four assets across a reel. More than four and the reel stops being
about the story.

## Third-party marks

Logos and press photographs of other companies appear to *identify the subject
of the story*. They are editorial use, not endorsement, and they never sit
beside the Rupee Mechanics wordmark in a way that implies partnership. Flag
every third-party asset in `notes.md` — see the existing flag on
`assets/reference/crest-shield.png` in `readme.md`.
