from pathlib import Path
D = Path(__file__).resolve().parents[1]
p = D / 'build/slides.html'
t = p.read_text()


def r(a, b):
    global t
    assert a in t, a
    t = t.replace(a, b)


# slide 2
r("Overnight money cost 5.76%, above the RBI's 5.75% emergency rate.", "Overnight money cost 5.76% interest a year, above the RBI's emergency rate of 5.75%.")
# slide 3: tag under hero, shift bodies
r('<div class="body" style="top:610px;width:620px">In October, the RBI raised the daily cash floor to 99%.</div>',
  '<div class="tag" style="left:72px;top:600px">of the daily cash requirement, as banks must keep it.</div>\n  <div class="body" style="top:660px;width:620px">In October, the RBI raised the daily cash floor to 99%.</div>')
r('top:752px;width:620px">It soaked up', 'top:802px;width:620px">It soaked up')
r('top:894px;width:620px">From 1 December, the floor is 90% again.', 'top:944px;width:620px">From 1 December, the floor is 90% again.')
# slide 4 list as sentences
r('</span>Dollar sales to steady the rupee', '</span>It sold dollars to steady the rupee.')
r('</span>Reverse-repo auctions (VRRR)', '</span>It ran reverse-repo auctions (VRRR).')
r('</span>Bond sales (OMOs)', '</span>It sold bonds (OMOs).')
r('</span>Sell-buy dollar swaps', '</span>It swapped dollars (sell-buy swaps).')
# slide 5
r('<div class="kicker">The hike before the hike</div>', '<div class="kicker">Cash got dearer first</div>')
r("That tops the RBI's 5.75% emergency rate and 5.50% repo rate.", "That tops the RBI's emergency rate (5.75% a year) and its repo rate (5.50%).")
r("NBFCs feel it first: they roll over short-term paper, not deposits.", "NBFCs feel it first, because they live on short-term paper.")
# slide 7
r('<div class="h" style="top:214px">Watch the cash,</div>', '<div class="h" style="top:214px">Cash leads,</div>')
r('<div class="h" style="top:316px">not just the rate.</div>', '<div class="h" style="top:316px">rates follow.</div>')
r('''  <div class="li" style="top:716px"><span class="dot"></span>1 Dec: daily floor back to 90%</div>
  <div class="li" style="top:786px"><span class="dot"></span>Jan–Mar: economists see a deficit</div>
  <div class="body" style="top:880px;width:864px">''', '''  <div class="body" style="top:716px;width:864px">On 1 December, the daily floor returns to 90% of the requirement.</div>
  <div class="body" style="top:870px;width:864px">''')
r('<div class="pill" style="top:1030px">', '<div class="pill" style="top:1010px">')
# depth: add a lit ground band to the dark slides
r("  2(svg, c, sh) {", "  2(svg, c, sh) {\n    el('rect', { x: 0, y: 900, width: 1080, height: 450, fill: lgrad(svg, 'bd2', [[sh[0], 0], [sh[0], .7]]) }, svg);")
r("  4(svg, c, sh) {", "  4(svg, c, sh) {\n    el('rect', { x: 0, y: 1000, width: 1080, height: 350, fill: lgrad(svg, 'bd4', [[sh[0], 0], [sh[0], .7]]) }, svg);")
r("  6(svg, c, sh) {", "  6(svg, c, sh) {\n    el('rect', { x: 0, y: 1000, width: 1080, height: 350, fill: lgrad(svg, 'bd6', [[sh[0], 0], [sh[0], .8]]) }, svg);")
p.write_text(t)

# notes.md rehooks → word for word
n = D / 'notes.md'
s = n.read_text()
import re
s = re.sub(r"REHOOK 1:.*", "REHOOK 1: Money got dearer before the RBI's 4 December decision.", s)
s = re.sub(r"REHOOK 2:.*", "REHOOK 2: So what is left for the RBI to pull on 4 December?", s)
n.write_text(s)

# poster headline to the 96 px ladder size, split over two lines
q = D.parents[1] / 'posters/evening-2026-11-27-cover/poster.html'
h = q.read_text()
h = h.replace('#l1,#l2{font-size:90px}', '#l1,#l2{font-size:96px}')
h = h.replace("Banks' <em>₹11 lakh crore</em></div>", "Banks' <em>₹11 lakh</em></div>")
h = h.replace('>cash cushion</div>', '><em>crore</em> cash cushion</div>')
q.write_text(h)
