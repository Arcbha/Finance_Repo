#!/usr/bin/env python3
import json
from pathlib import Path
p = Path(__file__).resolve().parents[1] / "carousel.json"
d = json.loads(p.read_text())
S = d["slides"]
S[1]["copy"] = ["Berkshire Hathaway's share price grew 19.9% per year.", "About 140 times more than the market gave.", "The S&P 500 grew 10.4% per year, dividends in."]
for i in (0, 1, 3, 5):
    S[i]["chromeInk"] = "dark"
B = "studio/carousels/midday-2026-12-02-2/build/"
S[1]["src"] = "studio/posters/midday-2026-12-02-2-s2/poster.jpg"
S[2]["src"] = "studio/posters/midday-2026-12-02-2-s3/poster.jpg"
S[0]["swipe"] = False
e = S[7]
e["clip"] = {"src": "studio/carousels/midday-2026-12-02-2/build/slide-8.png", "frame": 0, "y": 0.5}
e["art"] = "the cover's paint burst as a low mound at the foot of an ink-teal page"
e["artFact"] = ""
S[1]["labels"] = ["$1,000 put in at the end of 1964", "$55 million", "$392,000", "Per-share market value, 1964–2024"]
S[2]["labels"] = ["Who he was", "So how did he choose what to buy?"]
S[2]["copy"] = None
S[3]["_o"] = 1
S[2]["copy"] = ["Who he was", "He ran Berkshire Hathaway for 61 years.", "Took control in 1965. Handed the chief executive job to Greg Abel on 1 January 2026.", "He died on 1 December, aged 96.", "Follow The Rupee Magazine for the long game, in plain words."]
S[3]["copy"] = ["His rule for picking a business.", "It's far better to buy a wonderful company at a fair price than a fair company at a wonderful price."]
S[3]["labels"] = ["Quote 1 of 2 · 1989", "Warren Buffett, letter to Berkshire Hathaway shareholders, 1989"]
S[3]["medium"] = "editor-art"
S[4]["copy"] = ["He beat the market in only 40 of 60 years.", "…you only find out who is swimming naked when the tide goes out."]
S[4]["labels"] = ["The record was not smooth", "Years Berkshire Hathaway beat the S&P 500, 1965–2024: 40 lit, 20 bare"]
S[5]["copy"] = ["Same $1,000, two very different roads.", "On 28 August 2024 the whole company passed $1 trillion in market value, the first US company outside tech to do it."]
S[5]["labels"] = ["$1,000 put in at the end of 1964", "$55 million", "$392,000", "Berkshire Hathaway", "S&P 500, dividends in", "Smooth path at each yearly rate, 1964–2024"]
S[5]["medium"] = "editor-art"
S[6]["heading"] = "Be fearful when others are greedy, and be greedy only when others are fearful."
S[6]["copy"] = [S[6]["heading"], "Berkshire Hathaway held $369 billion in cash by end-2025. Buffett told most savers: buy a low-cost index fund; in India, a Nifty 50 one."]
S[6]["labels"] = ["What to take from him", "Not a buy or sell call."]
S[6]["body"] = S[6]["copy"][1]
d["status"] = "building"
p.write_text(json.dumps(d, indent=1, ensure_ascii=False))
