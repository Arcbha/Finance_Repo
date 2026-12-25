"""after the plan: the slide words stage on saved answers. mode one = first plan only; two = both plans as bought. No calls."""
import json,sys,os,io,contextlib,shutil,tempfile
repo,mode=sys.argv[1:3]; os.chdir(repo); sys.path.insert(0,'engine')
import editorial_coordinator as ec, slide_build as sb, codex_lean, post_budget
ec.record=lambda *a,**k:None
sb.log_row=lambda *a,**k:None
for p in ['midday-2026-12-20-v2','evening-2026-12-21-v4','postmarket-2026-12-16-v2','evening-2026-12-21-v5']:
    D='studio/carousels/'+p; K=tempfile.mkdtemp(); shutil.copytree(D,K+'/x')
    d=sorted(json.load(open(D+'/.paid-calls.json')).values(),key=lambda x:x['at'])
    get=lambda st:[(r.get('reply') or r.get('refused_reply')) for r in d if r['step']==st and (r.get('reply') or r.get('refused_reply'))]
    txt=lambda r:r if isinstance(r,str) else r[0]
    plans=[txt(r) for r in get('plan')]; words=get('slides')
    first_len=next(i for i,w in enumerate(words) if len(str(w))>3000); words=words[first_len:]
    b=io.StringIO(); spec=json.load(open(D+'/carousel.json')); N=len(ec.parse(plans[0])['slides'])
    keep={k:v for k,v in spec.items() if k in('slug','kind','date','title','format','brand')}
    json.dump({**keep,'slides':[]},open(D+'/carousel.json','w')); ec.slide_count=lambda *a,N=N:N
    second={s['n']:s for s in ec.parse(plans[1]).get('slides') or []}
    asked=[]
    def ask(msg,left=[0]):
        i=len(asked); asked.append(len(msg))
        if i>=len(words): raise SystemExit('needs a further words call')
        w=words[i]; w=w if isinstance(w,list) else [w,{}]
        a=json.loads(json.dumps(w[0]))
        if isinstance(a,str): a=json.loads(a)
        rows=a.get('slides') or []
        for r in rows:
            s=sb.load(p)['slides'][r['n']-1]
            for f in s.get('reword') or {}:
                if r.get(f) is None and second.get(r['n'],{}).get(f): r[f]=second[r['n']][f]
        return a,(w[1] if len(w)>1 and isinstance(w[1],dict) else {})
    try:
        with contextlib.redirect_stdout(b):
            _,pr,c,_=ec.plan_post(p,replies=plans[:1] if mode=='one' else plans[:2],context='replay')
            print('PLAN calls',c,'open',pr); sb.plan(p,ask_fn=ask)
    except BaseException as e: print('EXC',repr(e)[:200],file=b)
    out=b.getvalue(); print('##',p,mode,'words calls',len(asked)); print('\n'.join('   '+l[:260] for l in out.splitlines() if any(k in l for k in('PLAN','round','STILL','EXC','own line','goes to','left to'))))
    f=json.load(open(D+'/carousel.json')); json.dump(f,open(f'/tmp/after-{p}-{mode}.json','w'),ensure_ascii=False,indent=1)
    shutil.rmtree(D); shutil.move(K+'/x',D)
