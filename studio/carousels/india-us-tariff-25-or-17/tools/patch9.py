from pathlib import Path
T = Path(__file__).resolve().parent
M = T / "make_json.py"
m = M.read_text()
R = [
    ("one tag tied to each handle: up to 25% with no deal, 17% if India signs\"", "the two rates stamped in ink on the cloth and a flat customs label on the bag\""),
    ("printed on the bag and on its tags", "stamped in ink on the bag"),
    ('labels=["New Delhi · 30 November: talks begin", "up to 25%", "no deal", "17%", "if India signs"]', 'labels=["New Delhi · 30 November: talks begin", "Made in India", "Ship to: United States"]'),
    ('"s3": "set down on the quay, a tag on each handle: up to 25% with no deal, 17% if India signs"', '"s3": "set down on the quay, its two rates stamped in ink on the cloth, a flat customs label on the side"'),
    ('look="hang-tag-clothesline-queue", slot="wild", component="REHOOK 1", kind="data-art", motif="ticket", layout="diagonal"',
     'look="departure-board-no-deal-vs-deal", slot="wild", component="REHOOK 1", kind="data-art", motif="led-board", layout="split-vertical"'),
    ('art="two clotheslines of hang tags on cotton weave, one tag per country; India\'s coral tag is 4th with no deal and 1st with a deal"',
     'art="a departure board split hard into No deal | With a deal, five countries a row in split-flap cells; India\'s row is lit, 4th without a deal and 1st with one"'),
    ('labels=["No deal", "India is 4th of 5", "With a deal", "India is 1st of 5", "Bangladesh 18%", "Cambodia 18%", "China 20%", "India 25%", "India 17%", "Vietnam 35%"]',
     'labels=["No deal", "With a deal", "Bangladesh 18%", "Cambodia 18%", "China 20%", "India 25%", "Vietnam 35%", "India 17%"]'),
    ('source="claude:hang tags on a clothesline over the cover\'s cotton weave"', 'source="claude:split-flap departure board over the cover\'s cotton weave"'),
    ('look="clock-rail-prediction", slot="explainer", component="CLOSING", kind="sentence", motif="timeline", layout="timeline-rail"',
     'look="split-screen-deal-or-not", slot="explainer", component="CLOSING", kind="versus", motif="timeline", layout="split-horizontal"'),
    ('heading="The clock runs to 2 December.", openLine="", art="a dated rail on harbour water: 2 Dec, 5 Jan, 25 Jan, each a coral beacon"',
     'heading="Talks end 2 December.", openLine="", art="a split screen, Deal by 2 Dec above and No deal below, the dates 2 Dec, 5 Jan, 25 Jan as stops on the line between them"'),
    ('labels=["2 Dec The US team\'s talks end.", "5 Jan Comments on the proposal are due.", "25 Jan Hearings begin."]',
     'labels=["Deal by 2 Dec", "India pays 17% of the price.", "2 Dec", "talks end", "5 Jan", "comments due", "25 Jan", "hearings begin", "No deal", "India pays 25% of the price."]'),
    ('copy=["What decides it", "The clock runs to 2 December.", "2 Dec The US team\'s talks end.", "5 Jan Comments on the proposal are due.",\n               "25 Jan Hearings begin.", ',
     'copy=["What decides it", "Talks end 2 December.", "Deal by 2 Dec", "India pays 17% of the price.", "2 Dec", "talks end", "5 Jan", "comments due", "25 Jan", "hearings begin",\n               "No deal", "India pays 25% of the price.", '),
    ('"look": "made-in-india-tag-follow"', '"look": "made-in-india-label-follow"'),
    ("the cover's Made in India hang tag on a string above the follow line", "the cover's Made in India customs label, flat, with a barcode, above the follow line"),
    ('"source": "claude:hang tag + follow line"', '"source": "claude:flat customs label + follow line"'),
    ("the tags, the slip and the cards each set one rate against another", "the board, the slip and the split screen each set one rate against another"),
    ("the two lines of hang tags show where India stands", "the two-panel departure board shows where India stands"),
]
for a, b in R:
    assert a in m, a
    m = m.replace(a, b)
M.write_text(m)
