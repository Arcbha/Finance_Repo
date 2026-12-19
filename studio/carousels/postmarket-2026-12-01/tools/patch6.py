from pathlib import Path
D = Path(__file__).resolve().parents[1]
w = D / "tools/write_json.py"
t = w.read_text()


def r2(a, b):
    global t
    assert a in t, a[:70]
    t = t.replace(a, b)


i = t.index('copy=["Why it fell"')
k = t.index('cite="notes.md rows 5', i)
t = t[:i] + ('copy=["Why it fell", "Analysts saw profit booking.",\n'
             '               "Analysts read it as profit booking, selling to bank gains, after November\'s rise: the Sensex gained 14.18% of its value, the Nifty 13.43%. The RBI decides on 4 December.",\n'
             '               "Follow The Rupee Magazine for the moves behind the month."],\n         ') + t[k:]
r2('cite="notes.md rows 5 (Sensex +14.18%, Nifty +13.43% in November), 8 (RBI 4 Dec), 9 (Fed 9 Dec)"', 'cite="notes.md rows 5 (Sensex +14.18%, Nifty +13.43% in November), 8 (RBI 4 Dec)"')
r2('followCarrier="a ticket stub with notched ends outlined in teal, holding the follow line"', 'followCarrier="a light ticket stub with notched ends, ink type, holding the follow line"')
i = t.index('copy=["Tata group"')
k = t.index('cite="notes.md row 11', i)
t = t[:i] + ('copy=["Tata group", "Tata stocks pop on a listing push.", "+9.30%",\n'
             '               "Tata Sons, the group\'s holding company, is moving towards listing.",\n'
             '               "That lifted Tata Investment Corporation, which holds group shares, and Tata Chemicals."],\n         ') + t[k:]
r2('cite="notes.md row 11 (Tata Investment +9.30% ₹649.65, Tata Chemicals +3.95% ₹696.85; about $834 million added across Tata group stocks)"',
   'cite="notes.md row 11 (Tata Investment +9.30% ₹649.65, Tata Chemicals +3.95% ₹696.85; Tata Sons listing push)"')
r2('art="a split-flap departure board of six sector rows, each with a mulberry bar sized to its fall"', 'art="a heat-grid of six hatched-edged sector tiles, each shaded mulberry by the size of its fall"')
r2('look="split-flap-sector-board"', 'look="sector-heat-tiles"')
r2('layout="stack-top-left", medium="chart", motif="board"', 'layout="stack-top-left", medium="chart", motif="grid"')
r2('"art": "a staircase of lit mulberry bars climbing to a dashed last step on an indigo ground"', '"art": "an empty hatched road with one skid mark running to a single dashed outline step, the RBI day, height unknown"')
r2('"look": "bar-staircase-follow"', '"look": "empty-road-dashed-step"')
r2('"medium": "type", "motif": "type",', '"medium": "type", "motif": "route",')
r2(", and the Fed meets on 9 December", "")
r2("Holders cashed in after November added", "Analysts read it as profit booking after November added")
w.write_text(t)

n = D / "notes.md"
x = n.read_text()
x = x.replace("REHOOK 2: About $834 million was added across the group's stocks", "REHOOK 2: That lifted Tata Investment Corporation, which holds group shares, and Tata Chemicals")
x = x.replace("BODY 1 — insight: holders cashed in before a rate-decision week.", "BODY 1 — insight: analysts read the fall as profit booking before a rate-decision week.")
n.write_text(x)
