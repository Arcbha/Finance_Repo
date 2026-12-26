import json,glob,collections
out=[]
def parts(v):
    r=v.get('reply') or v.get('earlier_reply'); m={}
    for t in (r.get('results') or []) if isinstance(r,dict) else []:
        try: x=json.loads(t[t.index('{'):t.rindex('}')+1]) if isinstance(t,str) else t
        except ValueError: continue
        m.update(x if isinstance(x,dict) else {})
    return m
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    d=json.load(open(f)); L=[(v['at'],v['step'],v.get('req'),parts(v)) for v in d.values() if isinstance(v,dict) and v.get('step') in('review','recheck')]
    L=sorted((x for x in L if x[0]>='2026-12-24T18:30' and x[3]),key=lambda x:x[0])
    if L: out.append((f.split('/')[2],L))
json.dump(out,open('/tmp/first.json','w'),ensure_ascii=False)
n=0
for p,L in out:
    print('##',p,[(a[5:16],s,m.get('score'),(m.get('desk')or{}).get('verdict'),len(m.get('confusions')or[]),len((m.get('desk')or{}).get('fixes')or[])) for a,s,_,m in L])
