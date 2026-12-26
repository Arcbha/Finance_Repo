"""Run from the root of a DISPOSABLE checkout (it swaps post folders). Puts the desk's finished words of every saved look since 25 December
through repair_round.print_reviewer_words, on the slides as they were. argv: out.json [slug part]"""
import sys,json,re,subprocess,copy,io,contextlib,os
from pathlib import Path
sys.path.insert(0,'engine')
import repair_round as rr, slide_build, cold_read, post_state
post_state.standing=lambda d,rec:rec
FROM=os.environ.get('FROM','FETCH_HEAD'); run=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True)
nz=lambda x:re.sub(r'[^a-z0-9₹% ]','',re.sub(r'[’\']','',str(x).lower()))
def sees(spec,m,only):
    ok=tot=0
    for q in m.get('confusions') or []:
        n=q.get('slide')
        if n not in only or 'icture' in str(q['line'])[:12]: continue
        t=nz(json.dumps({k:v for k,v in spec['slides'][n-1].items() if k in('kicker','heading','dek','copy','items','bullets','rows','caption','title','line','cta')},ensure_ascii=False))
        tot+=1; w=[x for x in nz(q['line']).split() if len(x)>2]; ok+=sum(x in t for x in w)>=.9*len(w)
    return ok,tot
out=[]
for p,L in json.load(open('/tmp/first.json')):
    if len(sys.argv)>2 and sys.argv[2] not in p: continue
    d=Path('studio/carousels')/p
    C=[l.split(' ') for l in run('log',FROM,'--reverse','--format=%h %ct','--',f'{d}/carousel.json').stdout.split('\n') if l]
    import datetime as D
    specs=[]
    for h,t in C:
        try: specs.append((h,int(t),json.loads(run('show',f'{h}:{d}/carousel.json').stdout)))
        except ValueError: pass
    calls=json.loads(run('show',f'{FROM}:{d}/.paid-calls.json').stdout); chain=[]
    for i,(at,step,req,m) in enumerate(L):
        desk=m.get('desk') or {}; only={f['slide'] for k in('fixes','clearer') for f in desk.get(k) or [] if f.get('set') and f['slide']!=1}
        if not only: continue
        T=D.datetime.fromisoformat(at).timestamp(); best=None
        cand=[(h,t,s) for h,t,s in specs if len(s.get('slides') or [])>=max(only)]
        for name,t,s in cand+chain:
            ok,tot=sees(s,m,only); before=t<=T
            key=(ok,before,t if before else -t)
            if best is None or key>best[0]: best=(key,name,t,s,tot)
        if not best: print('NO STATE',p,at); continue
        key,name,t,s,tot=best; base=name.split('+')[0]
        # the post folder of that commit, with this look as the review
        run('rm','-rq','--cached',str(d)); subprocess.run(['rm','-rf',str(d)]); run('checkout',base,'--',str(d),f'studio/posters/{p}-cover'); run('checkout',base,'--',str(d))
        spec=copy.deepcopy(s); (d/'carousel.json').write_text(json.dumps(spec,ensure_ascii=False))
        (d/'cold-read.json').write_text(json.dumps({**m,'export':'x'},ensure_ascii=False))
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf):
            per={}
            for f in rr.review_findings(d,spec) or []:
                if f['owner']=='copy' and f['slide']: per.setdefault(f['slide'],[]).append(f)
            was=copy.deepcopy(spec); given=rr.finished_words(d,spec); notes,whole=rr.print_reviewer_words(d,spec,copy.deepcopy(per))
        said={int(x[1]):x[2] for x in re.finditer(r"slide (\d+): the review's own words (.*)",buf.getvalue())}
        nxt=next(((a,s2) for a,s2,_,_ in L[i+1:]),None)
        for n,patch in given.items():
            r=said.get(n,'already there'); st='refused' if r.startswith('refused') else 'part' if '; not {' in r else 'ok' if r.startswith('printed') else 'same'
            out.append(dict(post=p,at=at,step=step,slide=n,state=name,seen=f'{key[0]}/{tot}',status=st,why=r,patch=patch,was={k:v for k,v in rr.printed(was['slides'][n-1]).items()},now=rr.printed(spec['slides'][n-1]),limit=slide_build.slide_word_limit(spec['slides'][n-1]),who=was['slides'][n-1].get('who'),fact=was['slides'][n-1].get('fact'),next=nxt and [nxt[0],nxt[1],int(D.datetime.fromisoformat(nxt[0]).timestamp()-T)],asked_next=nxt and [q['line'] for q in L[i+1][3].get('confusions')or[] if q['slide']==n]))
        chain=[c for c in chain if c[1]>T-7200]; chain.append((base+'+look'+at[11:16],T+1,copy.deepcopy(spec)))
        w=copy.deepcopy(spec)
        for v in sorted((v for v in calls.values() if isinstance(v,dict) and str(v.get('step','')).startswith('repair-round') and 0<D.datetime.fromisoformat(v['at']).timestamp()-T<240),key=lambda v:v['at']):
            rep=v.get('reply') or v.get('earlier_reply')
            if isinstance(rep,list) and rep and isinstance(rep[0],dict):
                for k,x in rep[0].items():
                    if k.isdigit() and int(k)>1 and isinstance(x,dict) and x.get('set'):
                        try:
                            with contextlib.redirect_stdout(io.StringIO()): rr.one_answer(w,int(k),copy.deepcopy(per.get(int(k),[])),x['set'],slide_build.facts(p),None)
                        except Exception as e: print('writer',p,k,e)
        chain.append((base+'+writer'+at[11:16],T+2,w))
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
import collections
print(collections.Counter(x['status'] for x in out))
