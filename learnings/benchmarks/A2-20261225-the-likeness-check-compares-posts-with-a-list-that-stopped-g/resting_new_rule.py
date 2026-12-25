"""resting_new_rule.py <repo>: the same rolling count as resting_refusals.py, by the engine's own window_ids() and pictured() (PR 685). The saved
ledger's posts in date order, each against the five before it; "real" is the window the engine uses today"""
import sys,re,json; sys.path.insert(0,sys.argv[1]+'/engine')
import sameness as s
L=s.ledger(); O={'premarket':0,'midday':1,'postmarket':2,'evening':3}
day=lambda p:(re.search(r'20\d\d-\d\d-\d\d',p) or [''])[0]
P=[p for p in L['posts'] if day(p)>='2026-12-17' and p.split('-')[0] in O and L['posts'][p].get('elements')]
lat={}
for p in sorted(P): lat[s.base(p)]=p
seq=sorted(lat.values(),key=lambda p:(day(p),O[p.split('-')[0]]))
def hits(p,w):
    c={}
    for ids in s.window_ids(L,w).values():
        for e in set(ids): c[e]=c.get(e,0)+1
    rest={e for e,v in c.items() if v>=s.REST_AT and s.pictured(L,e)}
    return [L['elements'][e]['name'][:60] for e in s.window_ids(L,[p]+w)[p] if e in rest]
if '--links' in sys.argv:      # a saved shared-shape link counts only when the post's own phrases name that shape (links saved before the zone fix do not)
    for p,v in L['posts'].items():
        if v.get('phrases'):
            shapes=set().union(*[s.concepts(ph) for ph in v['phrases']]); mine=set(s.own(L,p))
            v['elements']=[e for e in v.get('elements',[]) if e in mine or s.anchor(L['elements'].get(e,{}).get('name','')) in shapes]
real=s.recent('zzz',5); print('window the engine uses now:',real)
print('real window',sum(bool(hits(p,[q for q in real if q!=p])) for p in seq),'of',len(seq))
n=0
for i,p in list(enumerate(seq))[3:]:
    h=hits(p,seq[max(0,i-5):i]); n+=bool(h); print('  ',p,len(h),h[:4])
print('rolling:',n,'of',len(seq)-3)
for k in range(1,5):
    w=(real+[p for p in seq if p not in real][-k:])[-5:]; r=[p for p in seq if p not in w]
    print('after',k,'finished posts:',sum(bool(hits(p,w)) for p in r),'of',len(r),'other posts would be refused')
