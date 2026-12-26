import sys,json,glob; sys.path.insert(0,'engine')
import event_words as e, slide_build, copy
n=c=0
for f in sorted(glob.glob('studio/carousels/*/carousel.json')):
    slug=f.split('/')[-2]
    try: S=json.load(open(f))['slides']; pack=slide_build.facts(slug)
    except Exception: continue
    if not pack: continue
    n+=1
    for i,s in enumerate(S,1):
        if not isinstance(s,dict): continue
        facts=e.facts_of(s,pack)
        for k in e.WORDS+('kicker',):
            v=s.get(k)
            for x in (v if isinstance(v,list) else [v]):
                for t in (x.values() if isinstance(x,dict) else [x]):
                    if isinstance(t,str) and (w:=e.with_year(t,slug,facts))!=t: c+=1; print(slug,i,k,'|',t,'→',w,'||',facts[0][:150])
print(n,c)
