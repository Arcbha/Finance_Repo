import sys,json,glob;sys.path.insert(0,"engine")
import editorial as e, grammar as G
n=0;bad=[]
for p in sorted(glob.glob('studio/carousels/*/carousel.json')):
    try:c=json.load(open(p))
    except Exception: continue
    S=[s for s in c.get('slides') or [] if isinstance(s,dict)]
    heads=[(i,str(s.get('heading') or s.get('title') or '')) for i,s in enumerate(S,1)]
    lines=[str(w) for s in S for w in G.words_of({k:s.get(k) for k in G.PUBLIC if s.get(k) is not None})]+[str(s['fact']) for s in S if s.get('fact')]
    co=(c.get('practical') or {}).get('companies') or []
    spec=p.replace('carousel.json','cover-spec.json')
    n+=sum(1 for _,h in heads if h.strip())
    for x in e.headline_issues(heads,lines,co): bad.append((p.split('/')[-2],x))
print(n,len(bad))
for b in bad: print(b[0],b[1][:8],b[1][b[1].index('(‘'):])
