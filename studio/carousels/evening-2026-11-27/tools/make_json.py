import json
from pathlib import Path
D = Path(__file__).resolve().parents[1]
P = json.load(open(D.parents[1] / 'posters/evening-2026-11-27-cover/poster.json'))
C = json.load(open(D / 'color.json'))


def pal(n):
    return C['slides'][str(n)]['palette']


def clip(n, look, slot, comp, src, copy, cite, chrome, **kw):
    d = {"type": "clip", "look": look, "slot": slot, "component": comp, "source": src,
         "src": f"studio/carousels/evening-2026-11-27/build/slide-{n}.png", "frame": 0, "y": 0.5, "chromeInk": chrome}
    d.update(kw)
    d["copy"] = copy
    d["cite"] = cite
    d["palette"] = pal(n)
    return d


nm = P.get('newMove')
cover = {"type": "cover", "poster": "evening-2026-11-27-cover",
         "look": nm if isinstance(nm, str) else "stranded-boat-under-ghost-waterline",
         "slot": "signature", "component": "HOOK", "kicker": "",
         "title": "Banks' ₹11 lakh crore cash cushion is gone.", "sub": "",
         "palette": {"ground": C['base'], "accent": C['accent']},
         "coverTest": P['coverTest'], "source": "own:code-built drained reservoir (route own)", "copy": []}
S = [cover,
     clip(2, "night-water-gauge", "data", "LOCK-IN", "data:gauge fallen below zero",
          ["The shortfall, 26 November", "Banks ran short of cash.", "₹47,641", "crore short in the banking system, RBI data shows.",
           "Overnight money cost 5.76% interest a year, above the RBI's emergency rate of 5.75%.", "Banks now borrow from the RBI every day to square their books."],
          "notes.md rows 11 (deficit ₹47,641 crore, RBI), 12 (call money 5.76% vs MSF 5.75%, RBI)", "light"),
     clip(3, "clay-sluice-gate", "signature-follow", "BODY 1", "claude:code-drawn clay sluice gate on a dam wall",
          ["The U-turn", "A rule built for a flood.", "99% to 90% of the cash banks must hold, every day.", "In October, the RBI raised the daily floor to 99% of the requirement.",
           "It soaked up a $133 billion flood of dollar deposits.", "From 1 December, the floor is 90% of the requirement again.",
           "Follow Rupee Mechanics for policy moves, explained in rupees."],
          "notes.md rows 1 (floor 99% to 90% from 1 Dec), 2 (99% in October), 5-6 (FCNR-B, about $133 bn)", "dark",
          art="a clay sluice gate on a dam wall, the gate lifted back, with a dotted line where the water stood, behind the text",
          textOn="scrim", follow="macro-in-rupees", followArrow="up-left", followArrowTip=[0.383, 0.061], followStyle="starline",
          followForm="dotted star-trail climbing from the sign-off to a four-point star at the top"),
     clip(4, "night-vessel-drain", "explainer", "REHOOK 1", "data:vessel level dropping through four marks",
          ["Where the cash went", "The flood drained four ways.", "4", "RBI tools that pulled the surplus out.",
           "It sold dollars to steady the rupee.", "It ran reverse-repo auctions (VRRR).", "It sold bonds (OMOs).", "It swapped dollars (sell-buy swaps).",
           "Money got dearer before the RBI's 4 December decision."],
          "notes.md rows 15 (dollar sales, VRRR, OMOs, sell-buy swaps), 22 (RBI 4 Dec)", "light"),
     clip(5, "rate-ladder-overshoot", "wild", "BODY 2", "claude:a rate ladder with the overnight marker above the emergency rate",
          ["Cash got dearer first", "Cash costs more before the hike.", "5.76%", "Overnight money cost this on 26 November, RBI data shows.",
           "That is above the repo rate of 5.50% and the emergency rate of 5.75%.", "NBFCs feel it first, because they live on short-term paper.",
           "repo", "emergency rate", "overnight money"],
          "notes.md rows 12 (call money 5.76%, MSF 5.75%), 13 (repo 5.50%), explainer: NBFCs roll short-term paper", "dark", wild=True),
     clip(6, "earth-surplus-to-deficit", "proof", "REHOOK 2", "data:surplus bar and deficit bars around a zero line",
          ["The swing", "From flood to shortfall.", "₹1.7 lakh crore", "The RBI lent this much in three repo auctions.",
           "A surplus of about ₹11 lakh crore in September became a deficit by 21 Nov, the first in five months.",
           "So what is left for the RBI to pull on 4 December?", "September", "21 Nov", "26 Nov"],
          "notes.md rows 14 (about ₹1.7 lakh crore, three auctions), 8 (surplus about ₹11 lakh crore, September), 9-10 (deficit 21 Nov, first in five months)", "light"),
     clip(7, "bone-calendar-ring", "explainer", "CLOSING", "claude:calendar page with the 4 ringed",
          ["What to watch", "Cash leads, rates follow.", "4 Dec", "RBI decision: watch its liquidity stance.",
           "On 1 December, the daily floor returns to 90% of the requirement.",
           "The RBI sets the rate. The cash shortage sets the price of money first.",
           "Save this. After 4 Dec, is overnight money above the emergency rate of 5.75%?"],
          "notes.md rows 1 (1 Dec), 22 (4 Dec), 21 (deficit Jan-Mar expected), 12 (5.75%)", "dark",
          cta="Save this. After 4 Dec, is overnight money above the emergency rate of 5.75%?"),
     {"type": "end", "look": "ultramarine-refill-follow", "slot": "follow", "component": "CTA", "source": "follow:updates-caught-up",
      "follow": "updates-caught-up", "line": "Missed today's market? A few slides, and you're caught up.",
      "cta": "Follow Rupee Mechanics for daily capital market updates.",
      "clip": {"src": "studio/carousels/evening-2026-11-27/build/slide-8.png", "frame": 0, "y": 0.5},
      "copy": ["Missed today's market? A few slides, and you're caught up.", "Follow Rupee Mechanics for daily capital market updates."],
      "chromeInk": "light", "palette": pal(8)}]
