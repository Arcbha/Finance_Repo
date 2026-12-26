import json,re,glob,sys
exec(open('/tmp/cand.py').read().split("J=re.compile")[0].replace("print('questions'","#"))
D=dict(json.load(open('/tmp/first.json')))
GRP=r"(?:share|stock|bond|policy|unit)?holders?|investors?|buyers?|sellers?|bidders?|applicants?|traders?|borrowers?|watchers?|readers?|backers|customers|users|owners|depositors"
V=re.compile(rf"(?i)\b(?:{GRP})\b(?:[^.,;:]{{0,45}}?)\b(?:saw|sees?|can (?:now )?(?:see|compare|read|track|tell|place|separate|judge|learn|watch|assess|follow|qualify)|gets? an?|gets? the|had an?|have (?:an?|orders|more)|look at|a (?:baseline|base|measure))\b|\b(?:matters?|matter) (?:to|for) (?:\w+ ){{0,3}}(?:{GRP})|\b(?:gives?|giving|brings?|shows?|leaves?) (?:its |the |\w+ )?(?:{GRP})\b")
ask=[q for q in Q if V.search(q[2])]
print('asked lines caught',len(ask),'of',len(Q))
for q in ask: print('  ',q[0][-14:],q[1][5:],q[2][:100],'|',q[3][:90])
# lines of posts whose last look passed, not asked in that look
nz=lambda x:re.sub(r'[^a-z0-9 ]','',x.lower())
ok=[]
for p,L in D.items():
    m=L[-1][3]
    if (m.get('desk')or{}).get('verdict')!='PASS' or (m.get('score')or 0)<4: continue
    s=json.load(open(f'/home/user/finance_repo/studio/carousels/{p}/carousel.json'))['slides']
    a=[nz(q['line']) for q in m.get('confusions')or[]]
    for n,x in enumerate(s[1:-1],2):
        for l in c.lines(x):
            for t in re.split(r'(?<=[.!?])\s+',l):
                if len(t)>25 and not any(nz(t) in y or y in nz(t) for y in a): ok.append((p,n,t))
bad=[x for x in ok if V.search(x[2])]
print('passed lines caught',len(bad),'of',len(ok)); 
for x in bad: print('  ',x[0][-14:],x[1],x[2])
