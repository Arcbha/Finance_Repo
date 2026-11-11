# Script lab — every script verdict, so the reel-script skill keeps improving

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

One entry per editor reaction: the line, what they wanted, the rule it implies. Two repeats of a rule → move it into
`.claude/skills/reel-script/SKILL.md` (bump its version). Newest first.

## 2026-11-11 · eaaa-india-alternatives-q2 v1 (storyteller, Phase A — section-first S1/S2/S3, no editor verdict yet)
- A "140% dividend" headline is a % of face value. Say the face value and the rupee amount in the turn line ("But that's on a ₹5 face value, so it's ₹7 a share"), and put the yield on price on screen (₹7 = 0.4%). This is also how a record date stops reading as "buy before the 17th": the record date stays a screen-only fact tag, and the reel's own maths shows it isn't worth chasing.
- "Listed at a 4% premium" was the listing-day close (₹1,727.80, +3.8%). The listing price was +0.6% (₹1,675.50). Check the bhavcopy OPEN against the CLOSE before repeating a listing-premium claim. For a new listing, compare the last close with the issue price, and keep the Nifty since-listing as an unspoken benchmark.
- Read the board outcome itself: it said a "second interim dividend" (the outlets said "interim dividend"), so never say "first dividend". It was filed at 13:31 IST, during market hours, so the day's high may be a reaction. Don't claim it.
- A section-first clock under the estimate: a 2-word company name ("Edelweiss Alternatives") costs ~1.4 s, so a hook with that name + a % figure + one word runs ~4.3 s. Keep the hook→explainer break at 0.2 s so the beat cut lands at ≤ 4.5 s. An industry mechanism (raise → deploy → fee every year) needs one ~18-word builder (~8 s). Its payoff (profit vs revenue) is another ~10 s, so S3 ends near 33 s, not 22, unless the payoff moves out.

## 2026-11-10 · balrampur-chini-pla-plant v1 (storyteller, Phase A — section-first, no editor verdict yet)
- A "returns in 1 year" headline depends on the start date: the source's "over 50%" is 7 Nov 2025 → 9 Nov 2026 (+52.2 %; last close on or before the same date a year back), while 10 Nov 2025 → 9 Nov 2026 is only +42.8 %. Reproduce the source's 3- and 6-month figures with the same rule to prove the window, then state the window in prices.json.
- When the angle you'd reach for ("contrast") is inside the ledger cooldown, the same facts carry an advice-question: plot hook (company → what it is → the number → the stake word), the stock % as the re-hook, and the "is it priced in?" stake handed back as the CTA, not a "comment yes or no".
- Don't put a rally next to a project with a causal word ("up 52% on plastic"): the source credits the plant, earnings, the dividend and an upgrade together. Juxtapose with "But" and let the viewer weigh it.
- Milestone words: "commissioning" (H2 FY27) and "commercial operations" (Q4 FY27) are different. Q3 → Q4 is not a proven delay, so the voice says only "starts selling in early 2027". The company already sells imported PLA, so "sales only start" was wrong and became "the plant only starts selling".
- Mechanics: script_check counts emphasis per break-delimited span, so two *…* in a hook sentence without a break fail. Drop the weaker one rather than add a break (each break costs ~0.2 s of the 3.5 s hook).

## 2026-11-10 · amd-google-epyc-rally v1 (storyteller, Phase A — hook-standard test, no editor verdict yet)
- Hook written for kinetic type: two short spoken sentences whose impacts are ≤ 3 words each (AMD · YOUR · NASDAQ 100 FUND · JUMPED · +13.3%). The company is the first spoken word (0.35 s), and the viewer's money is the fourth. Under the estimate, "AMD is in your Nasdaq 100 fund" put the number at 4.0 s; the alias `{Nasdaq 100|Nasdaq}` (screen keeps "100", voice drops "hundred") moved it to 3.48 s. Budget for a ≤ 3.5 s hook: ~10 spoken words including the number.
- The rejected contrast hook ("Google makes its own AI chips…") became the second frames as one sentence with the BUT inside it ("…, but it still picked AMD."). One clause per impact, and the re-hook lands at 5.2–9.1 s with no question line needed.
- A same-day headline % from the source (12 %, body "12.5 % to an intraday high") was the high at the time it was written. Reconcile from open / high / close on both sources and ship only the close (+13.26 %), labelled MONDAY CLOSE. The intraday high must not sit in prices.json `checks` for a date that also has a close (script_check reads it as a disagreement): keep it under `series.<T>.intraday`.

