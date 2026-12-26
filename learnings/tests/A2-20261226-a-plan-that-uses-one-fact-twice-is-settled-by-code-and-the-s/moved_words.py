"""the slide words stage after a moved fact, on a throwaway copy: what the writer is asked for that slide, and that its old lines are refused. The writer's answer is a stand-in"""
import json,sys,os,io,contextlib,shutil
sys.path.insert(0,'engine')
import editorial_coordinator as ec, slide_build as sb, codex_lean, post_budget
ec.record=lambda *a,**k:None; codex_lean.on=lambda s:True
_po=post_budget.phase_on; post_budget.phase_on=lambda p,s=None,*a,**k: True if p=='2_slide_build' else _po(p,s,*a,**k)
for p in sys.argv[1:]:
    D='studio/carousels/'+p; shutil.copytree(D,'/tmp/keep_'+p,dirs_exist_ok=True)
    try:
        rs=sorted((r for r in json.load(open(D+'/.paid-calls.json')).values() if r['step']=='plan'),key=lambda r:r['at'])
        t=next(x for r in rs for x in [r.get('reply') or r.get('refused_reply')] if x); t=t if isinstance(t,str) else t[0]
        pl=ec.parse(t); ec.slide_count=lambda *a,N=len(pl['slides']):N
        with contextlib.redirect_stdout(io.StringIO()): _,pr,_,_=ec.plan_post(p,replies=[t],context='replay')
        spec=sb.load(p); k=next(n for n,s in enumerate(spec['slides'],1) if any(str(w).startswith(sb.RETOLD) for x in (s.get('reword') or {}).values() for w in x))
        sb.prepared(spec); pack=sb.facts(p); s=spec['slides'][k-1]
        print('####',p,'plan faults',pr,'slide',k,'| type',s.get('type'),'cite',s.get('cite'),'locked',s.get('lockedCopy'),'open',k in sb.open_slides(spec))
        q=sb.request(spec,[k],pack,sb.layouts(),{},None,p); i=q.index('Slides to write'); print(q[q.index('Fact table'):q.index('Visual brief')][:2600])
        print([x for x in sb.check_all(spec,[k],pack,sb.layouts()).get(k,[])])
    finally: shutil.rmtree(D); shutil.move('/tmp/keep_'+p,D)
