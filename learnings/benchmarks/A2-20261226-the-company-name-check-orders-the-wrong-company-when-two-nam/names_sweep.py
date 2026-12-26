"""Company-name refusals on every saved carousel, the engine before and after. usage: names_sweep.py <engine dir> <old carousel.py as module dir> <repo>"""
import sys,json,subprocess,re
sys.path[:0]=[sys.argv[1],sys.argv[2]]; R=sys.argv[3]
import carousel as new, carousel_old as old, grammar
g=lambda p: subprocess.run(['git','-C',R,'show','origin/main:'+p],capture_output=True).stdout
fs=[f for f in subprocess.run(['git','-C',R,'ls-tree','-r','--name-only','origin/main','studio/carousels'],capture_output=True,text=True).stdout.split() if f.count('/')==3 and f.endswith('/carousel.json')]
posts=a=b=0
for f in fs:
    d=json.loads(g(f)); cos=[c for c in ((d.get('practical') or {}).get('companies') or []) if len(str(c).split())>1]
    if not cos: continue
    posts+=1
    L=[(n,str(w).replace('*','')) for n,s in enumerate(d['slides'],1) for w in grammar.words_of([s.get(k) for k in ('title','sub','kicker','heading','dek','rows','items','bullets','copy','line')])]
    o={x for c in cos for x in old.short_names([c],L,'')}; w=set(new.short_names(cos,L,''))
    a+=len(o); b+=len(w)
    for x in sorted(o-w): print('no longer refused',f.split('/')[2],x)
    for x in sorted(w-o): print('NEWLY refused',f.split('/')[2],x)
print(posts,'posts with company names;',a,'refusals before,',b,'after')
