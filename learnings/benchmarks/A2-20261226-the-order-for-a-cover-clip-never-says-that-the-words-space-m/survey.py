import json,glob,re,os
from pathlib import Path
def L(p):
    try:return json.load(open(p))
    except Exception:return {}
tot=0
for d in sorted(glob.glob('studio/carousels/*')):
    s=os.path.basename(d)
    f=d+'/steps.jsonl'
    if not os.path.isfile(f): continue
    R=[json.loads(l) for l in open(f) if l.strip()]
    if not any(r.get('at','')>='2026-12-20' for r in R): continue
    clips=[(r['at'][5:16],r['step'],c.get('usd'),c.get('role'),c.get('model')) for r in R for c in r.get('calls') or [] if 'seedance' in str(c.get('provider'))+str(c.get('model'))]
    loops=[r for r in R if r['step']=='controller:loop']
    p=f'studio/posters/{s}-cover'; m=(L(p+'/poster.json').get('motion') or {}); lj=L(p+'/loop.json')
    j=L(f'studio/jobs/{s}.json'); 
    if not loops and not clips and not m.get('refusals'): continue
    usd=sum(c[2] or 0 for c in clips); tot+=usd
    print('\n##',s,'|',j.get('publish'),'|',len(clips),'clips $%.3f'%usd,'| issues:',[x[:230] for x in j.get('issues') or []])
    print('  action:',str(m.get('action'))[:170]); print('  free:',m.get('free'),'engine',lj.get('model'),'ok',lj.get('ok'),'review:',str(m.get('review'))[:200])
    for x in m.get('refusals') or []: print('  refusal:',x[:260])
    for r in loops: print('  loop',r['at'][5:16],r['status'],' || '.join(x[:200] for x in r['problems'])[:420])
print(tot)
