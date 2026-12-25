"""phrases_twice.py <repo>: a two-word phrase from a fact's `why` printed on two story slides, not on the cover, not on three or more"""
import json,sys,re; from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine')); import slide_build as S, clear_copy as c
STOP=set("the a an of to in on for and or by from with as at is are was were its their this that more than over under after before be has have had not it".split())
def big(t):
    w=[re.sub(r"[’']s$","",x) for x in re.findall(r"[a-z][a-z’'-]+",t.lower())]; return {(a.rstrip('s'),b.rstrip('s')) for a,b in zip(w,w[1:]) if a not in STOP and b not in STOP}
n=0;k=0
for f in sorted(R.glob('studio/carousels/*/facts.json')):
    d=f.parent
    if not (d/'carousel.json').is_file(): continue
    sl=json.loads((d/'carousel.json').read_text())['slides']; pack=S.facts(d.name); k+=1
    why=set().union(*[big(str(r.get('why') or '')) for r in pack.values()] or [set()])
    B={i:big(' . '.join(c.lines(s))) for i,s in enumerate(sl,1)}
    for p in sorted(why):
        at=[i for i in range(2,len(sl)) if p in B[i]]
        if len(at)==2 and p not in B[1]: n+=1; print(d.name,' '.join(p),at)
print(n,'on',k,'posts')