## 2026-11-09 · nvidia-huang-nasdaq-rebound v1 (storyteller, Phase A — no editor verdict yet)
- A story written while the US session is still open: the source's own figures disagreed (Nasdaq "over 3%" vs "over 2%", Nvidia "9%" vs "8%"). The 9% was the intraday low: say "almost 9% at one point", show "−8.8% · DAY LOW" (low vs prior close, two sources). Directions ("the Nasdaq rose", "AMD and Broadcom went up") ship only when each one's day LOW is above the prior close on both sources; no index % until the close prints.
- A real person's private life + an espionage allegation: say only the attributed allegation ("According to reports, US officials suspect…"), the denial and the board's own words, in that order, so the claim is never left unanswered; the private-life line (two-sourced) was left out because the market reacted to the board's investigation. The lens stays on the money: one stock vs the basket on the same Monday.
- Mechanics: script_check splits clauses on commas and full stops, not on `<break>` tags — a 13-word clause with a break inside still fails T31; restructure with a comma ("and the board, in its words, has no reason…"). Budget: 111 words + 15 breaks ≈ 48.3 s voice, 50.5 s with the end hold.

## 2026-11-01 · sun-pharma-q2 v1 (storyteller, Phase A — no editor verdict yet)
- A results paradox ("profit −36%, stock up") is told as: paradox → "But sales grew" (re-hook) → "So what pulled profit down?" → the one-offs as two counted blocks → "Take both out" (1.0 s break, the biggest number) → the head fake "But some of this isn't over" → last line "profit fell 36%, but the business didn't".
- Adjusted profit is after tax: never show net profit + one-offs = adjusted as a sum (₹1,989 + ₹1,269 ≠ ₹3,162). Say "take both out, and profit was ₹3,162 Cr".
- Check the source's dates against the calendar and the filing: the source said "Friday … 31 October" (a Saturday); results day was 30 Oct. Check the sector index on the price day too — Nifty Pharma rose more than Sun Pharma, so the voice says only "went up", never "beat".
- Budget: 108 words + 20 breaks ≈ 47 s; a 120-word draft ran 53.5 s. Aliases say "crore", not "crore rupees" (saves ~0.4 s each).

## 2026-11-01 · us-stocks-3-risks v4 (editor: "what we are making is only B-roll; we still lack the A-roll") -> T37
- Narration kept word for word (the editor liked it); only the AV table changed. v3's table was 16 separate set pieces (balance, slot, clock, slab…) each replacing the last — every row read as B-roll, nothing continuous.
- v4: 5 chapters + recap on one spine (01 Nifty down · 02 Your gain · 03 The rupee · 04 Few buyers · 05 Tax · Back home), the ₹ coin riding the spine as host, a fixed chip slot, ONE diagram that grows step by step and is folded into the recap; every row tagged A-ROLL or B-ROLL INSERT, inserts ≤ 2.3 s and handed back through the coin. Rule: the AV table plans the A-roll world first (spine, host, chip, growing diagram), then marks the few inserts; a new mechanism adds to the canvas instead of replacing it.

## 2026-10-31 · us-stocks-3-risks v2 (storyteller rewrite, awaiting the editor)
- v1's example was one compressed line ("In its example, Google climbs, but the rupee gets stronger while you hold, so your gain shrinks when you convert it back") — three moves in one sentence, no numbers, nothing for a graphic to step through.
- v2 tells it in six steps, one number per step, in graphic order: 10 shares at $240 (voice) → ₹2,28,000 you pay (screen) → Google rises to $280 (voice) / $ +16.7% (screen) → rupee stronger, ₹90 (voice) → "each dollar brings home fewer rupees" (the gloss a first-timer needs) → $ +16.7% vs ₹ +10.5% (screen). Rule: split a worked example so the voice says the inputs and the screen shows the results (V10), and say the mechanism in one plain clause ("fewer rupees per dollar") rather than the jargon ("the rupee appreciates").
- Jargon swapped for life words: "slab rate" → "taxed like your salary". A listicle CTA ("which one would hurt you most?") dies with the listicle; the CTA grows from the last line instead.

