# polymarket-india — director notes (v3 · reel-script skill T19 · 2026-10-29)

**Angle:** the bet that still works is the danger — India blocked Polymarket, Polymarket never blocked India, so rupees still get in (VPN, USDC) to an app no Indian bank, regulator or rule stands behind.
**Visual idea:** a cricket ground at night (what Indians bet on); the crackdown happens to the ground's own hardware — a phone shutter, the stadium gates, the lighting panel, the floodlights — while the money takes the service tunnel underneath and the phones in the stands stay lit.
**Signature:** `FloodlitBowl` — floodlights die bank by bank on "The website went *dark* in May" (17.3–19.3 s), returns dark with only the phones lit and a pull-out reveal on "Polymarket's rules let you in. No Indian rule comes *with* you." (37.4–42.8 s) — 7.4 s total, non-adjacent.

## Hook options (reel-script step 2)
1. Contrast — "India blocked Polymarket. Polymarket never blocked India." Sharp, but the viewer isn't in it; kept as the RE-HOOK at 4.6–8 s.
2. Direct question — "Betting on IPL over a VPN? Whose rules cover you?" Reads like an ad, puts "VPN" in the first second (could read as a how-to), two questions.
3. **Kept** — thriller / pattern interrupt: "Your cricket bet still goes *through*. That's the problem." Their money in second 1, counter-intuitive (working = bad), 6 words, and it matches frame 0 (the thumb taps YES, the pay row goes through; the shutter slams on "blocked").

## Self-score (reel-script step 6)
| criterion | 1–5 | note |
|---|---|---|
| Hook: would a muted thumb stop in 1 s? | 4 | phone with "Will India win the final?" + YES tap, burned "through." by 0.35 s |
| Stake: is it the viewer's money, said plainly? | 5 | "your cricket bet", "your money there", "keep money on it" |
| Specific: every line has this story's noun or number | 4 | "That's the problem." is the one generic line — kept as the 3-word punch after the hook |
| Flow: each line earns the next | 4 | hook → contrast → Kalshi → law → dark → X → bank wall → tunnel → minister vs minister → answer → CTA |
| Spoken: reads aloud without stumbling | 4 | short fragments; aliases for Vaishnaw / 69A / USDC |
| Slop-free | 5 | none of the banned phrases; one "It's not X" pattern: none; named actors only |
| Payoff closes the QUESTION | 4 | "Polymarket's rules let you in. No Indian rule comes with you." — answers whose rules |
| One natural CTA | 5 | "Would you keep money on it? Comment yes or no." (no advice to bet / use a VPN) |

## Techniques (2 cards, unchanged)
- Ghost-word-on-band → the `sodium` lamp halo behind the key word (x-2112030785037594624 "Subtitle play 1") — T10, T12.
- "Dot-glyph field over glow floor" + "alone, then text, then hold" (x-2111713640881778688) → crowd phone-dot fields (bowl, StandsPoll), the hook phone alone then the block — T16, T17.
- Camera v2 (T11): frame-0 push on the phone, punch "problem" (3.6), whip into the panel on "Since" (10.3), punch "dark" (18.5); the bowl's return is the pull (its keys zoom 1.75 → 1.0). 3 accents, ≥ 5 s apart.

## Shot plan v3 (estimated timings, compiled — voice 45.8 s est., reel 47.9 s)
1. 0.00 PocketMarket — "Your cricket bet still goes through. That's the problem. India blocked Polymarket." (tap "bet", pay "through", shutter starts "problem", slams "blocked" 4.97 = the interrupt)
2. 6.54 RollerShutters — "Polymarket never blocked India. Rival Kalshi did." (tape "never", tag "India", Kalshi sign/shutter "Kalshi"/"did")
3. 10.25 BreakerPanel (whip in) — "Since 1 May, money games are banned. MeitY named Polymarket under Section 69A." (trips May / banned / Polymarket / sixty-nine)
4. 17.28 FloodlitBowl #1 lit — "The website went dark in May." (banks die website / went / dark / May; punch "dark")
5. 19.26 HeadlineProof (Mint) — "Last week, its X account was withheld."
6. 22.34 ServiceTunnel (NEW) — "Banks can't process bets. Users slip in by VPN, with USDC." (grille "process", BARRED "bets", note turns "slip", VPN "VPN", coin "U")
7. 27.14–31.61 B-roll full Ashwini Vaishnaw — "Ashwini Vaishnaw: players are victims, not criminals."
8. 31.66–34.93 B-roll full Priyank Kharge — "Priyank Kharge warned: ban it,"; 34.93–37.39 B-roll full IPL crowd → Wankhede bowl (on "Who") — "and players go offshore. Who protects your money there?"
9. 37.39 FloodlitBowl #2 dark (pull reveal) — "…money there? Polymarket's rules let you in. No Indian rule comes with you."
10. 42.81 StandsPoll (NEW) — "Would you keep money on it? Comment yes or no." (underline "money", buttons "Comment", YES "yes", NO "no")
11. 46.16 EndBrand
B-roll 10.2 s of 47.9 s (21 %), 4 photos, none twice. Signature 2.0 + 5.4 = 7.4 s. Own shots: 7 of 9 A-roll shots. Sodium on 100 % of cues.
Estimate-only caveat: one caption-to-caption gap of 1.58 s ("players are victims," 28.9 s) on the estimated clock; the real take (speed 1.09) runs ~10 % faster — re-check at the voice pass.
Weak-line watch for the voice cut: "That's the problem." and "Rival Kalshi did." are the first cuts if the take runs long.

## Engine note (for Claude Code)
- `engine/assets.py` crashes with `KeyError: 'phash'` at the ledger write whenever one requested photo fails (Wikimedia 429) — the successful photos are still saved. Not fixed here (engine/ is off-limits to the director).

