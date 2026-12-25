"""replay each saved FIRST Sol plan through plan_post on a throwaway copy; prints whether a second call is still needed and why. No calls."""
import json,glob,sys,os,io,contextlib,shutil,re
repo=sys.argv[1]; only=sys.argv[2:]; os.chdir(repo); sys.path.insert(0,'engine')
import editorial_coordinator as ec
ec.record=lambda *a,**k:None
import codex_lean,post_budget
_po=post_budget.phase_on
codex_lean.on=lambda s:True
post_budget.phase_on=lambda p,s=None,*a,**k: True if p=='2_slide_build' else _po(p,s,*a,**k)
KEEP=os.path.abspath('.')+'-keep'
free=tot=0
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    p=f.split('/')[2]
    if only and p not in only: continue
    d=json.load(open(f)); D='studio/carousels/'+p
    for k,r in sorted(d.items(),key=lambda x:x[1].get('at','')):
        if r['step']!='plan': continue
        rep=r.get('reply') or r.get('refused_reply'); t=rep if isinstance(rep,str) else (rep or [None])[0]
        if not t: continue
        try: pl=ec.parse(t)
        except Exception: continue
        if len(pl.get('slides') or [])<6: continue
        ec.slide_count=lambda *a,N=len(pl['slides']):N   # _sc: the edition's length on the day
        shutil.copytree(D,KEEP,dirs_exist_ok=True)
        buf=io.StringIO()
        try:
            with contextlib.redirect_stdout(buf): _,pr,_,_=ec.plan_post(p,replies=[t],context='replay')
        except Exception as e: pr=['ERR '+repr(e)]
        shutil.rmtree(D); shutil.move(KEEP,D)
        tot+=1; free+=not pr
        print(('FREE ' if not pr else 'CALL ')+p,r['at'][5:16])
        for x in pr: print('     -',x[:230])
        for l in buf.getvalue().splitlines(): print('       ',l[:190])
print(free,'of',tot,'need no second call')
