import json
p = 'studio/carousels/premarket-2026-12-02/carousel.json'
d = json.load(open(p))
B = 'studio/carousels/premarket-2026-12-02/build/slide-%d.png'
d["title"] = "Today's pre-market news: all you need to know."
d["status"] = "editor picked option c (wild), reframed as a plain pre-market roundup (editor 2026-12-02)"
d["fonts"] = {"head": "Big Shoulders Display", "body": "Satoshi"}
d["editorOverrides"] = {"note": "Editor 2026-12-02: use the WILD cover option (c); no link between Buffett's death and market moves, no celebratory tone, respectful; reframe the whole post as a plain 'Today's important pre-market news: all you need to know' roundup with Buffett as one factual item; cover and slides 1-3 carry the framing."}
S = d["slides"]
c = S[0]
c.update({"look": "led-news-board-with-one-portrait-panel", "medium": "photo", "motif": "screen",
          "source": "photo: Warren Buffett, 2015 (Commons), as one panel of an LED news board (dot pass, recipes/prep2.py); topic panels typeset as dots",
          "kicker": "2 December · Open", "title": "Today's pre-market news: all you need to know.", "sub": "",
          "cite": "notes.md row 1 (Buffett died 1 Dec aged 96: Mint + ET)"})
def slide(i, **kw):
    s = S[i - 1]
    s.clear(); s.update(kw)
slide(2, type="clip", src=B % 2, frame=0, y=0.5, palette={"ground": "#1B1840", "accent": "#A99BFF"}, look="led-band-four-numbers",
      slot="data", component="LOCK-IN", layout="split-vertical", medium="photo", motif="screen",
      source="LED dot band typeset 'The numbers · before 9:15'; four figures in the board's condensed type",
      art="an LED dot band across the top (the board's header) over four numbers", artFact="FPI inflow > $16bn in November, a record; rupee 92.50; Nifty 25,893 (-0.98%); GDP 7.9%",
      chromeInk="light",
      copy=["Today's pre-market news", "Four numbers before the open.", "$16BN+", "foreign money into Indian shares in November, a record.", "₹92.50", "for one US dollar at Tuesday's close.", "−0.98%", "Nifty 50 on Tuesday, to 25,893.", "7.9%", "India's growth, July–September."],
      cite="notes.md rows 13 (FPI >$16bn record: ET + ET/Reuters $16.5bn), 7 (rupee 92.50: Mint + ET), 3 (Nifty 25,893.25 -0.98%: Mint; Yahoo ^NSEI), 12 (GDP 7.9%: ET + Mint)")
slide(3, type="clip", src=B % 3, frame=0, y=0.5, palette={"ground": "#1B1840", "accent": "#A99BFF"}, look="wall-street-close-and-one-news-item-with-led-portrait",
      slot="signature-follow", component="BODY 1", layout="stack-top-left", medium="photo", motif="figure",
      source="photo: Warren Buffett (Commons, 2010) as an LED dot portrait, the cover board's panel again, in a new pose",
      art="the cover's LED portrait returns, smiling and turned, beside a plain factual line", artFact="Buffett died 1 Dec aged 96; Berkshire confirmed; stepped down as CEO end-2025",
      coverEcho={"element": "the LED-dot portrait panel of Warren Buffett", "cover": "front-facing, serious, one panel of the topic board", "s3": "head turned, smiling, a small panel beside a plain factual line", "context": "the same portrait panel returns as the day's one respectful news item, with no market figure tied to it"},
      textOn="scrim", follow="own", chromeInk="light",
      followCarrier="a quiet lavender tag line at the foot", followStyle="lavender-tag-line",
      followLine="Follow The Rupee Magazine for the news before the open.",
      copy=["Overnight, Wall Street", "US stocks closed higher.", "+0.8%", "S&P 500, to 7,404.20. Its first three-day winning run since late October.", "+1.3%", "Nasdaq, to 24,800.05.", "Also in the news", "Warren Buffett has died, aged 96. Berkshire Hathaway confirmed it on Tuesday. He stepped down as its chief executive at the end of 2025.", "Follow The Rupee Magazine for the news before the open."],
      cite="notes.md rows 6 (US close: Mint; Yahoo ^GSPC 7,404.20, ^IXIC 24,800.05), 1 (Buffett: Mint + ET)")
