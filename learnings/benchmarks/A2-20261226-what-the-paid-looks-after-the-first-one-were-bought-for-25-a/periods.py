import json,re
src=open('/tmp/view.py').read().split("GRP=")[0]; exec(src)
W=re.compile(r"(?i)\b(?:no|which|what|any|over what|time) (?:year|period|day|date|month|time period)|period|undated|year is not|when\b.*(?:not|guess)|not say when|date is not|no date")
T=re.compile(r"(?i)\b(?:FY ?'?\d\d|H[12]|Q[1-4]|january|february|march|april|may|june|july|august|september|october|november|december|monday|tuesday|wednesday|thursday|friday|saturday|sunday|today|year|years|quarter|month|week|half|20\d\d|previous close|session|nine months|daily|annual)\b")
A=[q for q in Q if W.search(q[3]) and q[1]>='2026-12-24T18' ]
seen=set()
for q in A:
    if (q[0],q[2]) in seen: continue
    seen.add((q[0],q[2])); print(q[0][-14:],q[1][5:],'TIME' if T.search(q[2]) else 'none',q[2][:95],'|',q[3][:130])
print(len(seen))
# passed slides: figures from a fact that gives a time, no time on the slide
n=b=0
for p,L in D.items():
    m=L[-1][3]
    d=f'/home/user/finance_repo/studio/carousels/{p}/'
    if (m.get('desk')or{}).get('verdict')!='PASS' or (m.get('score')or 0)<4: continue
    F={r['id']:r for r in json.load(open(d+'facts.json')).get('facts',[])}
    for k,x in enumerate(json.load(open(d+'carousel.json'))['slides'][1:-1],2):
        t=' '.join(c.lines(x)); f=' '.join(F[i]['text'] for i in c.cited(x) if i in F)
        if not f or not re.search(r'\d',t): continue
        n+=1
        if T.search(f) and not T.search(t): b+=1; print('  PASSED WITHOUT',p[-14:],k,'|',t[:170],'|| FACT',f[:170])
print('passed slides',n,'flagged',b)
