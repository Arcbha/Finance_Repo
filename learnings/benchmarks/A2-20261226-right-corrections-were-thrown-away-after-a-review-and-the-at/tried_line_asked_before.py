import json,collections,re
L=json.load(open('/mnt/project-files/optimisation-research/preflight/learnings/minor-question-rule/tests/labelled_questions.json'))
B=json.load(open('/tmp/looks.json'))
rows=[(q['slug'],q['at'][:16],q['slide'],q['line'],q['why']) for q in L]
for p,r,f in B:
    for a,c,d in r:
        for q in d.get('confusions') or []:
            t=(p,a[:16],q.get('slide'),q.get('line'),q.get('why'))
            if t not in rows: rows.append(t)
by=collections.defaultdict(list)
for t in sorted(set(rows),key=lambda t:(t[0],t[1])): by[t[0]].append(t)
nz=lambda x:re.sub(r'[^a-z0-9 ]','',str(x).lower())
tot=rep=0
for s,ts in by.items():
    for i,t in enumerate(ts):
        tot+=1
        prev=[u for u in ts[:i] if u[1]<t[1] and u[2]==t[2] and (nz(u[3])==nz(t[3]) or len(nz(t[3]))>20 and (nz(t[3]) in nz(u[3]) or nz(u[3]) in nz(t[3])))]
        if prev: rep+=1; print(s,'slide',t[2],t[1][5:],'first',prev[0][1][5:],'|',t[3][:90],'|',t[4][:110])
print(tot,rep)
print('---- lines a reader asked about that still stand in the saved post')
import re as _r
g=lambda o:json.dumps(o,ensure_ascii=False)
for s,ts in by.items():
    try:S=json.load(open(f'studio/carousels/{s}/carousel.json'))['slides']
    except: continue
    last=max(t[1] for t in ts); done={}
    for t in ts:
        if not isinstance(t[2],int) or not 1<=t[2]<=len(S) or t[1]<'2026-12-23': continue
        x=S[t[2]-1]; txt=nz(' '.join(str(v) for k in('title','heading','dek','copy','bullets','rows','items','line') for v in [x.get(k)] if v))
        l=nz(t[3]).strip()
        if len(l)>18 and l in txt: done[(t[2],l)]=t
    for k,t in done.items(): print(s,k[0],t[1][5:],'|',t[3][:100])
