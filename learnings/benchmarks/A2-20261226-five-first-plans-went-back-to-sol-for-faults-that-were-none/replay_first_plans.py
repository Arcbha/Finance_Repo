"""replay each saved FIRST Sol plan through plan_post on a throwaway copy; prints whether a second call is still needed and why. No calls."""
import json,glob,sys,os,io,contextlib,shutil,re
repo=sys.argv[1]; only=sys.argv[2:]; os.chdir(repo); sys.path.insert(0,'engine')
import editorial_coordinator as ec
ec.record=lambda *a,**k:None
import codex_lean,post_budget,follow
_h=follow.history; MADE={}
for g in glob.glob('studio/carousels/*/.paid-calls.json'):
    MADE[g.split('/')[2]]=min(x.get('at','9') for x in json.load(open(g)).values())
NOW=['9']
def _hist(slug,n=follow.WINDOW): return [x for x in _h(slug,400) if MADE.get(x[0],'0')<NOW[0]][:n]
follow.history=_hist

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
        fa=[x['at'] for x in d.values() if x['step']=='facts']
        if fa and max(fa)>r['at']: print('SKIP later facts',p,r['at'][5:16]); continue
        prev=[x for x in d.values() if x['step']=='plan' and x['at']<r['at'] and x['at']>max(fa or ['0'])]
        if prev: continue
        NOW[0]=r['at']
        import period_months,fact_pack
        try:
            nt=open(D+'/notes.md').read(); F=json.load(open(D+'/facts.json')); F=F.get('facts',F); T=fact_pack.source_texts(p)
            for x in F:
                was=x.get('text'); period_months.note([x],T)
                if x['text']!=was and was in nt: nt=nt.replace(was,x['text']); print('  months noted',p,x['id'])
            NT=nt
        except Exception as e: NT=None; print('  notes',p,repr(e)[:100])
        ec.slide_count=lambda *a,N=len(pl['slides']):N   # _sc: the edition's length on the day
        shutil.copytree(D,KEEP,dirs_exist_ok=True)
        if NT: open(D+'/notes.md','w').write(NT)
        buf=io.StringIO()
        try:
            with contextlib.redirect_stdout(buf): _,pr,*_x=ec.plan_post(p,replies=[t],context='replay')
        except Exception as e: pr=['ERR '+repr(e)]
        shutil.rmtree(D); shutil.move(KEEP,D)
        tot+=1; free+=not pr
        print(('FREE ' if not pr else 'CALL ')+p,r['at'][5:16])
        for x in pr:
            try: soft=ec.left_to_words(_ ,[x],p,len(pl['slides'])) is not None
            except Exception as e: soft=repr(e)
            print('     -','soft' if soft is True else 'HARD',x[:260])
        for l in buf.getvalue().splitlines(): print('       ',l[:190])
print(free,'of',tot,'need no second call')
