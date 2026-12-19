# ai-credit-spreads — director notes

## Gate (3 lines)
- **Angle:** a contrast/thriller. Your IT stocks are up 15.8% this month, but the bond market just ran from the AI trade. Griffin ("bubble") against Gray ("almost parabolic") is the showdown. Payoff: "The bond market has picked a side. Your IT stocks haven't. Have you?" This hands the decision back to the viewer (SEBI-safe).
- **Visual idea:** the reel is printed on a bond certificate (guilloche background). Every chart is a pen recording on chart paper: the IT rally draws itself on a paper strip (hook), and the shock reads like a station log.
- **Signature:** `Seismograph`, a drum seismograph with a brass roller and paper feeding down. An ink stylus throws a tremor on "ran". It returns as a two-pen duel: a calm Nifty IT pen beside the shaking credit pen, with a marigold rule dropping between them on "side" (2.75 s + 5.8 s = 8.55 s). **Signature subtitle:** `seismo`. Each sense group lands on a live hairline trace, a marigold stylus dot rides at the end of the last word, and the emphasised word is recorded as one damped tremor that stays drawn (11/13 cues).

## Stakes (T15) / hook (T16)
STAKE: Indian IT stocks (+15.8% Sep 30 → Oct 22) against global bond investors fleeing AI risk. QUESTION: the bond market has picked a side. Have you?
Frame 0: RallyTape is already drawing. "Your IT stocks" is legible by 0.32 s, the figure counts from 0.1 s, and the shot pushes in from frame 0 (1.00 → 1.05).
Interrupt at 4.46 s: a whip into the Seismograph's first look, paired with the twist line "But the bond market just ran for cover."

## Shot per line (estimated timings)
| t | line | shot |
|---|---|---|
| 0.0 | Your IT stocks: up 15.8% this month. | RallyTape (Nifty IT October path; Nifty 50 flat dashed on "this") |
| 4.46 | But the bond market just ran for cover. | Seismograph #1 "quake" (whip in; tremor on "ran") |
| 7.20 | Its biggest risk-off in over a year, says Bloomberg. | HeadlineProof (01.jpg crop, highlight line 2, tags Bloomberg · 23 Oct) |
| 11.34 | The fear: debt-fuelled AI spending. | B-roll full: Microsoft Fairwater AI datacentre (2.6 s) |
| 13.96 | Thursday, the Nasdaq fell 2.6%. TCS, Infosys, HCLTech still hold October's gains. | PlayersBoard: Nasdaq −2.6% shock + TCS / Infosys / HCLTech October bars on their names, Nifty 50 row on "October's"; punch on "gains" (T13) |
| 21.86 | Ken Griffin warns of a bubble. / Jon Gray: demand is almost parabolic. | B-roll full pair: Griffin → Gray (4.45 s), name + firm labels |
| 26.30 | The bond market has picked a side. Your IT stocks haven't. Have you? | Seismograph #2 "duel" (pull reveal; rule drops on "side", Nifty IT label marked on "haven't") |
| 32.11 | — | EndBrand |

Mix (of 33.8 s): signature 8.55 s (25%) · B-roll 7.07 s (21%, 3 photos) · price/graph 4.46 s + comparison 7.9 s · news 4.1 s.
Camera v2: whip 4.46 (cut) · punch 21.05 ("gains", after every count has settled) · pull 26.30 (signature return). That is 3 accents, each ≥ 5 s apart.
Shots stay inside x 150–810 and y 330–1190 in world coordinates, so they stay inside the safe zone at up to ×1.17 combined zoom.

## Techniques (index.json, cards not opened: the budget went to the story)
- `x-2112030785037594624` (Subtitle play 1): "Line chart behind subject" → RallyTape's paper chart sits behind the hero figure. "Small lead-in big italic serif" → used only on the Gray "parabolic" cue. "Camera punch-in" → one punch on "gains". Leans on P9, P10, T3, T10, T11.
- `x-2111713640881778688`: "Alone, then text, then hold" → Seismograph #1 opens as the instrument alone, the tremor is the event, then it holds (F2, F13).

## Data (prices.json; % computed by the engine, never typed)
- Nifty IT 27,704.80 (30 Sep) → 32,081.25 (22 Oct) = +15.80%: NSE nsearchives ind_close_all + Yahoo ^CNXIT, identical. The 13 intermediate October closes are the RallyTape path (series `^CNXIT@date`), all checked (Yahoo within 0.0002%).
- Nifty 50 22,620.45 → 22,687.65 (+0.30%): NSE + Yahoo.
- TCS 2,050.60 → 2,506.90 (+22.25%), Infosys 994.10 → 1,153.35 (+16.02%), HCLTech 1,230.00 → 1,421.70 (+15.59%): NSE CM bhavcopy + Yahoo. TCS 22 Oct on Yahoo comes from chart meta regularMarketPrice and the 15:15 hourly bar, because the daily bar is null.
- Nasdaq Composite 26,702.86 (21 Oct) → 26,008.86 (22 Oct) = −2.60%: api.nasdaq.com (home exchange) + Yahoo ^IXIC.
- Unspoken, not on screen except inside the article crop: 17-month high, 129 bp, 78 bp CDS, "best day in more than two years" for Treasuries. All are Bloomberg-only, and no second source was found (P6).
- Spoken without a figure: "biggest risk-off in over a year, says Bloomberg" (attributed). The Griffin and Gray quotes are attributed views.

## Assumptions / open items
- Article URL: not found online (search for the headline and the quotes returned nothing). The screenshots are the source, and the HeadlineProof is cropped from 01.jpg.
- The window is "this month" = 30 Sep close → Thu 22 Oct close. NSE had not opened on 23 Oct at build time (08:25 IST). If the reel is published after Friday's session, the hook figure is stale and needs a re-check.
- "Your IT stocks haven't [picked a side]" is the reel's reading of the facts (still +15.6–22.3% for the month, −0.2 to −1.3% on Thursday). It is not a forecast.
- The capStyle contract was confirmed by grepping 3 lines of engine/runtime/play.js (words carry t/k/sp/at; the render gets {mode, col, glow, out}). Nothing in engine/ was changed.

## Assets (assets/sources.json, studio/asset-ledger.json: real URLs restored)
- photo-fairwater.jpg: Microsoft blog, "Inside the world's most powerful AI datacenter" (18 Sep 2025). https://msblogs.thesourcemediaassets.com/2025/09/OMB-Datacenter-Hero-9_18_25.jpg (1920×1280)
- photo-griffin.jpg: Milken Institute Flickr 40777520133, original 3840×2560, square crop on the subject → 2560².
- photo-gray.jpg: Milken Institute Flickr 55247965827 ("Global Capital Markets | Jon Gray President and COO…"), original 2000×1333, crop → 1290×1333.
- headline.png: crop of news/inbox/ai-credit-spreads/01.jpg.
- All three photos are upright on assets/contact.jpg. The contact sheet was printed before the URLs were restored, so its captions show file://.

## Reel-local shots (for the learner if published)
`shots/RallyTape.js` · `shots/Seismograph.js` (signature) · `shots/PlayersBoard.js` · `shots/caption-seismo.js` (capStyle `seismo`) · `shots/guilloche.js` (background).
Own-shot runtime ≈ 4.46 + 8.55 + 7.9 = 20.9 s of 33.8 s (62%).
Weak line, if the voice pass needs cuts: "Its biggest risk-off in over a year, says Bloomberg." It could merge into HeadlineProof under "ran for cover".
