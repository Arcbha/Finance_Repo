"""every saved build's plan answers, first and second together, through plan_post on a throwaway copy. No calls."""
import json,glob,sys,os,io,contextlib,shutil
from pathlib import Path
sys.path.insert(0,'engine'); import editorial_coordinator as ec, codex_lean, post_budget
ec.record=lambda *a,**k:None
_po=post_budget.phase_on; codex_lean.on=lambda s:True
post_budget.phase_on=lambda p,s=None,*a,**k: True if p=='2_slide_build' else _po(p,s,*a,**k)
keep=os.path.abspath('.')+'-k'; ok=n=0
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    p=f.split('/')[2]; D='studio/carousels/'+p; by={}
    for r in sorted(json.load(open(f)).values(),key=lambda r:r.get('at','')):
        t=r.get('reply') or r.get('refused_reply')
        if r['step']=='plan' and isinstance(t,str): by.setdefault((r.get('req'),r.get('attempt')),[]).append(t)
    for (req,_),ts in by.items():
        try: N=len(ec.parse(ts[0])['slides'])
        except Exception: continue
        if N<6 or len(ts)<2: continue
        ec.slide_count=lambda *a,N=N:N
        shutil.copytree(D,keep,dirs_exist_ok=True); b=io.StringIO()
        try:
            with contextlib.redirect_stdout(b): _,pr,c,_=ec.plan_post(p,replies=list(ts),context='replay')
        except Exception as e: pr=[repr(e)];c='?'
        shutil.rmtree(D); shutil.move(keep,D); n+=1; ok+=not pr
        print('PASS' if not pr else 'STOP',p,str(req)[6:21],c,[x[:130] for x in pr][:3])
print(ok,'of',n)
