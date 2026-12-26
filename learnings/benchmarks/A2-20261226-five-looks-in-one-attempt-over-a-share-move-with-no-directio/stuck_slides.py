"""every request's looks in order, from the saved receipts: slides whose question stayed open in three looks in a row, and how it ended"""
import json,glob,collections
def slides(r):
    m={}
    for t in r.get('results') or []:
        try: x=json.loads(t[t.index('{'):t.rindex('}')+1]) if isinstance(t,str) else t
        except ValueError: m['bad']=1; continue
        m.update(x if isinstance(x,dict) else {})
    r=m
    o={x.get('slide') for x in (r.get('confusions') or []) if isinstance(x,dict)}
    dk=r.get('desk') if isinstance(r.get('desk'),dict) else r
    o|={x.get('slide') for x in (dk.get('fixes') or []) if isinstance(x,dict)}
    return {x for x in o if x is not None}, r.get('score'), dk.get('verdict')
req=n3=0; tot=0
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    d=json.load(open(f)); g=collections.defaultdict(list)
    for k,v in d.items():
        if isinstance(v,dict) and v.get('step') in('review','recheck'):
            r=v.get('reply') or v.get('earlier_reply')
            if isinstance(r,dict): g[v.get('req')].append((v['at'],v['step'],*slides(r)))
    for q,l in g.items():
        l.sort(); req+=1; tot+=len(l)
        if len(l)<3: continue
        n3+=1
        stop=next((i+1 for i in range(2,len(l)) if l[i][2]&l[i-1][2]&l[i-2][2]),None)
        print(f.split('/')[2],'looks',len(l),'STOP after' if stop else 'never stuck',stop or '','| later looks',len(l)-stop if stop else 0,'| last open',sorted(map(str,l[-1][2])),l[-1][3],l[-1][4])
        for x in l: print('     ',x[0][5:16],x[1],sorted(map(str,x[2])),x[3],x[4])
print('requests',req,'looks',tot,'with 3+',n3)
