"""what every paid look since 24 Dec was bought for, read from the look before it (actual saved ledgers)"""
import json,glob,re,collections,sys
sys.path.insert(0,'/tmp/reader-rule'); import policy as p
APPROVED={(x['slug'],x['at']):x for x in p.rows if x['score']>=4 and len(x['q'])==1 and x['lab']=='m' and not x['rep']}
from datetime import datetime as D
def near(s,at):
    # the saved read and its step row are written seconds apart; never the other look of the same round
    return any(a==s and abs((D.fromisoformat(at[:19])-D.fromisoformat(b+':30')).total_seconds())<=60 for a,b in APPROVED)
g=collections.Counter(); t=collections.Counter(); ex=collections.defaultdict(list); n=T=0
for f in sorted(glob.glob('studio/carousels/*/steps.jsonl')):
    s=f.split('/')[-2]; prev=None
    for l in open(f):
        j=json.loads(l)
        if j.get('step')!='review' or not j.get('calls') or j['at']<'2026-12-24': continue
        k=sum(c.get('tokens') or 0 for c in j['calls'])
        if not k: continue
        n+=1; T+=k; P=[str(x) for x in (prev or {}).get('problems') or []]
        if prev is None: r='1 first look at the post'
        elif not P: r='6 the look before had passed'
        elif near(s,prev['at']): r='7 one minor question only: the approved rule avoids it'
        elif any(re.match(r'\s*desk:|.*· desk:',x) for x in P): r='2 the desk asked for a change'
        elif any(re.match(r"\s*slide \d+: ‘",x) for x in P): r="3 reader questions, none the rule lets through"
        elif any('told twice' in x for x in P): r='4 a figure told twice only'
        else: r='5 freshness, motion or another gate'
        g[r]+=1; t[r]+=k; ex[r].append((s,j['at'][5:16],k)); prev=j
print(n,'looks',T,'tokens')
for r in sorted(g): print(r,'|',g[r],'looks |',t[r],'tokens |',round(100*t[r]/T),'%', ex[r] if g[r]<8 else '')
print('approved rule, by hand:',[(k,x['q']) for k,x in APPROVED.items()])
