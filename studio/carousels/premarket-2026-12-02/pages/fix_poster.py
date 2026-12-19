import json
p = 'studio/posters/premarket-2026-12-02-cover/poster.json'
d = json.load(open(p))
ct = d['coverTest']
d['title'] = "Today's pre-market news: all you need to know."
ct.update({
    "claim": "Today's pre-market news: all you need to know.", "tension": "need",
    "focal": "an LED news board: Warren Buffett's portrait as one panel beside the day's topics (RBI Friday, the rupee, the Nifty open, foreign flows, stocks)",
    "oneThing": "the morning's news before the 9:15 open, in one board; Buffett's death is one item among them, with no link to any market move",
    "gap": "What are the five things on the board, and which one matters most for the open?",
    "typePx": 150, "contrast": 14.2, "score": 5,
    "style": "a stadium/exchange LED wall: one lit dot per cell, panels of news topics, a real photograph turned into dots",
    "mode": "reimagine", "artMedium": "photo", "artIsDrawing": False, "base": "assets/led-board.png",
    "upscale": "no upscale needed: the dot wall is generated at 1080x792 from a 640x860 crop of a public Commons photograph (recipes/prep2.py)",
    "language": {"medium": "photo", "kept": "a real photograph of Warren Buffett, tone-mapped to dots, unretouched",
                 "fresh": "turned into one panel of an LED news board with typeset topic panels; no drawing"},
    "route": "mix",
    "routeWhy": "literal board of the day's topics (the news itself) with one real portrait as one item; the LED wall is the metaphor for a pre-market board",
})
ct["story"] = {
    "news": "Pre-market 2 December: the RBI's rate decision on Friday, the rupee, the Nifty's open, foreign flows, stocks in focus, and the death of Warren Buffett aged 96 as one item",
    "shows": "an LED news board of the day's topics with Buffett's portrait as one panel, captioned respectfully", "mode": "mix",
    "why": "the editor asked for a plain pre-market roundup with Buffett as one respectful item, not a link between his death and the market"}
ct["world"] = {"place": "an exchange's LED news board before the open", "number": "one board, five topics",
               "props": "panels of dots: a portrait and five topic labels", "headline": "Today's pre-market news: all you need to know."}
d["facts"] = [{"text": "Warren Buffett, 1930–2026",
               "cite": "Warren Buffett died Tuesday 1 Dec 2026 aged 96, Berkshire Hathaway confirmed — Mint (pm-lead-0) + ET (pm-lead-1); born 1930 (Berkshire biography)"}]
ct.pop("facts", None)
d["concepts"] = [c for c in d["concepts"] if c["id"] == "c"]
d["newMove"] = "photo-as-one-panel-of-an-led-news-board"
d["moves"] = ["photo-as-one-panel-of-an-led-news-board", "dot-matrix-topic-labels", "wall-pushes-in-loop"]
d["fonts"] = {"display": "Big Shoulders Display 800 caps", "body": "Satoshi 700 (date label, caption)"}
d["credits"] = [x for x in d["credits"] if "Option c: Warren Buffett, 2015" in x]
json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False)
print("ok")
