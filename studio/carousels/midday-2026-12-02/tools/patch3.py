"""Round 2: freshness (break the top-left headline stack on 5/6/7) + desk-editor (explain bps/EMI, wording of the loan-mix pair, no causal read on slide 6, 'Within 3 months')."""
from pathlib import Path

D = Path(__file__).resolve().parents[1]
h = (D / "build/slides.html").read_text()
ROOM = "/studio/posters/midday-2026-12-02-cover/assets/room-cut.png"
GRAIN = "/studio/posters/midday-2026-12-02-cover/assets/grain.png"

# ---- slide 2: bps / EMI explained, "At 8%" not "Now"
for a, b in (('Now <span class="u" style="font-size:44px;font-weight:600">₹41,822</span>', 'At 8% <span class="u" style="font-size:44px;font-weight:600">₹41,822</span>'),):
    assert a in h
    h = h.replace(a, b)
a = '''+50 bps <span class="u" style="font-size:44px;font-weight:600;color:#C8156A">₹43,391</span></div>'''
assert a in h
h = h.replace(a, a + '''
    <div class="tag" style="margin-top:24px;width:520px" data-cite="25 bps = 0.25 percentage point; EMI = equated monthly instalment (glossary)">25 bps is 0.25 percentage point. An EMI is your monthly loan payment.</div>''', 1)

s5 = f'''<section id="s5" class="dk">
  <div class="col">
    <div class="k">Same hike, different bank</div>
    <div class="tag" style="margin-top:32px" data-cite="ICICI Bank Q4 FY25 disclosure, Mar 2025 + investor presentation (notes.md row 11)">ICICI Bank Limited, March 2025</div>
    <div class="hero" style="font-size:150px;line-height:.9;color:#FF6FAE;margin-top:28px" data-t="figure" data-hero data-cite="ICICI Bank Q4 FY25 disclosure, Mar 2025: 53% of loans repo or other external benchmark (notes.md row 11)">53%</div>
    <div class="track" style="margin-top:16px"><div class="fill" style="width:496px"><img src="{ROOM}" style="width:1527px;left:-690px;top:-880px" alt=""></div></div>
    <div class="tag" style="margin-top:24px" data-cite="SBI chairman, Feb 2025 (Business Standard) + SBI disclosure (notes.md row 11)">State Bank of India, February 2025</div>
    <div class="u" style="font-weight:800;font-size:96px;line-height:1;color:#4FD3C8;margin-top:28px" data-t="figure" data-cite="SBI chairman, Feb 2025: 28% of loans repo-linked (notes.md row 11)">28%</div>
    <div class="track" style="margin-top:16px"><div class="fill" style="width:262px"><img src="{ROOM}" style="width:1527px;left:-1010px;top:-440px" alt=""></div></div>
    <div class="b" style="margin-top:24px" data-cite="notes.md rows 10-11: the two counts are dated 2025 and defined by each bank">Each bank counts repo-linked loans its own way. More of them means a hike reaches its income sooner.</div>
    <div class="h" style="margin-top:32px" data-t="heading">The loan mix sets the <span style="color:#FF6FAE">speed.</span></div>
  </div>
  <img class="grain" src="{GRAIN}" alt="" data-lowres-ok>
</section>

<section id="s6" class="lt">
  <div class="col">
    <div class="k">30 November to 1 December closes</div>
    <div class="tag" style="margin-top:32px" data-cite="NSE + Yahoo ICICIBANK -2.32% (row 15)">ICICI Bank Limited's share fell 2.32%.</div>
    <div class="bar" style="width:348px;height:58px;border-radius:12px"><img src="{ROOM}" style="width:1527px;left:-760px;top:-1290px" alt=""></div>
    <div class="tag" style="margin-top:28px" data-cite="NSE + Yahoo LICHSGFIN +2.99% (row 15)">LIC Housing Finance Limited's share rose 2.99%.</div>
    <div class="bar" style="width:448px;height:58px;border-radius:12px"><img src="{ROOM}" style="width:1527px;left:-60px;top:-560px" alt=""></div>
    <div class="hero" style="font-size:140px;line-height:.9;color:#C8156A;margin-top:32px" data-t="figure" data-hero data-cite="NSE bhavcopy + Yahoo Finance: SBIN 1,164.50 to 1,135.70, -2.47% (notes.md row 15)">−2.47%</div>
    <div class="tag" style="margin-top:12px" data-cite="NSE + Yahoo SBIN (notes.md row 15)">State Bank of India's share fell.</div>
    <div class="h" style="margin-top:32px" data-t="heading">Lenders' shares moved before Friday's <span style="color:#C8156A">decision.</span></div>
  </div>
  <img class="grain" src="{GRAIN}" alt="" data-lowres-ok>
</section>

<section id="s7" class="dk">
  <div class="crop" style="left:690px;top:140px;width:318px;height:500px;border-radius:30px;box-shadow:0 30px 40px rgba(0,0,0,0.35)">
    <img src="{ROOM}" style="width:1527px;left:-1040px;top:-340px" alt="">
  </div>
  <div class="col">
    <div class="k">What to watch next</div>
    <div style="position:relative;margin-top:28px;height:540px;width:600px">
      <div class="abs" style="left:8px;top:10px;width:4px;height:480px;background:rgba(79,211,200,0.45)"></div>
      <div class="dot" style="top:6px"></div>
      <div class="abs tag" style="left:40px;top:0;color:#4FD3C8" data-cite="ET MPC article 2 Dec 2026: decision Friday 4 Dec">Fri 4 Dec</div>
      <div class="abs b" style="left:40px;top:62px;width:540px">The number and the stance.</div>
      <div class="dot" style="top:176px"></div>
      <div class="abs tag" style="left:40px;top:170px;color:#4FD3C8" data-cite="RBI external-benchmark lending circular 2019: reset at least every 3 months (notes.md row 10)">Within 3 months</div>
      <div class="abs b" style="left:40px;top:232px;width:540px">Your loan's first reset.</div>
      <div class="dot" style="top:346px"></div>
      <div class="abs tag" style="left:40px;top:340px;color:#4FD3C8" data-cite="ET MPC article (PTI): Abhishek Bisen, Kotak Mutual Fund, terminal repo around 6.25%">Later, the repo rate</div>
      <div class="abs b" style="left:40px;top:402px;width:540px">Kotak Mutual Fund sees 6.25% per year.</div>
    </div>
    <div class="h" style="margin-top:20px" data-t="heading">Friday sets the next <span style="color:#4FD3C8">three months.</span></div>
    <div class="b" style="margin-top:32px;font-weight:800;color:#FF6FAE" data-cite="notes.md structure: closing line">Friday's number is one decimal. The EMI is yours, the margin is the bank's.</div>
  </div>
  <img class="grain" src="{GRAIN}" alt="" data-lowres-ok>
</section>

'''
i, j = h.index('<section id="s5"'), h.index('<section id="s8"')
h = h[:i] + s5 + h[j:]
(D / "build/slides.html").write_text(h)

