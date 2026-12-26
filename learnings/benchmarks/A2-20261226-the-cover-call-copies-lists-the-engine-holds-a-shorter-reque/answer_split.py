"""saved Opus cover answers by field: characters, median over posts. No calls"""
import json,glob,statistics as st,collections
A=collections.defaultdict(list);n=0;tot=[]
def add(k,v,D): D[k]+=len(json.dumps(v,ensure_ascii=False,separators=(',',':')))+len(k.split('.')[-1])+4
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    rs=[r for r in sorted(json.load(open(f)).values(),key=lambda r:r['at']) if r['step']=='creative' and isinstance(r.get('reply'),str)]
    if not rs: continue
    raw=rs[0]['reply']
    try: j=json.loads(raw[raw.find('{'):raw.rfind('}')+1])
    except Exception: continue
    D=collections.Counter(); tot.append(len(raw)); n+=1
    for k,v in j['color'].items(): add('color.'+k,v,D)
    for o in j['cover_spec']['options']:
        for k,v in o.items():
            if k=='coverTest':
                for a,b in v.items(): add('opt.coverTest.'+a,b,D)
            else: add('opt.'+k,v,D)
    for k,v in j['cover_spec'].items():
        if k!='options': add('spec.'+k,v,D)
    add('strategy',j['strategy'],D)
    for k,v in D.items(): A[k].append(v)
print(n,'answers, median chars',st.median(tot))
for k,v in sorted(A.items(),key=lambda x:-sum(x[1])/n): print(f"{sum(v)/n:7.0f}  {k}  in {len(v)}")
