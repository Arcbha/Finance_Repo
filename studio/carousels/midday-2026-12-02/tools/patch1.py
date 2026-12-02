"""Round 1 fixes after the first full audit: plain English, jargon, spacing, words, rows."""
import re
from pathlib import Path

D = Path(__file__).resolve().parents[1]
h = (D / "build/slides.html").read_text()


def rep(a, b, n=1):
    global h
    assert a in h, a[:60]
    h = h.replace(a, b, n)


# slide 2: "more a month." sits 28 under the figure
rep('line-height:.9;color:#C8156A;margin-top:32px" data-t="figure" data-hero data-cite="own EMI maths', 'line-height:.9;color:#C8156A;margin-top:32px" data-t="figure" data-hero data-cite="own EMI maths')
rep('<div class="b" style="font-weight:800;margin-top:12px">more a month.</div>', '<div class="b" style="font-weight:800;margin-top:28px">more a month.</div>')
# slide 3: repo rate explained
rep("The repo rate, what the RBI charges banks, has been 5.50% since 7 October.", "The repo rate is what the RBI charges banks: 5.50% per year.")
# slide 5: tag -> figure 28
rep('data-cite="ICICI Bank Q4 FY25 disclosure, Mar 2025 + investor presentation (notes.md row 11)">ICICI Bank Limited, March 2025</div>\n    <div class="hero" style="font-size:150px;line-height:.9;color:#FF6FAE;margin-top:12px"',
    'data-cite="ICICI Bank Q4 FY25 disclosure, Mar 2025 + investor presentation (notes.md row 11)">ICICI Bank Limited, March 2025</div>\n    <div class="hero" style="font-size:150px;line-height:.9;color:#FF6FAE;margin-top:28px"')
rep('line-height:1;color:#4FD3C8;margin-top:12px"', 'line-height:1;color:#4FD3C8;margin-top:28px"')
rep('<div class="tag" style="margin-top:32px" data-cite="SBI chairman', '<div class="tag" style="margin-top:24px" data-cite="SBI chairman')
# slide 6: three rows (two banks fell, a housing lender rose)
rep('''    <div class="tag" style="margin-top:16px" data-cite="NSE + Yahoo HDFCBANK -0.71% (row 15)">HDFC Bank Limited fell 0.71%.</div>
    <div class="bar" style="width:74px"><img src="/studio/posters/midday-2026-12-02-cover/assets/room-cut.png" style="width:1527px;left:-900px;top:-1290px" alt=""></div>
''', "")
rep('''    <div class="tag" style="margin-top:16px" data-cite="NSE + Yahoo BAJAJHFL +0.45% (row 15)">Bajaj Housing Finance Limited rose 0.45%.</div>
    <div class="bar" style="width:47px"><img src="/studio/posters/midday-2026-12-02-cover/assets/room-cut.png" style="width:1527px;left:-60px;top:-560px" alt=""></div>
''', "")
rep("State Bank of India fell.</div>", "State Bank of India's share fell.</div>")
rep("ICICI Bank Limited fell 2.32%.", "ICICI Bank Limited's share fell 2.32%.")
rep("LIC Housing Finance Limited rose 2.99%.", "LIC Housing Finance Limited's share rose 2.99%.")
rep('<div class="tag" style="margin-top:16px" data-cite="NSE + Yahoo LICHSGFIN', '<div class="tag" style="margin-top:28px" data-cite="NSE + Yahoo LICHSGFIN')
rep('<div class="tag" style="margin-top:32px" data-cite="NSE + Yahoo ICICIBANK', '<div class="tag" style="margin-top:36px" data-cite="NSE + Yahoo ICICIBANK')
# slide 7: rail with air between tag and text
rail = re.search(r'<div style="position:relative;margin-top:40px;height:430px">.*?</div>\n    </div>\n    <div class="b" style="margin-top:24px;font-weight:800', h, re.S)
new = '''<div style="position:relative;margin-top:40px;height:500px">
      <div class="abs" style="left:8px;top:10px;width:4px;height:440px;background:rgba(79,211,200,0.45)"></div>
      <div class="dot" style="top:6px"></div>
      <div class="abs tag" style="left:40px;top:0;color:#4FD3C8" data-cite="ET MPC article 2 Dec 2026: decision Friday 4 Dec">Fri 4 Dec</div>
      <div class="abs b" style="left:40px;top:62px;width:620px">The number and the stance.</div>
      <div class="dot" style="top:176px"></div>
      <div class="abs tag" style="left:40px;top:170px;color:#4FD3C8" data-cite="RBI external-benchmark lending circular 2019: reset at least every 3 months (notes.md row 10)">By March</div>
      <div class="abs b" style="left:40px;top:232px;width:620px">Your loan's first reset.</div>
      <div class="dot" style="top:346px"></div>
      <div class="abs tag" style="left:40px;top:340px;color:#4FD3C8" data-cite="ET MPC article (PTI): Abhishek Bisen, Kotak Mutual Fund, terminal repo around 6.25%">Later</div>
      <div class="abs b" style="left:40px;top:402px;width:640px">Kotak Mutual Fund sees the repo rate near 6.25% per year.</div>
    </div>
    <div class="b" style="margin-top:24px;font-weight:800'''
