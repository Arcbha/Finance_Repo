"""/tmp/first.json from read_looks.py: how often a slide the desk reworded is asked about again, and looks with only desk words open"""
import json,re,sys
D=json.load(open('/tmp/first.json')); nz=lambda x:set(re.findall(r'[a-z0-9.]{3,}',str(x).lower()))
def strs(o):
    if isinstance(o,str): yield o
    elif isinstance(o,dict):
        for v in o.values(): yield from strs(v)
    elif isinstance(o,list):
        for v in o: yield from strs(v)
sets=lambda m:[f for k in('fixes','clearer') for f in ((m.get('desk')or{}).get(k)or[]) if f.get('set')]
hit=lambda q,ts:bool(nz(q)) and any(len(nz(q)&nz(z))>=.8*len(nz(q)) for z in ts)
sl=ba=later=only=toks=0; allt=0; first=0
for p,L in D:
    rep=json.load(open(f'studio/carousels/{p}/.paid-calls.json')); tk={}
    for v in rep.values():
        if isinstance(v,dict) and v.get('step') in('review','recheck'):
            r=v.get('reply') or v.get('earlier_reply') or {}
            tk[v['at']]=sum((a.get('tokens')or{}).get('total',0) for u in r.get('usage') or [] for a in (u or {}).get('attempts',[]))
    for i,(a,s,_,m) in enumerate(L[:-1]):
        n=L[i+1]
        if n[1]!='recheck': continue
        for f in sets(m):
            sl+=1; ba+=any(x['slide']==f['slide'] and hit(x['line'],list(strs(f['set']))) for x in n[3].get('confusions')or[])
        if s=='review': first+=1; continue
        later+=1; allt+=tk.get(n[0],0); q=m.get('confusions')or[]
        t=[z for _,_,_,x in L[:i] for f in sets(x) for z in strs(f['set'])]
        if q and all(hit(x['line'],t) for x in q):
            only+=1; toks+=tk.get(n[0],0); print(p,a[5:16],'score',m.get('score'),(m.get('desk')or{}).get('verdict'),'next',tk.get(n[0]),[x['line'][:70] for x in q],(m.get('desk')or{}).get('question'))
print('slides reworded by the desk',sl,'asked about again at the next look',ba,'| first rechecks',first,'| later rechecks',later,'tokens',allt,'| of them after a look with only desk words open',only,'tokens',toks)
