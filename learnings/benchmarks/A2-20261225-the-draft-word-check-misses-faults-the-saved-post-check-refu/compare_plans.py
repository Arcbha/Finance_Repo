"""plans.py <repo>: the 16 saved first plans, read by the plan check and by the single check on what the plan prints (cover aside)"""
import sys,json,re,collections; from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine'))
import editorial_coordinator as E, slide_build as S, copy_contract as K
NOTYET=re.compile(r"no art prompt|no kicker|is not one of the allowed|layout |picture|has no (items|copy|rows|bullets)")
tot=collections.Counter(); show=[]
for f in sorted((R/'studio/carousels').glob('*/.paid-calls.json')):
    rs=[r for r in json.loads(f.read_text()).values() if r.get('step')=='plan' and isinstance(r.get('reply'),str)]
    d=f.parent; slug=d.name
    if not rs or not (d/'facts.json').is_file(): continue
    plan=json.loads(rs[0]['reply']); notes=(d/'notes.md').read_text(); n=len(plan['slides']); pack=json.loads((d/'facts.json').read_text())
    pack=S.facts(slug)
    P=E.validate(json.loads(json.dumps(plan)),n,notes,slug)
    byn=collections.defaultdict(list)
    for p in P:
        m=re.search(r"slide (\d+): ",p)
        if m: byn[int(m[1])].append(re.sub(r"^(clarity: )?slide \d+: ","",p))
    idx=E.fact_index(notes)
    spec={'slug':slug,'slides':[{**s,'type':'end' if s['n']==n else 'cover' if s['n']==1 else 'clip','fact':'\n'.join(str(pack[c].get('text')) for c in [s.get('cite')] if c in pack)} for s in plan['slides']]}
    for k in range(2,n):
        a={K.finding(k,plan['slides'][k-1],x)['rule']:x for x in byn[k]}
        b={K.finding(k,spec['slides'][k-1],x)['rule']:x for x in K.slide_lines(spec,k,pack) if not NOTYET.search(x)}
        tot['slides']+=1
        for r in a.keys()&b.keys(): tot['both '+r]+=1
        for r in a.keys()-b.keys(): tot['plan only '+r]+=1; show.append((slug,k,'PLAN',r,a[r]))
        for r in b.keys()-a.keys(): tot['contract only '+r]+=1; show.append((slug,k,'CONTRACT',r,b[r]))
for k,v in sorted(tot.items()): print(v,k)
for s in show: print(*s[:4],'|',s[4][:230])
