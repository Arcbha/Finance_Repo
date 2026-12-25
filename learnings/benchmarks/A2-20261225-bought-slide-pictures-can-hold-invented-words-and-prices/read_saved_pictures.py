import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import os; os.environ['OMP_THREAD_LIMIT']='1'
from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
import picture_lettering as P
def f(p): return p,P.words(p)
if __name__=='__main__':
    ps=sorted(str(p) for p in Path(sys.argv[1]).glob('studio/carousels/*2026-12-*/assets/seedream/*.png'))
    with ProcessPoolExecutor(4) as ex:
        R=list(ex.map(f,ps))
    print(len(R),'pictures',len({p.split('/')[-4] for p,_ in R}),'posts',sum(bool(w) for _,w in R),'flagged')
    for p,w in R:
        if w: print(p.split('/')[-1],'|',', '.join(w))
