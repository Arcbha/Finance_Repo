import json,sys,re
sys.path.insert(0,'engine')
import sameness as S
d=S.ledger(); S.ledger=lambda:d
el={k:e['name'] for k,e in d['elements'].items() if S.anchor(e['name'])=='time'}
print(len(d['elements']),len(d['posts']),'time-anchored',len(el))
for k,n in el.items(): print(k,n,'|',len(d['elements'][k].get('aliases',[])),'|',[p for p,v in d['posts'].items() if k in v.get('elements',[])][-6:])
print()
def hits():
    out={}
    for p in d['posts']:
        try:
            rest=S.resting(p); els=S.window_ids(d,[p]+S.recent(p,S.WINDOW))[p]
            h=[e for e in els if e in rest]
            if h: out[p]=h
        except Exception as x: print(p,repr(x)[:80])
    return out
a=hits(); n=0
for p,h in a.items():
    t=[S.name(d,e) for e in h if e in el]
    if t: print(p,'TIME',t,'other',[S.name(d,e) for e in h if e not in el])
print(len(a),'posts with a hit')