slide(4, type="clip", src=B % 4, frame=0, y=0.5, palette={"ground": "#E7E5F1", "accent": "#5B3DF5"}, look="two-led-numerals-on-fog",
      slot="proof", component="REHOOK 1", layout="numeral-bleed", medium="photo", motif="numeral", source="LED dot numerals, ink dots on fog",
      art="two giant dot-matrix numerals, 0.25 and 0.50", artFact="most economists expect 0.25; SBI, Deutsche Bank, JPMorgan, State Street, Nomura see 0.50", chromeInk="dark",
      copy=["India, Friday 4 December", "The RBI decides on Friday.", "Most economists in a Reuters poll expect a 0.25-point rise in the repo rate.", "SBI, Deutsche Bank, JPMorgan, State Street and Nomura see 0.50.", "Repo rate: what the RBI charges banks to borrow."],
      cite="notes.md row 10 (RBI Friday 4 Dec; Reuters poll 25bp; SBI, Deutsche, JPM, State Street, Nomura 50bp: ET + Mint)")
slide(5, type="clip", src=B % 5, frame=0, y=0.5, palette={"ground": "#1B1840", "accent": "#3DDBAA"}, look="led-rupee-numeral-wall", wild=True,
      slot="wild", component="BODY 2", layout="full-bleed-caption", medium="photo", motif="numeral", source="LED dot numeral 92.50, jade caption",
      art="the rupee's close as a giant LED numeral", artFact="the RBI asked state oil firms to source half their dollars from the market or banks", chromeInk="light",
      copy=["Oil and the rupee", "The RBI told state oil firms to buy half their dollars in the market.", "₹ per US dollar, Tuesday's close.", "More buyers of dollars means more pressure on the rupee. Indian Oil Corporation, Bharat Petroleum and Hindustan Petroleum buy the most."],
      cite="notes.md rows 8 (RBI oil-PSU dollar order: Mint + ET), 7 (rupee 92.50: Mint + ET)")
slide(6, type="clip", src=B % 6, frame=0, y=0.5, palette={"ground": "#E7E5F1", "accent": "#0F9D78"}, look="two-led-name-tiles-on-fog",
      slot="explainer", component="BODY 3", layout="cards-grid", medium="photo", motif="table", source="LED dot name tiles, ink on fog",
      art="two company name tiles in dots, each with one plain sentence", artFact="Tata Steel scrapped its sale to APL Apollo; Lenskart block deal reported", chromeInk="dark",
      copy=["Stocks in focus", "Two names for the open.", "Scrapped its deal to sell its tubes and colour-coated business to APL Apollo Tubes. APL Apollo has fallen 25% since 22 November.", "A SoftBank affiliate may sell about 1.5% in a block deal, a TV channel reported. It is a report, not a confirmed trade."],
      cite="notes.md rows 14 (Tata Steel/APL Apollo: company announcement, Mint x2), 15 (Lenskart reported, no price shown: Yahoo close did not match the report)")
slide(7, type="clip", src=B % 7, frame=0, y=0.5, palette={"ground": "#1B1840", "accent": "#A99BFF"}, look="week-rail-with-led-fri",
      slot="explainer", component="CLOSING", layout="timeline-rail", medium="photo", motif="timeline", source="rail of two dates; LED dot 'FRI'",
      art="a rail from Wednesday's open to Friday's RBI decision, FRI in dots", artFact="Wednesday 9:15 open; Friday 4 Dec RBI decision", chromeInk="light",
      copy=["What to watch", "The week, step by step.", "Wednesday, 9:15", "The market opens. GIFT Nifty pointed lower at 06:32.", "Friday, 4 December", "The RBI's rate decision. The poll's call is a 0.25-point rise; some expect 0.50."],
      cite="notes.md rows 4 (GIFT Nifty discount at 06:32 IST: Mint), 10 (RBI Friday 4 Dec: ET + Mint)")
