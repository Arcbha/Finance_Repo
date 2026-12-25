"""table.py before_facts.json after_facts.json before_slides.json after_slides.json"""
import sys
import json,collections
L=lambda f:json.load(open(f))
def t(b,p,ok):
    K=collections.defaultdict(lambda:[0,0,0])
    B={(x['slug'],str(x.get('id') or x.get('n')),x.get('where'),x['true'],x['wrong']):ok(x) for x in b}
    P={(x['slug'],str(x.get('id') or x.get('n')),x.get('where'),x['true'],x['wrong']):(x['kind'],ok(x)) for x in p}
    for k,(kind,after) in P.items():
        if k in B and B[k] is not None: K[kind][0]+=1; K[kind][1]+=B[k]; K[kind][2]+=after
    print('| Changed detail | Wrong lines | Accepted before | Accepted after |\n|---|---|---|---|')
    for k,v in sorted(K.items(),key=lambda z:-z[1][1]): print(f'| {k} | {v[0]} | {v[1]} | {v[2]} |')
    s=[sum(v[i] for v in K.values()) for i in range(3)]; print(f'| **Total** | {s[0]} | {s[1]} | {s[2]} |')
f=lambda x:None if x['fact_check'] is None else x['fact_check']=='PASSED'
b,p,c,q=sys.argv[1:5]
print('FACTS'); t(L(b),L(p),f); print('SLIDES'); t(L(c),L(q),lambda x:not x['caught'])