## Sources (every spoken number / date / law — two each)
- X account withheld in India (legal demand; visible 22 Oct 2026): Mint https://www.livemint.com/companies/news/polymarket-blocked-in-india-what-the-prediction-market-does-why-it-was-banned-and-what-went-wrong-11792725722366.html · CryptoTimes https://www.cryptotimes.io/2026/10/22/polymarkets-x-account-withheld-in-india-months-after-website-restrictions/ · SigmaPlay https://sigma.world/news/polymarkets-x-withheld-india-modi-legal-demand/
- "Nearly five months" after the website block: Mint ("nearly five months after the Centre moved to restrict access"; DNS blocks 21–22 May) · Crypto Briefing https://cryptobriefing.com/india-blocks-polymarket-targets-kalshi/ (blocking order 21 May 2026) · nextpredict https://nextpredict.io/legal/india/ (formal blocking order 21 May 2026) → 21 May → 22 Oct = 5 months.
- Rules notified 22 April 2026, in force 1 May 2026; money games banned whether skill or chance: Mint · nextpredict ("rules came into force on May 1, 2026") · startpolymarket https://startpolymarket.com/countries/india/ ("took effect on 1 May 2026") · valuethemarkets https://www.valuethemarkets.com/cryptocurrency/news/indias-ban-on-polymarket-and-impacts-on-prediction-markets
- Section 69A of the IT Act (25 April MeitY advisory naming Polymarket as blocked): Mint · nextpredict ("reported to rest on Section 69A of the Information Technology Act"); 25 April advisory also in Crypto Briefing, valuethemarkets.
- Polymarket has not put India on its own geo-restricted list: Mint · startpolymarket ("Polymarket has not geoblocked India") · nextpredict · Polymarket docs https://docs.polymarket.com/developers/CLOB/geoblock (India absent from blocked and close-only lists, checked 23 Oct 2026).
- Kalshi lists India as restricted: Mint · crypto.news https://crypto.news/kalshi-restricts-indian-users-after-regulatory-pressure-on-prediction-markets/ (updated members' agreement, June 2026).
- VPNs + rupees converted into USDC flagged by authorities: Mint · startpolymarket (INR→USDC treated as circumvention) · Crypto Briefing (Polymarket settles in USDC; advisory warned VPN providers).
- Indian markets on state elections and cricket: Mint ("substantial trading activity around Indian political and sporting events, including state elections and cricket").
- Banks and payment systems barred from processing online-money-game payments (Online Gaming Act 2025): Drishti IAS https://www.drishtiias.com/daily-updates/daily-news-analysis/promotion-and-regulation-of-online-gaming-act,-2025/print_manually ("Banks and financial institutions are barred from processing payments for such platforms") · India TV https://www.indiatvnews.com/technology/news/new-online-gaming-bill-spares-players-cracks-down-on-advertisers-and-promoters-sources-2025-08-20-1004352 ("banks and payment systems barred from processing such payments").
- Ashwini Vaishnaw (IT minister): players are victims, won't be penalised: Business Today https://www.businesstoday.in/india/story/players-are-victims-wont-be-penalised-bill-to-regulate-online-gaming-betting-passed-in-lok-sabha-490309-2025-08-20 · Tribune https://www.tribuneindia.com/news/business/new-gaming-bill-proposes-no-punishment-for-players-of-online-money-games-action-against-service-providers/amp ("not criminals" is our paraphrase of "won't be penalised").
- Priyank Kharge (Karnataka IT minister), Aug 2025: a ban would push players to offshore platforms: Business Today https://www.businesstoday.in/india/story/citizens-will-be-forced-to-play-on-offshore-servers-in-china-priyank-kharge-as-online-gaming-bill-2025-gets-passed-in-lok-sabha-490409-2025-08-21 · The Week / PTI https://www.theweek.in/wire-updates/national/2025/08/20/mds3-ka-online-gaming-minister.html ("ban it, and players go offshore" is a paraphrase of "prohibition would drive users to unregulated offshore platforms").
- "Last week" = X withholding visible 22 Oct 2026; today 29 Oct 2026.
Spoken figures: 1 (1 May), 69 (Section 69A). Dates only — no price/figure beat.

## Assets
- Ashwini Vaishnaw — Wikimedia Commons (Wikidata P18) https://commons.wikimedia.org/wiki/File:Ashwini_Vaishnaw_addressing_the_Media_after_assuming_charge_as_the_Minister_of_Railways_at_Rail_Bhavan.jpg
- Priyank Kharge in the Karnataka assembly — DH Photo via Deccan Herald https://www.deccanherald.com/india/karnataka/neither-shaken-nor-surprised-karnataka-minister-priyank-kharge-says-getting-threat-calls-abuses-for-questioning-rss-3763552
- IPL crowd at Wankhede — gsurya, Flickr https://www.flickr.com/photos/gsurya/18117927509/
- (v2 only, unused in v3) Shayne Coplan — Paul Morigi / Haddad Media, Flickr https://www.flickr.com/photos/haddadmedia/54479645814/
- Wankhede Stadium, Mumbai, floodlit — Kush Mehta, Flickr https://www.flickr.com/photos/kushmehta08/8383297422/
- Polymarket popup bar — Joe Flood, Flickr https://www.flickr.com/photos/joeflood/55164127775/
- Headline: Mint article above (crop from news/inbox/polymarket-india/01.jpg if the page is blocked).

## Decisions
- No price beat: not a listed company; listed gaming names (Nazara, Delta Corp) are not moved by this news and naming a sector would trigger T13 without a story reason.
- SEBI/legal: no line tells anyone to use a VPN or to bet; the close is a question.