e = S[7]
e.update({"look": "led-wordmark-on-violet", "medium": "photo", "motif": "type", "art": "The Rupee Magazine in LED dots on violet, carrying the follow line",
          "line": "Everything that matters before the open.", "cta": "Follow The Rupee Magazine for tomorrow's pre-market news.",
          "palette": {"ground": "#5B3DF5", "accent": "#F1EFFA"}, "clip": {"src": B % 8, "frame": 0, "y": 0.5},
          "copy": ["Everything that matters before the open.", "Follow The Rupee Magazine for tomorrow's pre-market news."], "source": "follow:own"})
d["caption"] = ("Today's pre-market news: all you need to know.\n\nThe Nifty 50 closed 0.98% lower at 25,893 on Tuesday. The rupee ended at 92.50 per dollar. "
                "Foreign funds put a record of over $16 billion into Indian shares in November, and India grew 7.9% in July–September.\n\n"
                "On Wall Street the S&P 500 rose 0.8% to 7,404.20 and the Nasdaq 1.3%. Warren Buffett has died, aged 96; Berkshire Hathaway confirmed it.\n\n"
                "Friday brings the RBI's rate decision: most economists in a Reuters poll expect a 0.25-point rise, some 0.50. "
                "Photo: Warren Buffett, Wikimedia Commons. Follow The Rupee Magazine. Not investment advice.")
T = "Pre-market news: all you need to know."
d["title"] = T
S[0]["title"] = T
d["caption"] = d["caption"].replace("Today's pre-market news: all you need to know.", T)
S[1]["copy"][2] = "$16bn+"
S[2]["copy"] = ["Overnight", "US stocks closed higher.", "+0.8%", "S&P 500, to 7,404.20. A three-day winning run.", "+1.3%", "Nasdaq, to 24,800.05.", "Also in the news", "Warren Buffett has died, aged 96. Berkshire Hathaway confirmed it.", "Follow The Rupee Magazine for the news before the open."]
S[3]["copy"] = ["India, Friday 4 December", "The RBI decides on Friday.", "Most economists polled expect the RBI to raise the repo rate (what it charges banks to borrow) by 0.25 points.", "SBI, Deutsche Bank, JPMorgan, State Street and Nomura see 0.50."]
S[4]["copy"] = ["Oil and the rupee", "Oil firms told to buy dollars in the market.", "₹ per US dollar, Tuesday's close.", "More buyers of dollars means more pressure on the rupee.", "The RBI asked state oil firms to source half their dollars from the market or banks."]
S[5]["copy"] = ["Stocks in focus", "Two names for the open.", "On 1 December, Tata Steel scrapped the sale of its tubes business to Apollo Tubes. Apollo's shares have fallen 25% since 22 November.", "A SoftBank affiliate may sell 1.5% of Lenskart's shares in a block deal, a television channel reported. Not confirmed."]
S[6]["copy"] = ["What to watch", "The week, step by step.", "Wednesday, 9:15", "The market opens. An early signal, Nifty futures traded in Gift City, pointed lower at 06:32.", "Friday, 4 December", "The RBI's rate decision. The poll's call is a 0.25-point rise; some expect 0.50."]
S[0]["palette"] = {"ground": "#1B1840", "accent": "#A99BFF"}
S[5]["palette"] = {"ground": "#E7E5F1", "accent": "#0B6B4F"}
IND = {"wm": "#F1EFFA", "brand": "#A99BFF", "swipe": "#A99BFF"}
FOG = {"wm": "#1A1638", "brand": "#5B3DF5", "swipe": "#1A1638"}
VIO = {"wm": "#F1EFFA", "brand": "#F1EFFA", "swipe": "#F1EFFA"}
for i, cc in enumerate([IND, IND, IND, FOG, IND, FOG, IND, VIO]):
    S[i]["chromeColors"] = cc
S[2]["art"] = "the cover's LED portrait returns as a full-width LED strip: his eyes and brow in dots, a new crop, smiling photo"
S[2]["look"] = "wall-street-close-and-led-eye-strip"
S[6]["look"] = "two-dated-led-tiles"; S[6]["art"] = "two LED tiles, WED 9:15 and FRI 4 DEC, each with one plain line"
json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False)
print('ok')
