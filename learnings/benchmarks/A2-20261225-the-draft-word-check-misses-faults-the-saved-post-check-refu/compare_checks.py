"""compare_checks.py <repo> : every saved post (actual saved words) read three ways: the draft check before (slide_build.own_checks, or check_all on
an engine without it), the draft check after (check_all) and the saved-post check (copy_contract.slide_lines). Lists what each has alone, by rule"""
import sys,json,re,collections; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine'))
import slide_build as S, copy_contract as K
bare=lambda x: re.sub(r"^slide \d+: ","",x)
HAS={p.parent.name for p in (R/'studio/carousels').glob('*/facts.json')}
old=getattr(S,'own_checks',S.check_all)
def post(p):
    slug=p.parent.name; out=[]; spec=json.loads(p.read_text()); spec.setdefault('slug',slug); pack=S.facts(slug)
    for n,s in enumerate(spec['slides'],1):
        if n==1: continue
        end=s.get('type')=='end'
        a,b=[set() if end else set(map(bare,f(spec,[n],pack,S.layouts()).get(n,[]))) for f in (old,S.check_all)]
        c=set(map(bare,K.slide_lines(spec,n,pack)))
        for k,xs in (('slide',['-']),('lost',a-b),('new in draft',b-a),('saved only',c-b)):
            for x in xs: out.append((slug,n,k,'' if k=='slide' else ('end ' if end else '')+K.finding(n,s,x)['rule'],x))
    return out
if __name__=='__main__':
    P=sorted((R/'studio/carousels').glob('*/carousel.json'))
    with ProcessPoolExecutor(4) as ex: X=[y for z in ex.map(post,P) for y in z]
    for nm,f in (('posts with their own fact file',lambda s:s in HAS),('older posts, no fact file',lambda s:s not in HAS)):
        Y=[x for x in X if f(x[0])]; print('##',nm,len({x[0] for x in Y}),'posts',sum(x[2]=='slide' for x in Y),'slides')
        for k in ('lost','new in draft','saved only'): print('  ',k,sum(x[2]==k for x in Y),'lines on',len({x[:2] for x in Y if x[2]==k}),'slides',dict(collections.Counter(x[3] for x in Y if x[2]==k)))
    for x in X:
        if x[0] in HAS and x[2]!='slide': print(x[0],x[1],'|',x[2],'|',x[3],'|',x[4][:150])