## 2026-10-31 · us-stocks-3-risks (editor: "the script English is written the AI way with a lot of slop") -> T31
- Lines the editor read as slop, from the approved script (do not write them again): "Mint flags three risks that can eat your gain." · "That's just the first." · "Meta, Nvidia, SpaceX are a few taps away." The pattern: listicle frame ("three risks that..."), marketing idiom ("a few taps away"), journalese ("flags"), rhetorical scaffolding ("that's just the first").
- Wanted: plain Indian English to one friend, short concrete sentences, clauses of 3–6 words (they become the subtitle lines, T33). Say the thing: what happens to the money, in rupees, in the order it happens.
- Self-score gave "Slop-free 5/5" and script_check passed: neither catches this. The anti-slop pass must read the script aloud as a person and strike any line the viewer would not say to a friend; the critic checks it (step 12).
- The editor gave no rewrite lines yet: add his own phrasing here when he sends it.

## 2026-10-30 · us-stocks-3-risks v1 (storyteller, Phase A — a listicle article, no editor verdict yet)
- A "3 risks" article is an AND-THEN list by nature. It passed the dance by giving the list one carrier object (a ₹ coin
  that leaves the Nifty, becomes dollars and loses a bite per risk) and head-fake links between the items: "That's just
  the first." (after the long currency builder) and "Even a clean exit gets taxed…" (the BUT into risk 3).