cap = """The banking system ran out of spare cash.

Banks held a surplus of about ₹11 lakh crore in September. By 26 November the system was ₹47,641 crore short, RBI data shows. Overnight money cost 5.76% interest a year, above the RBI's emergency rate of 5.75%.

On Friday the RBI eased its daily cash reserve rule: banks must now keep at least 90% of their requirement each day from 1 December, down from 99%. The CRR itself stays at 3% of deposits. The cash drained through dollar sales, reverse-repo auctions, bond sales and swaps, and the RBI has lent about ₹1.7 lakh crore in three repo auctions.

Why it matters: short-term borrowing got dearer before the RBI's 4 December decision, and NBFCs feel it first because they roll over short-term paper. Economists expect the deficit to last into January to March.

Save this and check one number after 4 December: is overnight money above the emergency rate of 5.75%? Follow Rupee Mechanics for daily capital market updates.

Every figure checked on two sources. Not investment advice. We explain; you decide."""
J = {"story": "evening-2026-11-27", "title": "India's banking cash just ran dry", "theme": "paper",
     "facts": "studio/carousels/evening-2026-11-27/notes.md (every on-screen figure on two sources; row numbers in each cite)",
     "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": 3, "REHOOK 1": 4, "BODY 2": 5, "REHOOK 2": 6, "CLOSING": 7, "CTA": 7},
     "fonts": {"head": "Clash Display", "body": "Satoshi"}, "supersample": 2,
     "acronyms": ["CTA", "CRR", "RBI", "NBFC", "NBFCs", "VRRR", "OMOs", "FCNR", "MSF", "US", "NSE"], "slides": S, "caption": cap}
json.dump(J, open(D / 'carousel.json', 'w'), indent=1, ensure_ascii=False)
