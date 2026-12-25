"""tables_without_amount.py <repo>: every saved table (the writers' raw answers, the replay sessions, the saved posts): what heading_echo takes, and
which tables stand without any amount afterwards"""
import json,sys,re,glob; from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine')); import slide_build as S
amount=lambda q:bool(re.search(r'\d',str(q.get('value') or '')))
C={}
def run(src,tag,s):
    rw=[q for q in s.get('rows') or [] if isinstance(q,dict)]
    if not rw: return
    c=C.setdefault(src,[0,0,0,0]); c[0]+=1
    t=json.loads(json.dumps(s)); t['block']='rows'; S.heading_echo(t); after=t.get('rows') or []
    took=len(after)<len(rw); bare=not any(map(amount,after)); c[1]+=took; c[2]+=bare; c[3]+=took and bare
    if took or bare: print(src,tag,'TAKEN' if took else '','BARE' if bare else '',[(q.get('name'),q.get('value'),q.get('change')) for q in rw],'->',[q.get('name') for q in after],'| H:',s.get('heading'))
for f in sorted(R.glob('studio/carousels/*/.paid-calls.json')):
    sp=json.loads((f.parent/'carousel.json').read_text())['slides']
    for i,r in enumerate(r for r in json.loads(f.read_text()).values() if r.get('step')=='slides' and (r.get('reply') or r.get('refused_reply'))):
        a=(r.get('reply') or r.get('refused_reply'))[0]; a=a.get('slides',a) if isinstance(a,dict) else {}
        for k,x in a.items():
            if str(k).isdigit() and isinstance(x,dict) and int(k)<=len(sp): run('answer',(f.parent.name,i,k),{**x,**(sp[int(k)-1].get('lockedCopy') or {})})
for f in sorted(R.glob('engine/fixtures/replay/*-2*.json')):
    d=json.loads(f.read_text())
    for i,rep in enumerate(d.get('replies') or []):
        for k,x in rep.get('slides',rep).items():
            if isinstance(x,dict) and str(k).isdigit(): run('session',(f.stem,i,k),{**x,**(d['spec']['slides'][int(k)-1].get('lockedCopy') or {})})
for f in sorted(R.glob('studio/carousels/*/carousel.json')):
    for k,s in enumerate(json.loads(f.read_text())['slides'],1): run('saved',(f.parent.name,k),s)
for k,c in C.items(): print(k,'tables',c[0],'· row taken',c[1],'· no amount left',c[2],'· both',c[3])
