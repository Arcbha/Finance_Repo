"""what the build writes from a saved cover answer, and from the same answer without the parts switch 25 stops asking for: cover-spec.json,
color.json, the slides' own colours in carousel.json, the slide briefs, the leader and artwork steps. Saved answers, no calls. usage: downstream.py <copy>"""
import sys,os,json,glob,io,contextlib,shutil
os.chdir(sys.argv[1]); sys.path.insert(0,'engine')
import creative_director as cd, post_budget, slide_build, leaders
_on=post_budget.phase_on; SW=[False]
post_budget.phase_on=lambda n,s=None,*a,**k: (SW[0] if n=="25_short_cover_answer" else True if n=="13_lean_creative" else _on(n,s,*a,**k))
cd.record=lambda *a,**k:None
def J(r): return json.loads(r[r.find('{'):r.rfind('}')+1])
def cut(j):
    k=json.loads(json.dumps(j)); [k['color'].pop(x,None) for x in cd.UNREAD_KEYS]
    for o in k['cover_spec']['options']: (o.get('coverTest') or {}).get('artwork',{}).pop('offered',None)
    L=[l for l in k['strategy'].split('\n') if l.strip() and not l.startswith('#')]
    k['strategy']='\n'.join(L[:5]+[l for l in L[5:] if 'leader face' in l.lower()]); return k
rd=lambda p: json.loads(open(p).read()) if os.path.isfile(p) else None
tot=same=0
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    p=f.split('/')[2]; D=f'studio/carousels/{p}'; C=str(cd.cover_dir(p))
    rs=[r for r in sorted(json.load(open(f)).values(),key=lambda r:r['at']) if r['step']=='creative' and isinstance(r.get('reply'),str)]
    try: j=J(rs[0]['reply'])
    except Exception: continue
    res=[]
    for sw,ans in ((False,j),(True,cut(j))):
        SW[0]=sw; K='/tmp/w/k'; shutil.rmtree(K,ignore_errors=True); shutil.copytree(D,K+'/d'); had=os.path.isdir(C); had and shutil.copytree(C,K+'/c')
        b=io.StringIO()
        try:
            with contextlib.redirect_stdout(b),contextlib.redirect_stderr(b):
                got,iss,*_=cd.direct(p,write=False,replies=[json.dumps(ans,ensure_ascii=False)],context='replay')
                cd.save(p,got)
                col=rd(D+'/color.json'); apr=col.pop('approved',None); [col.pop(x,None) for x in cd.UNREAD_KEYS]
                sp=rd(C+'/cover-spec.json'); off=[(o.get('coverTest') or {}).get('artwork',{}).pop('offered',None) for o in sp['options']]
                res.append(dict(issues=iss,color=col,approved=sorted({x.upper() for x in apr or []}),spec=sp,offered=[sorted(x or []) for x in off],
                    slides=rd(D+'/carousel.json'),briefs=slide_build.briefs(p),leader=leaders.strategy(cd.ROOT/D)[0]))
        finally:
            shutil.rmtree(D); shutil.move(K+'/d',D); shutil.rmtree(C,ignore_errors=True); had and shutil.move(K+'/c',C)
    a,b=res; diff=[k for k in a if a[k]!=b[k]]; tot+=1; same+=not diff
    print(p,'identical' if not diff else 'differs: '+', '.join(diff))
    for k in diff:
        if k=='approved': print('    only before',sorted(set(a[k])-set(b[k])),'only after',sorted(set(b[k])-set(a[k])))
        if k=='offered': print('    lengths',[len(x) for x in a[k]],[len(x) for x in b[k]])
        if k=='slides': print('    ',[ (i+1,[q for q in set(x)|set(y) if x.get(q)!=y.get(q)]) for i,(x,y) in enumerate(zip(a[k]['slides'],b[k]['slides'])) if x!=y][:8])
        if k in('leader','issues'): print('    ',a[k],b[k])
print(same,'of',tot,'identical')
