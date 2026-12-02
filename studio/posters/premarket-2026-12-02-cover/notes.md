# premarket-2026-12-02-cover: notes

**Brief.** This is the cover of the pre-market post for 2 December. Warren Buffett died at 96 the same morning the Nifty opens lower into Friday's RBI decision. The desk asked for a markets story, not a tribute.
**Claim.** "Buffett dies at 96. The Nifty loses its patience." (9 words; the tension word is "loses"; date label "2 December · Open")

## Facts
| On screen | Source 1 | Source 2 |
|---|---|---|
| Buffett died aged 96 on 1 Dec | Mint (pm-lead-0) | ET (pm-lead-1) |
| 1930–2026 on the trophy plate | born 30 Aug 1930 (Berkshire Hathaway / Wikipedia) | died 1 Dec 2026, Mint + ET |
| Nifty 50 25,893.25, −0.98% (slide 2) | Mint outlook | Yahoo ^NSEI 1 Dec (confirmed in postmarket-2026-12-01) |
| Rupee 92.50; best month in 8 years | Mint | ET |
| GDP 7.9% (July–September) | ET | Mint |
| Foreign inflow over $16bn in November, a record | ET | ET/Reuters ($16.5bn) |
| S&P 500 7,404.20 (+0.8%), Nasdaq 24,800.05 (+1.3%) | Mint outlook | Yahoo ^GSPC / ^IXIC chart API, fetched 2 Dec (7,404.20 / 24,800.05) |
| Berkshire shares go to charity through his three children | Mint | ET |

## Artwork (60/40)
- Before this post, 40% of the last 10 posts used editor art, so this one had to take a picture. 88 pictures were offered.
- I looked at three: shots-30 (engraved tortoise with a trophy), shots-20 (silhouette spinning a ball) and shots-37 (halftone profile).
- I chose `bm-20261128-191440-shots-30`, the tortoise of the fable holding its prize. It reads as patience: Buffett's way, and the opposite of a market gapping down.
- The bookmark had no note.
- Mode is `reimagine`. The medium is still the editor's engraving, its own pixels (Real-ESRGAN ×4, then ×2 on the crop). The fresh parts: re-inked in the palette, its caption and the small second version cut away, engraved trophy plates added, and the tortoise set looking up at the claim.

## Options (COVER-PLAYBOOK §11)
- a · same art: the engraving in violet and indigo on fog paper. This is the studio's pick, because it is the editor's art and the last editor pick was a.
- b · new palette: the same pixels re-inked citrine on indigo (color.json options.b).
- c · wild: a real Buffett photo turned into a trading-floor LED wall (numpy dot pass, `data-lowres-ok`, a deliberate dot look). Photo sources:
  - https://commons.wikimedia.org/wiki/File:Warren_Buffett_at_the_2015_SelectUSA_Investment_Summit_(cropped).jpg (public domain)
  - https://commons.wikimedia.org/wiki/File:Warren_Buffett_Wall_Street_Money_Never_Sleeps_Premiere,_New_York_City,_2010_(55363166973)-corp.jpg
  - I checked both photos and found no watermark or signature.
- How the pixels were made: `recipes/prep.py`. It is deterministic, seeded and draws nothing.

## Loops
1. Fixed the resolution of the engraving (second upscale pass) and the grounds (rendered at 2×). Set `language.medium` to illustration so it matches artMedium.

## Taste calls
- ◦ Depth (not flat) is 60% flat against a 55% target; cinema is 1.67, which passes. The engraving sits on open fog paper the way a print sits on its sheet. Filling that paper would crowd the claim and lose the print's air. The loop's camera travel will add depth once an option is picked.

## New move
`engraved-trophy-plate-carries-the-name`: the story's literal name and dates are set as engraved plates on the editor's own prop. This is why the route counts as mix, not metaphor; the last two covers were metaphor.

## Open doubts
- The tortoise smiles on a death-day cover. The claim keeps it a markets story, but the desk may want that checked.
- Option c's LED face reads at phone size only from mid-distance.
- On slide 3 the engraving's negative print shows a blobby face.

## Lessons
- An editor's engraving can be lifted to alpha and re-inked with any palette token. Options a and b then come from the same pixels with no redraw, and a whole series can be printed from one plate.
