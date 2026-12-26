"""what the present second look and the short one would send, for every saved recheck's slides, and whether the short one still holds
every fact the reviewer named. Reads saved files, no calls."""
import json,re,sys,statistics as st,contextlib,io
from pathlib import Path
sys.path[:0]=['engine',str(Path(__file__).resolve().parent)]
import recheck as R,small_review,short_recheck as Q,cold_read
from named import rows
TOK=2.7
def size(m): return sum(len(x['text'])/TOK+sum(small_review.picture_tokens(R.ROOT/i['path']) for i in x['images']) for x in m)
out=[];lost=[];seen=set();show=len(sys.argv)>1
import sameness; sameness.brief=lambda s:None
for p,r,j,a in rows():
    if not a: continue
    d=R.ROOT/'studio/carousels'/p; spec=json.load(open(d/'carousel.json')); N=len(spec['slides'])
    dk=a.get('desk') or {}
    ch=sorted({x.get('slide') for k in('figures','fixes','clearer') for x in dk.get(k) or [] if isinstance(x,dict)}|{x.get('slide') for x in a.get('confusions') or []})
    ch=[c for c in ch if isinstance(c,int) and 0<c<=N]
    if not ch: print('no slide named',p,r['at'][5:16]);continue
    job={'changed':ch,'own':[],'pictures':[],'old':json.load(open(d/'cold-read.json'))}
    try: t=R.parts(p,job,True)
    except Exception as e: print('skip',p,repr(e)[:90]);continue
    m=[{"text":x,"images":[{"label":l,"path":str(q.relative_to(R.ROOT))} for l,q in s if q.is_file()]} for x,s in t]
    m=small_review.shrink(m,d/'cold-read'); n=Q.messages(p,m,job)
    A,B=size(m),size(n); pk=n[1]['text'].partition(Q.MARK)[2]
    full=m[1]['text'].partition(Q.MARK)[2]
    for x in dk.get('figures') or []:
        for k in re.findall(r'\bF\d+',str(x.get('fact'))):
            if f'- {k}:' in full and f'- {k}:' not in pk: lost.append((p,r['at'][5:16],ch,x))
    for x in (dk.get('fixes') or [])+(dk.get('clearer') or []):
        miss=Q.figures(json.dumps(x.get('set') or x.get('change'),ensure_ascii=False))-Q.figures(n[0]['text'])-Q.figures(pk)
        if miss & Q.figures(full): lost.append((p,r['at'][5:16],'words',miss&Q.figures(full),x))
    out.append((A,B,p,r['at'][5:16],ch))
    if show and p==sys.argv[1]: print(n[1]['images'],n[1]['text']);break
for x in out: print(round(x[0]),round(x[1]),*x[2:])
print(len(out),'median saved input',round(st.median(a-b for a,b,*_ in out)),'one slide',round(st.median(a-b for a,b,*x in out if len(x[2])==1)),'from',round(st.median(a for a,*_ in out)))
print('named by the reviewer, missing in the short pack:',len(lost)); [print(' ',*x) for x in lost]