- A hero that the VO can't say without repeating it (V10) gets a plain-word stand-in that the hero defines: "if you sell
  "Google climbs" / "your gain shrinks" under "$ +16.7%" / "₹ +10.5%". Exception (critic, us-stocks-3-risks v2): a
  threshold the rule turns on (a holding period, a limit) is said in the voice in plain words ("Sell within two
  years," under "24 MONTHS"), never as a vague stand-in ("too soon") the picture alone must define.
- Critic (us-stocks-3-risks v2): "may have few buyers, so you may sell for less" hedges twice and reads flat. Rule: one
  hedge per sentence, on the cause; the consequence is said plainly ("can have few buyers, so you get stuck selling
  cheap"). A contrast word that leans on the example ("smaller" after Google) gets its bridge ("But smaller …").
- A source's hypothetical (Google at $240/₹95) ships only as a plain example ("Say you buy …", tag "EXAMPLE"); its %
  are computed from the article's inputs into prices.json `figures` with `"example": true`.
- Editor (T36, 2026-11-01): "Never mention Mint or whatever source I give you." Rule: the source is never named or shown
  — not in voice, subtitles, on-screen text, the AV VIDEO column, or as a headline crop/masthead. Sourcing lives in
  notes.md only. (Supersedes "MINT'S EXAMPLE" / "In Mint's example" above; script_check fails it in the voice.)
- Budget: 3 risks + hook + kinetic montage + loop + CTA = ~102 words, 16 breaks → 46.5 s estimated (voice 44.3 s);
  "Tell me in the comments" → "Comment below" and "the moment you" → "when you" bought 1 s.

## 2026-10-30 · alphabet-q3-cash-burn v2 → v3 (editor: "opening shot is not interesting … don't have to explain scales … too much text along with subtitles")
- The AV VIDEO column is where the text bloat starts: v2's rows wrote glosses as burned-in lines ("Buybacks — using spare cash to buy its own shares back from the market", "the 100 biggest Nasdaq companies, sold by Indian fund houses", a 3-line FCF sum). Rule (T23/T25): in the VIDEO cell, on-screen text = a ≤ 4-word heading + one figure/tag, in quotes; the gloss goes in the VO line of the same row or into what the picture does. Count the words per row before handing over.
- Frame 0 written as an object doing something surprising, not a labelled diagram (T26): v2's "cash gauge falling through a zero line" → v3's Google cash machine SWALLOWING ₹ notes. Test: describe frame 0 without any on-screen word — if it still says the stake, keep it.
- Pick visuals that need no scale note (T24): show direction (pays out / swallows), let the figure carry size; where a share is shown, draw it to scale by construction (₹6 = 6 % of the ₹100 note's width).
- A first line as a question to their money fits the 8-word stake rule and still names the subject: "Is your Nasdaq fund paying for Google's AI?" — the CTA "Would you fund Google's AI?" then echoes it.
- A quote card over 6 words is cut to its two load words with ellipses ("…SHAREHOLDERS' MONEY…"); the full quote is the subtitle.
- Data: a US story written on the day re-pulls the close next morning; Nasdaq.com's index historical endpoint lags a day — use its quote/info endpoint (marketStatus Closed) as the exchange source.

## 2026-10-29 · alphabet-q3-cash-burn v1 (storyteller, Phase A, written to V10–V12 after the fed reel's rejection)
- V10 (one number, one place) in the script itself: the heroes (−$9.1 billion, −13.7%, ₹6 of every ₹100) are never
  spoken. Each VO line is a full sentence that means the number without saying it ("this quarter the hole got even
  deeper." · "investors dumped Alphabet" · "If you own a Nasdaq 100 fund from India"), so the caption reads as the
  hero's subtitle. A caption-empty alias `{|minus nine billion dollars}` does NOT work: the estimate put the raw braces
  into captions.json — the alias needs a non-empty left side.
- V11 written into the AV table: frame 0 (Google's cash gauge + an empty pipe to "YOUR NASDAQ 100 FUND?" + "WHO PAYS?")
  and the final frame (the same gauge and framing, the pipe lit with ₹ from the fund, "WHO PAYS? YOU DO.") are one
  device; the spoken loop runs "may be paying" → "you're one of those shareholders".
- V12: every term is glossed where it's first heard or seen (free cash flow in the same sentence; "since it listed
  in 2004"; "Alphabet, the company that owns Google"; quarter names as months on screen; buybacks on screen).
- Data on the day: the US close comes after 20:00 UTC — a same-day US story can't verify "the 13% held". Say nothing
  that depends on the close: the hero is the two-source intraday low, labelled as the low.
- Mechanics: prices.json `figures` entries are objects `{"value": <number>, "sources": [≥ 2], "display"}`;
  compile.py needs a number in `checks[].nse`, so for a non-NSE listing it carries the listing exchange's value
  (Nasdaq.com) with an `exchange` note. A hook of 16 real words fails (the tag counts) — 15 max. ~95 words +
  16 breaks ≈ 51 s estimated when the end beat holds a CTA.

## 2026-10-29 · fed-fomc-2027-schedule v1 (storyteller, Phase A — no editor verdict yet)
- Non-company story: the price beat became the viewer's own index (Nifty 50, 2026 YTD −12.2%, NSE = Yahoo on all
  12 points) next to the FPI outflow (over ₹3 lakh crore, NSDL via FPJ + Swarajya) — the Fed news is the evidence,
  the Indian money is the stake. Rupee (no NSE spot source) and Nifty IT (would trigger T13 + a 4th proof) left out.
- Mechanics learnt: script_check counts the `[hook]` tag as a word — keep the hook sentence ≤ 15 real words;
  prices.json `figures` values must be numbers (quotes go in a separate key); ~101 words + 16 breaks ≈ 47 s
  estimated, so ~95 words is the 45 s budget for full-sentence scripts.
- Head fake that worked on paper: "It sounds like paperwork, but Warsh calls it 'more than some administrative
  detail.'" — the source's own denial is the BUT; "He's right, because…" turns it to the viewer's money.

## 2026-10-29 · polymarket-india v5 → editor
- "So people use a VPN and turn their rupees into USDC." → editor: "So people are now using VPN and turning their
  wallet or capital into US dollars…" — present-continuous, said the way people talk, and jargon explained.
- Fixed: "So people are now using a VPN and turning their money into USDC, a crypto coin tied to the US dollar."
  (Kept USDC for accuracy — it's a dollar stablecoin, not dollars — and said what it is in plain words.)
- Rule: every jargon term (USDC, 69A, AGR, NII…) gets a plain-words gloss the first time it's spoken, or is cut.

## 2026-10-29 · polymarket-india v4 → v5 (T21 / law 7 applied)
- Hook now: "India banned Polymarket, but if you still bet on cricket there, your money's on its own." (16 words —
  subject, who, stake in one sentence; "on its own" is the open loop the last line closes).
- Every fragment rewritten as a full sentence: "Kalshi did." → "…unlike its rival Kalshi."; "So the rupees slip in by
  VPN, as USDC." → "So people use a VPN and turn their rupees into USDC."; "Now the good news." folded into the quote line
  ("The good news is, IT minister Ashwini Vaishnaw says…"); "That's where your money is." folded into Kharge's line.
  Lengths 16·14·9·11·15·16·11·7·4, 103 words, 44.7 s est.; only the CTA is ≤ 4 words.
- New lessons: (1) full sentences cost words — v4's 99 words ran 45 s with 15 sentences; v5 needs ~103 words in
  9 sentences, so the 1 May date beat had to go to stay ≤ 45 s; budget ~105 words when writing in full sentences.
  (2) A head fake survives the fragment ban by becoming the sentence's frame ("The good news is, <quote>") — keep
  it before the name so the framing is ours, not the minister's. (3) Fold a punch fragment into the end of the
  previous builder as an appositive ("…push players offshore, exactly where your money is.") instead of cutting it.

## 2026-10-29 · polymarket-india v4 → editor
- "Your cricket bet still goes through. That's the problem." → "How does the user get hooked with this line?" A riddle
  that hides the subject (Polymarket, the ban) doesn't hook a stranger.
- "So the rupees slip in by VPN, as USDC. Now the good news." → "I don't want this type of sentence framing
  consisting of short words … that's not how proper reels/YouTubers speak."
- Rules taken (T21, skill law 7): hook = subject + stake in one full sentence (6–16 words); full spoken sentences
  (average ≥ 8 words), at most one punch fragment per reel. The v2 skill's "jagged rhythm" had been read as "chop
  sentences" — rhythm comes from varying full sentences.

## 2026-10-29 · polymarket-india v3 → v4 (the six storytelling laws, T20)
- Editor: "the game is made on script and not on edit … tight Netflix-type script, else it's boring" — v3 failed the
  new checks: 0 but/so turns (a fact list linked by "and then"), 17 sentences all 3–8 words (drum machine), no LENS,
  no LAST LINE.
- v4: last line written first — "So India won't punish you for this bet. It won't protect you either." (loops into
  "Your cricket bet still goes through."); lens moved from the crackdown to the person who pays (the minister's
  "players are victims, won't be penalised" turned from reassurance into the risk via a "Now the good news." head fake);
  4 BUT + 3 THEREFORE links; lengths 6·3·7·18·5·2·9·4·9·10·5·8·5·8·4; 99 words, 44.9 s est.; cut "Banks can't
  process bets" and "Rival" to hold 3 proof beats.
- Rules it implies: (1) a quote that sounds like good news is the best head fake — let the BUT flip it; (2) a news
  timeline (law date · site dark · X withheld) belongs in ONE long builder sentence that crashes into a 2–5-word
  punch, never three short sentences in a row; (3) a pronoun in the CTA must not point at the last line's subject
  ("Would you keep money on it?" after "It won't protect you" = India) — name the noun.

## 2026-10-29 · polymarket-india v3 (first script by the reel-script skill)
- Hook kept (of 3): "Your cricket bet still goes through. That's the problem." — the viewer's money first, expectation flipped.
  Rejected: "India blocked Polymarket. Polymarket never blocked India." (sharp, but the viewer isn't in it → used as
  the re-hook) and "Betting on IPL over a VPN? Whose rules cover you?" (reads like an ad, says VPN in second one).
- Critic cut a fourth proof fact ("MeitY named Polymarket under Section 69A") — jargon in the middle is the swipe point;
  keep PROOF to ≤ 3 beats. Quotes must use the source's words: "players are victims, won't be penalised" (not "not
  criminals"); "players will go offshore" (not "ban it and…").
- Result: 43.1 s, ~95 words, CTA "Would you keep money on it? Comment yes or no." Awaiting the editor's verdict.

## 2026-10-29 · polymarket-india v1 — "the script is still off"
- v1 opened "Bet on cricket offshore? India shut another door." and ran as a list of facts (X withheld · site dark ·
  1 May ban · 69A · Kalshi did · VPN + USDC · which rule protects it?) — 64 words, 31.6 s, no CTA, no AV table.
- Editor: shared three script skills (YouTube script writer, Video Script Writing, AV video-script) — "not make AI
  slop", "only Insta Reels of 30–60 secs and TikTok-level concepts".
- Rules taken: the reel-script skill (T19) — brief with ANGLE/AUDIENCE/CTA, 3 hook options, story shape with open
  loops, AV table, 75–150 words / 30–60 s, banned slop list, self-score; script_check enforces the mechanics.

## 2026-10-22 · varmora-granito-q2 / crude-oil-sensex-nifty v1 → v2 (stakes)
- v1 openers were slide titles ("Varmora Granito's profit jumped 206% last quarter." / "Brent: $109 a barrel.").
- Editor: "Netflix not Discovery … not PPT presentations … stakes for the user in the first 2 seconds … a story or
  FOMO factor or advice factor … asking a question or making it a thriller." Example: "should you buy small caps now?"
- v2 openers: "Small caps just lost 9% in six weeks. Time to buy?" / "Own a Nifty fund? Down 5% since August."
- Rules taken: T15 + HOOKS.md (STAKE/QUESTION lines, ≤ 8-word first sentence, no "Company + number + verb").

## 2026-10-20 · bajaj-ireda-jfs-q2
- Editor: "saying it [the root/fruit metaphor] again and again explicitly made it look awkward … you have to make the
  visuals talking." Rule: T8 — never explain the visual metaphor.

## 2026-10-29 · alphabet-q3-cash-burn (critic loop 1)
- Critic: the burned-in answer "YOU DO." claimed more than the evidence (a 6% fund holding is exposure, not proof the
  fund pays). Rule: the on-screen payoff says no more than the spoken last line ("Shareholders. You're one.").
- Critic: a price hero with no benchmark can't tell "market day" from "stock day". Rule: every price beat ships with a
  two-source benchmark series in prices.json, on the same basis as the hero (low vs low, close vs close), unspoken.
- Critic: "independent tech analyst" was unsupported; he writes for InvestorPlace. Rule: a person's tag names the
  employer/outlet the sources give, and script, notes and screen say the same words.

## 2026-11-10 · Script lessons from ig-Dfc59rPsETD (editor routed it "script"; learning only, never copying)
- Promise + a NAMED method inside 5 s; repeat the name as a chapter anchor. For us: name the mechanism once ("the host-CPU deal") and keep it as the header the explainer returns to.
- One pivot word ("Instead," / "But") per ~25 s flips the common belief to the real mechanism — our "but it picked AMD" is that turn; never two turns in a 30 s reel.
- Weak-vs-strong pair with real numbers beats a definition (T20).
- A re-hook is a claim about the viewer's current habit, not another fact.
- CTA = one keyword + what they get, a gift not an ask; never a generic "follow".

## 2026-11-10 · Script lessons from ig-DevFnZxlCQO (learning only, never copying)
- A fixed spine (hook, lead, body, loop, body, loop, body, CTA) is a checklist, not a template: for a 30 s Indian-markets reel use hook, price fact, one mechanism, one loop, so-what, end, and vary the order per story.
- The lead's job is to carry the viewer past ~10 s: after the hook line, promise the specific thing they will know by the end (e.g. "what this does to your SIP"), not more context.
- Open loops are lines that end a block unresolved ("But the filing says something else..."); use at most two, and each must be paid off in the next block with a number.
- Value before ask: give the numbers first so the CTA lands on trust. Close on one keyword plus a named deliverable (e.g. "comment RESULTS for the Q2 cheat-sheet"), never a generic follow.
- Name the count up front ("3 numbers", "8 beats") so the viewer can see the finish line; then deliver exactly that count.
