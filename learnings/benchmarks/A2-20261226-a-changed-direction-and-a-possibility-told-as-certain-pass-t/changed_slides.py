"""real slides of saved posts, one detail changed, through the whole slide check"""
import sys,json,copy,collections,time
from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine')); sys.path.insert(0,str(Path(__file__).resolve().parent))
import os; OUT=os.path.abspath(sys.argv[2]) if len(sys.argv)>2 else ''; os.chdir(R)
import slide_build as S, mutate as M
from concurrent.futures import ProcessPoolExecutor
def spots(s):
    for k in ('heading','dek'):
        if isinstance(s.get(k),str): yield (k,)
    for k in ('copy','items','bullets'):
        for i,x in enumerate(s.get(k) or []):
            if isinstance(x,str): yield (k,i)
    for i,r in enumerate(s.get('rows') or []):
        if isinstance(r,dict):
            for f in ('name','value'):
                if isinstance(r.get(f),str): yield ('rows',i,f)
def get(s,p):
    for k in p: s=s[k]
    return s
def put(s,p,v):
    for k in p[:-1]: s=s[k]
    s[p[-1]]=v
def one(job):
    slug,n=job; spec=json.load(open(R/'studio/carousels'/slug/'carousel.json')); pack=S.facts(slug); al=S.layouts(); out=[]
    s=spec['slides'][n-1]
    try: base=set(S.check_all(spec,[n],pack,al).get(n,[]))
    except Exception as e: return [{'slug':slug,'n':n,'err':repr(e)}]
    for p in spots(s):
        t=get(s,p); 
        for k,m in M.mutants(t.replace('*','')):
            c=copy.deepcopy(spec); put(c['slides'][n-1],p,m)
            new=[x for x in S.check_all(c,[n],pack,al).get(n,[]) if x not in base]
            out.append({'slug':slug,'n':n,'where':p[0],'kind':k,'true':t,'wrong':m,'caught':new[:3]})
    return out
if __name__=='__main__':
    jobs=[]
    for p in sorted((R/'studio/carousels').glob('*/carousel.json')):
        if (p.parent/'facts.json').is_file() and (p.parent/'sources.json').is_file():
            sl=json.load(open(p)).get('slides') or []
            jobs+=[(p.parent.name,n) for n,s in enumerate(sl,1) if s.get('type') not in('end','cover') and (s.get('cite'))]
    t=time.time(); res=[]
    print(len(jobs),'slides',flush=True)
    with ProcessPoolExecutor(4) as ex:
        for o in ex.map(one,jobs): res+=o
    json.dump(res,open(OUT,'w'),ensure_ascii=False)
    print(round(time.time()-t),'s',len(res),[x for x in res if 'err' in x][:3])
    K=collections.defaultdict(lambda:[0,0])
    for x in res:
        if 'err' in x: continue
        K[x['kind']][0]+=1; K[x['kind']][1]+=not x['caught']
    for k,v in sorted(K.items()): print(f'{k:38} passed {v[1]}/{v[0]}')
