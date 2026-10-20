# eternal-q2 — notes

**Angle.** The Nifty is down 12.4% in 2026 and Eternal is up 15.2%. Brokerages expect profit to jump 351% (Kotak) as Blinkit scales. On Wednesday the stock has to deliver on that bet.
**Visual idea.** The reel is a delivery order. The hook is a bill, the background is a street map with a route drawing itself across the reel, the price beat is a road and the close is an order tracker that says "arriving Wed 21 Oct". The open loop is the bill, and the end pays it off.
**Signature.** WrongWayRider: the market is a lane of ink cars streaming down the frame (−12.4%); Eternal is one marigold delivery rider riding up the other lane against them (+15.2%), and the lane arrows light on "against".

## Data (all in prices.json)
- ETERNAL.NS 31 Dec 2025 278.05 → 19 Oct 2026 320.20 (+15.16%); Nifty 26,129.60 → 22,888.95 (−12.40%). NSE archives (bhavcopy / ind_close_all) = Yahoo exactly. 19 Oct is the last close before the article (20 Oct bhavcopy not yet published).
- Kotak Institutional Equities (Mint + Business Standard 19 Oct): adj PAT ₹293.2 Cr +351.1% YoY, revenue ₹23,729.3 Cr, EBITDA ₹854.2 Cr (also Whalesbook).
- Motilal Oswal: Blinkit NOV +22.7% QoQ (Mint + BS 29 Sep MOSL note). HDFC Securities: 250 new Blinkit stores in Q2 (BS + Whalesbook).
- Dropped as single-source (Mint only): MOSL QC NOV +80% / FD +21.7% YoY, net profit ₹392.8 Cr / +504.3%, take rate 21.5%, GPM 27%.
- "Profit" in the hook = Kotak's *adjusted* PAT; the bill labels it "ADJ. PROFIT · YoY".

## Techniques (cards: x-2110086295242625024 Motion fluidity, x-2112030785037594624 Subtitle play 1)
- Oversized figure overflows the frame: the TOTAL on the bill is wider than the paper (F22 hook, F19 count lands at the end of the spoken figure).
- Small lead-in, big italic serif, plus a marker swipe under words (serif cues on "expects", "rose", "deliver"; paper theme marker). T3.
- Camera punch-in after the counts settle (T7): punch on "against", whip into the price beat; phrase re-frames at low levels (T4).

## Shot plan (estimated timings)
| t | line | shot |
|---|---|---|
| 0–4.0 | Up 351%. That's the jump in profit Kotak expects | OrderBill (reel-local) |
| 4.0–6.1 | from Eternal on Wednesday | HeadlineProof |
| 6.1–8.3 | The engine is Blinkit | B-roll full: Blinkit handover + Dhindsa cameo |
| 8.3–14.2 | Order value up 22.7%… 250 new dark stores | FieldFigure, texture pin-drop (reel-local); B-roll: Zomato app (11.2–12.5) |
| 14.2–17.6 | …says HDFC Securities | B-roll full: Blinkit bag, Zomato rider |
| 17.7–25.7 | Nifty fell 12.4%. Eternal rose 15.2%. Against the traffic. | WrongWayRider (signature); B-roll Zomato fleet on "traffic" |
| 25.7–27.8 | On Wednesday, it has to deliver | ArrivingCard (reel-local) |
| 27.8 | | EndBrand |
- B-roll ≈ 8.0 s / 29.5 s ≈ 27%. Reel-local shots ≈ 14 s ≈ 48%. Stock cards: HeadlineProof, FieldFigure, EndBrand (FieldFigure is the only one that ran in 2 of the last 3 reels).
- Weak line: "says Motilal Oswal" / "says HDFC Securities" are attribution tails; at the voice pass they can be trimmed if the take runs long.

## Critic loop 1 (audit/critic-1.md) — applied
- B-roll on the dark-stores line is now 3 photos (dark-store slot / bag / Zomato rider) on dark · says · Securities, closing the 2.05 s gap from 14.24 s. No Blinkit dark-store interior ≥1200 px found (ITLN's Ranchi store visit has only a GIF; Reuters/Bloomberg not reachable), so the Blinkit handover photo fills the first slot.
- The 250 count now starts on "hundred", after the photo dissolve (T7).
- kot ticket width now fits its cue, up to the 817 px column, and wraps between words; it never clips.
- Dhindsa cameo now enters on "engine" (≈1.4 s on screen); no ≥1200 px source found, so the Forbes India 1200×900 original is kept.

## Novelty (shots/)
route-map (background) · pin-drop (texture) · kot (caption style) · OrderBill · WrongWayRider · ArrivingCard (shots). All are new to studio/novelty.json; none reuse spacex-earnings' orbit-deck / starlink-shells.

## Assets (assets/sources.json)
- headline.png: Mint article (assets.py --article).
- Blinkit handover, Blinkit bag, Zomato rider, Zomato fleet: eternal.com press images (b.zmtcdn.com/data/o2_assets/…). The fleet image is cropped to drop the "Wellbeing Survey" overlay card.
- Zomato app: Reuters (reuters.com/resizer/v2/5UFCIOGRDJNHRJFSVT32CP7RZQ.jpg).
- Albinder Dhindsa: Forbes India (Amit Verma), 1200×900. This is the largest original found and is below P4's 1200 px short side. Used as a cameo cutout only; installed by hand with a rembg cutout and recorded in sources.json.
- logo-eternal.svg: eternal.com. The Blinkit logo was not fetched (Wikimedia 429, blinkit.com 403) and isn't needed: the bag photo carries the mark.
