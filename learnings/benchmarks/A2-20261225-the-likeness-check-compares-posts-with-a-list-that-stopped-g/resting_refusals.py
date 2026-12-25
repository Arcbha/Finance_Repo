import sys,json,re;sys.path.insert(0,sys.argv[1]+'/engine')
import sameness as s
L=s.ledger(); N=lambda e:L['elements'].get(e,{}).get('name',e)
O={'premarket':0,'midday':1,'postmarket':2,'evening':3}
day=lambda p:(re.search(r'20\d\d-\d\d-\d\d',p) or [''])[0]
P=[p for p in L['posts'] if day(p)>='2026-12-17' and p.split('-')[0] in O and L['posts'][p].get('elements')]
lat={}
for p in sorted(P): lat[s.base(p)]=p
seq=sorted(lat.values(),key=lambda p:(day(p),O[p.split('-')[0]]))
direct=lambda p:{s.match(L,ph)[0] for ph in L['posts'][p]['phrases']}
import copy
D={p:direct(p) for p in seq}
real=s.recent('zzz',5)
def run(E,win):
    n=0;out=[]
    for i,p in enumerate(seq):
        w=win(i)
        c={}
        for q in w:
            for e in E(q): c[e]=c.get(e,0)+1
        hit=[e for e in E(p) if c.get(e,0)>=2]
        out.append((p,len(hit),[N(e)[:60] for e in hit[:4]])); n+=bool(hit)
    return n,out
E1=lambda p:L['posts'].get(p,{}).get('elements',[])
E2=lambda p:D.get(p) or {s.match(L,ph)[0] for ph in L['posts'].get(p,{}).get('phrases',[])}
print('frozen real window',run(E1,lambda i:real)[0],'of',len(seq))
for nme,E in (('as recorded',E1),('direct names only',E2)):
    sq=[(i,p) for i,p in enumerate(seq)]
    n,o=run(E,lambda i:seq[max(0,i-5):i]); o=o[3:]
    print(nme, sum(1 for x in o if x[1]),'of',len(o)); [print('  ',x) for x in o]
# how soon: real window with the newest reviewed posts entering one by one
for k in range(1,5):
    w=(real+seq[-k:])[-5:]; c={}
    for q in w:
        for e in E1(q): c[e]=c.get(e,0)+1
    r={e for e,v in c.items() if v>=2}
    rest=[p for p in seq if p not in w]; print('after',k,'finished posts:',len(r),'elements rest;',sum(bool(set(E1(p))&r) for p in rest),'of',len(rest),'other posts would be refused')
lup=L['posts']['midday-2026-12-20-v2']; print(len(D['midday-2026-12-20-v2']),'direct for Lupin of',len(lup['elements']))
