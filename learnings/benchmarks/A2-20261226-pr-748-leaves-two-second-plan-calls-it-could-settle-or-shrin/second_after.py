"""what is in the second Sol call: rebuilds the correction of each saved first plan, by part. Actual saved plans; no calls"""
import sys,os,json,glob,io,contextlib
sys.path.insert(0,'engine')
import editorial_coordinator as ec,edition_plan,clear_copy,event_words,codex_lean,early_checks
codex_lean.on=lambda s:True
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    p=f.split('/')[2]
    for r in sorted(json.load(open(f)).values(),key=lambda r:r['at']):
        if r['step']!='plan' or r['at']<'2026-12-25T15': continue
        t=r.get('reply') or r.get('refused_reply'); t=t if isinstance(t,str) else (t or [None])[0]
        try: pl=ec.parse(t)
        except Exception: continue
        if len(pl.get('slides') or [])<6: continue
        ec.slide_count=lambda *a,N=len(pl['slides']):N
        notes=ec.notes_text(ec.ROOT/'studio/carousels'/p)
        with contextlib.redirect_stdout(io.StringIO()): 
            pr=ec.validate(pl,len(pl['slides']),notes,p,None)
        with contextlib.redirect_stdout(io.StringIO()): pl,pr=ec.local_repairs(pl,pr,len(pl['slides']),notes,p,None)
        if not pr: continue
        full=ec.prompt_for(p); two=ec.prompt_for(p,pr,pl); nar=ec.narrow(pr,pl)
        print(p,'first',len(full),'second',len(two),'narrow' if nar else 'WHOLE','own part',len(ec.correction(p,notes,pr,pl,nar)) if nar else '-', [x[:60] for x in pr if not ec.re.search(r"\bslides? \d|"+"|".join(ec.PARTS),x)])
