"""the three first looks kept aside: every saved version of their slides, the frozen rule, and what the desk asked"""
import sys,json,os,subprocess;sys.path.insert(0,'engine')
import slide_build as S, claims as C, desk_asks as D
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
K=('title','heading','sub','dek','rows','items','bullets','copy')
lines=lambda s:[y for k in K if s.get(k) for y in C.field_text(s.get(k)).split('\n')]
for slug in('midday-2026-12-17-v3','evening-2026-12-18-v2','midday-2026-12-26-v2'):
    p=S.facts(slug);d=f'studio/carousels/{slug}';seen=set();n=0
    for h in g('log','--all','--reverse','--format=%h','--',d+'/carousel.json').split():
        try: sl=json.loads(g('show',f'{h}:{d}/carousel.json'))['slides']
        except Exception: continue
        for i,s in enumerate(sl,1):
            if s.get('type')=='end' or json.dumps(lines(s)) in seen: continue
            seen.add(json.dumps(lines(s)));n+=1
            for y in D.problems(lines(s),[p[c].get('text') for c in S.cites(s) if c in p],p): print(slug,h,i,y,'||',lines(s))
    print(slug,n,'slide versions')
    seen=set()
    for h in g('log','--all','--reverse','--format=%h','--',d+'/cold-read.json').split():
        try: r=json.loads(g('show',f'{h}:{d}/cold-read.json'))
        except Exception: continue
        k=r.get('desk') or {}
        for x in k.get('fixes') or []:
            if str(x) not in seen: seen.add(str(x));print('  DESK',h,r.get('score'),x)
