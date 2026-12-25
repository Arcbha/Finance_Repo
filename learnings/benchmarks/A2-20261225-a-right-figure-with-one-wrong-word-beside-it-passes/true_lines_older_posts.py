"""posts never used while the check was written: finished slides against the fact line each one carries"""
import sys,json; from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine'))
import meaning_words as W, claims as C
n=a=posts=0
for p in sorted((R/'studio/carousels').glob('*/carousel.json')):
    if (p.parent/'facts.json').is_file(): continue
    try: sl=json.load(open(p))['slides']
    except Exception: continue
    F=[str(s.get('fact') or '') for s in sl]; used=0
    for i,s in enumerate(sl,1):
        if s.get('type')=='end' or len(F[i-1])<30: continue
        for k in("heading","dek","rows","items","bullets","copy"):
            t=C.field_text(s.get(k))
            if t:
                n+=1; used=1; x=W.swapped(t,[F[i-1]],2026,slide=True,head=k in('heading','rows'),table=F)
                if x: a+=1; print(p.parent.name,i,k,x,'|',t[:170],'||',F[i-1][:260])
    posts+=used
print(posts,'posts',a,'/',n)
