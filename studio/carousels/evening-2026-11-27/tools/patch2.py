from pathlib import Path
D = Path(__file__).resolve().parents[1]
p = D / 'tools/make_json.py'
t = p.read_text()


def r(a, b):
    global t
    assert a in t, a
    t = t.replace(a, b)


r("Overnight money cost 5.76%, above the RBI's 5.75% emergency rate.", "Overnight money cost 5.76% interest a year, above the RBI's emergency rate of 5.75%.")
r('"99% to 90%", "In October', '"99% to 90%", "of the daily cash requirement, as banks must keep it.", "In October')
r('"Dollar sales to steady the rupee", "Reverse-repo auctions (VRRR)", "Bond sales (OMOs)", "Sell-buy dollar swaps"',
  '"It sold dollars to steady the rupee.", "It ran reverse-repo auctions (VRRR).", "It sold bonds (OMOs).", "It swapped dollars (sell-buy swaps)."')
r('["The hike before the hike", "Cash costs more before the hike."', '["Cash got dearer first", "Cash costs more before the hike."')
r("That tops the RBI's 5.75% emergency rate and 5.50% repo rate.", "That tops the RBI's emergency rate (5.75% a year) and its repo rate (5.50%).")
r("NBFCs feel it first: they roll over short-term paper, not deposits.", "NBFCs feel it first, because they live on short-term paper.")
r('"Watch the cash, not just the rate."', '"Cash leads, rates follow."')
r('"1 Dec: daily floor back to 90%", "Jan–Mar: economists see a deficit",', '"On 1 December, the daily floor returns to 90% of the requirement.",')
p.write_text(t)

s = D / 'build/slides.html'
h = s.read_text()
h = h.replace("[[sh[0], 0], [sh[0], .7]]) }, svg);\n    dust(svg, c.ink, 40, 3", "[[sh[0], 0], [sh[0], .9]]) }, svg);\n    dust(svg, c.ink, 40, 3")
h = h.replace("y: 900, width: 1080, height: 450, fill: lgrad(svg, 'bd2'", "y: 760, width: 1080, height: 590, fill: lgrad(svg, 'bd2'")
h = h.replace("y: 1000, width: 1080, height: 350, fill: lgrad(svg, 'bd4', [[sh[0], 0], [sh[0], .7]])", "y: 800, width: 1080, height: 550, fill: lgrad(svg, 'bd4', [[sh[0], 0], [sh[0], .9]])")
s.write_text(h)
q = D.parents[1] / 'posters/evening-2026-11-27-cover/poster.html'
x = q.read_text().replace('#l3{top:352px;', '#l3{top:362px;')
q.write_text(x)