assert rail
h = h[:rail.start()] + new + h[rail.end():]
(D / "build/slides.html").write_text(h)

j = (D / "tools/write_json.py").read_text()
j = j.replace('"The repo rate, what the RBI charges banks, has been 5.50% since 7 October."', '"The repo rate is what the RBI charges banks: 5.50% per year."')
j = j.replace('"ICRA and SBI Research expect 50 bps.", "Deloitte and Kotak Mutual Fund expect 25 bps."', '"50 bps: ICRA and SBI Research.", "25 bps: Deloitte and Kotak Mutual Fund."')
j = j.replace('''"State Bank of India fell 2.47%.", "ICICI Bank Limited fell 2.32%.", "HDFC Bank Limited fell 0.71%.",
               "LIC Housing Finance Limited rose 2.99%.", "Bajaj Housing Finance Limited rose 0.45%."''', '''"State Bank of India's share fell 2.47%.", "ICICI Bank Limited's share fell 2.32%.",
               "LIC Housing Finance Limited's share rose 2.99%."''')
j = j.replace('"Kotak Mutual Fund sees the repo rate near 6.25%."', '"Kotak Mutual Fund sees the repo rate near 6.25% per year."')
j = j.replace('"HDFC Bank Limited", "State Bank of India", "ICICI Bank Limited", "LIC Housing Finance Limited", "Bajaj Housing Finance Limited"', '"State Bank of India", "ICICI Bank Limited", "LIC Housing Finance Limited"')
j = j.replace('"ICICI Bank Limited -2.32%", "HDFC Bank Limited -0.71%",\n                            "LIC Housing Finance Limited +2.99%", "Bajaj Housing Finance Limited +0.45%"', '"ICICI Bank Limited -2.32%", "LIC Housing Finance Limited +2.99%"')
j = j.replace("State Bank of India fell 2.47%, ICICI Bank 2.32% and HDFC Bank 0.71%, while LIC Housing Finance rose 2.99%.", "State Bank of India fell 2.47% and ICICI Bank Limited 2.32%, while LIC Housing Finance Limited rose 2.99%.")
j = j.replace("From 30 November to 1 December, State Bank of India fell 2.47%, ICICI Bank 2.32% and HDFC Bank 0.71%, while LIC Housing Finance rose 2.99%.", "From 30 November to 1 December, State Bank of India's share fell 2.47% and ICICI Bank Limited's 2.32%, while LIC Housing Finance Limited's rose 2.99%.")
(D / "tools/write_json.py").write_text(j)
print("patched")
