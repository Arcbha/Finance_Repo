from pathlib import Path

D = Path(__file__).resolve().parents[1]
h = (D / "build/slides.html").read_text()
h = h.replace('At 8% <span class="u"', 'At 8% per year <span class="u"')
h = h.replace('<div class="tag" style="margin-top:24px;width:520px" data-cite="25 bps = 0.25 percentage point; EMI = equated monthly instalment (glossary)">25 bps is 0.25 percentage point. An EMI is your monthly loan payment.</div>',
              '<div class="tag" style="margin-top:32px;width:520px" data-cite="25 bps = 0.25 percentage point; EMI = equated monthly instalment (glossary)">25 bps is 0.25 point. An EMI is your monthly payment.</div>')
h = h.replace('<div class="h" style="margin-top:32px" data-t="heading">The loan mix', '<div class="h" style="margin-top:40px" data-t="heading">The loan mix')
(D / "build/slides.html").write_text(h)
j = (D / "tools/write_json.py").read_text()
j = j.replace('"At 8% your EMI is ₹41,822.", "A 25 bps hike takes it to ₹42,603.", "A 50 bps hike takes it to ₹43,391.", "25 bps is 0.25 percentage point. An EMI is your monthly loan payment."',
              '"At 8% per year your EMI is ₹41,822.", "+25 bps ₹42,603.", "+50 bps ₹43,391.", "25 bps is 0.25 point. An EMI is your monthly payment."')
(D / "tools/write_json.py").write_text(j)
print("ok")
