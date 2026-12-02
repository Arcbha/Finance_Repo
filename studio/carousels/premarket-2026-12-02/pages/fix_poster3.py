import json
p = 'studio/posters/premarket-2026-12-02-cover/poster.json'
d = json.load(open(p))
T = "Pre-market news: all you need to know."
d['title'] = T
ct = d['coverTest']
ct['claim'] = T
ct['typePx'] = 140
ct['world']['headline'] = T
json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False)
n = 'studio/carousels/premarket-2026-12-02/notes.md'
s = open(n).read()
s += """

## Editor override (2026-12-02)
Option c (wild) chosen. The post is a plain pre-market roundup: no link between Buffett's death and any market move, no celebratory tone. Buffett is one factual item (died Tuesday 1 Dec aged 96; Berkshire Hathaway confirmed: Mint + ET). Lenskart: the reported close/-5.65% did not match Yahoo (728.50 vs 734.15 the day before), so no price is shown; Nvidia dropped (Mint +4% vs Yahoo +2.7%, no second source). Oil-firm moves not shown (no NSE+Yahoo pair fetched).

## Taste calls
Cover budget (14 words, 4 groups) and Depth are taste signals: the cover is a board of labels plus a two-part claim; it reads in three seconds as a news board, so it stays.
"""
open(n, 'w').write(s)
print('ok')