jj = (D / "tools/write_json.py").read_text()
rp = [
    ('"The second 25 bps costs ₹788 more a month.", "Now your EMI is ₹41,822.", "A 25 bps hike takes it to ₹42,603.", "A 50 bps hike takes it to ₹43,391."',
     '"The second 25 bps costs ₹788 more a month.", "At 8% your EMI is ₹41,822.", "A 25 bps hike takes it to ₹42,603.", "A 50 bps hike takes it to ₹43,391.", "25 bps is 0.25 percentage point. An EMI is your monthly loan payment."'),
    ('"53% of ICICI Bank Limited\'s loans follow the repo rate (March 2025).", "28% of State Bank of India\'s loans do (February 2025)."',
     '"Each bank counts repo-linked loans its own way.", "More of them means a hike reaches its income sooner."'),
    ('heading="Lenders moved before the RBI did."', 'heading="Lenders\' shares moved before Friday\'s decision."'),
    ('"Lenders moved before the RBI did."', '"Lenders\' shares moved before Friday\'s decision."'),
    ('"State Bank of India\'s share fell 2.47%.", "ICICI Bank Limited\'s share fell 2.32%.",', '"ICICI Bank Limited\'s share fell 2.32%.", "State Bank of India\'s share fell 2.47%.",'),
    ('"Friday sets the next three months.", "The RBI gives the number and the stance on Friday 4 December.", "Your loan gets its first reset by March.",',
     '"Friday sets the next three months.", "The RBI gives the number and the stance on Friday 4 December.", "Your loan gets its first reset within 3 months.",'),
    ('artFact="53% of ICICI Bank\'s loans (Mar 2025) and 28% of SBI\'s (Feb 2025) follow the repo or another external benchmark"',
     'artFact="53% of ICICI Bank\'s loans (Mar 2025, repo or another external benchmark) and 28% of SBI\'s (Feb 2025, repo-linked): each bank counts its own way"'),
    ('"effectSlide": 6', '"effectSlide": 5'),
]
for a, b in rp:
    if a in jj:
        jj = jj.replace(a, b)
    else:
        print("MISS", a[:70])
(D / "tools/write_json.py").write_text(jj)

n = (D / "notes.md").read_text()
n = n.replace("REHOOK 2: Lenders moved before the RBI did.", "REHOOK 2: Lenders' shares moved before Friday's decision.")
n = n.replace("53% of ICICI Bank Limited's loans follow the repo rate against 28% of State Bank of India's", "53% of ICICI Bank Limited's loans follow the repo or another external benchmark (March 2025) against 28% repo-linked at State Bank of India (February 2025), counted each bank's own way")
(D / "notes.md").write_text(n)
print("ok")
