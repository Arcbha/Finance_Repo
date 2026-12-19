#!/usr/bin/env python3
import json
from pathlib import Path
p = Path(__file__).resolve().parents[1] / "carousel.json"
d = json.loads(p.read_text())
S = d["slides"]
S[2].pop("_o", None)
S[3].pop("_o", None)
S[2]["labels"] = ["Who he was", "So how did he choose what to buy?"]
S[2]["copy"] = ["Who he was", "He ran Berkshire Hathaway for 61 years.", "Took control in 1965. Handed the chief executive job to his successor, Greg Abel, on 1 January 2026.", "He died on 1 December, aged 96.", "So how did he choose what to buy?", "Follow The Rupee Magazine for the long game, in plain words."]
S[3]["copy"] = ["His rule for picking a business.", "It's far better to buy a wonderful company at a fair price than a fair company at a wonderful price.", "In 20 of those 60 years, he lagged the market."]
S[3]["labels"] = ["Quote 1 of 2 · 1989", "Warren Buffett, letter to Berkshire Hathaway shareholders, 1989", "In 20 of those 60 years, he lagged the market."]
S[3]["openLine"] = "In 20 of those 60 years, he lagged the market."
S[3]["pays"] = "slide 3's question: how he chose what to buy, in his own words"
S[4]["pays"] = "slide 4's line: the 40 of 60 count"
S[4]["copy"] = ["He beat the market in only 40 of 60 years.", "A few huge years made the $55 million.", "…you only find out who is swimming naked when the tide goes out."]
S[4]["labels"] = ["The record was not smooth", "Years Berkshire Hathaway beat the main US stock index, 1965–2024: 40 painted, 20 bare"]
S[4]["medium"] = "editor-art"
p.write_text(json.dumps(d, indent=1, ensure_ascii=False))
