# usage: free_motion_before_after.py <repo> <soft_motion.py before PR 652>
import sys,json,re,time,os,importlib.util
from pathlib import Path
sys.path.insert(0,sys.argv[1]+'/engine')
import cv2; cv2.setNumThreads(1)
def load(f,n):
    sp=importlib.util.spec_from_file_location(n,f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
def one(pd):
    pd=Path(pd); s=pd.name[:-6]; j=json.load(open(pd/'poster.json')); a=(j.get('motion') or {}).get('action')
    r={'post':s}
    for n,f in (('old',sys.argv[2]),('new',sys.argv[1]+'/engine/soft_motion.py')):
        m=load(f,'soft_'+n); t=time.time(); out=Path(f'/tmp/soft/{s}-{n}.mp4'); out.parent.mkdir(exist_ok=True)
        try: g=m.make(pd/'loop-plate.png',a,out)
        except Exception as e: g={'why':'ERR '+repr(e)[:100]}
        r[n]=g.get('why') or f"made bend {g['bend']} peak {g['peak']}"; r[n+'_kind']=str(m.kind(a)[:2]); r[n+'_t']=round(time.time()-t)
    return r
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    ps=sorted(str(p.parent) for p in Path(sys.argv[1]+'/studio/posters').glob('*-cover/loop-plate.png'))
    ps=[p for p in ps if re.search(r'2026-12-(1[6-9]|2\d)',p)]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,ps): print(r['post'],'| OLD',r['old'][:90],'| NEW',r['new'][:90],r['new_kind'],r['new_t'],flush=True)
