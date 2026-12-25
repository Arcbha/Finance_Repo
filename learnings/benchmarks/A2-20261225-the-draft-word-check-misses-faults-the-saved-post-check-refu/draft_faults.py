"""the 17 replay faults read by the draft check alone; a second pass with the single check"""
import sys,json; from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine'))
import slide_build as S, copy_contract as K, carousel_replay as C
def by(fn):
    keep=K.read
    def read(spec,nums,pack,advice=False):
        return [K.finding(n,spec['slides'][n-1],x) for n in nums for x in fn(spec,n,pack)]
    K.read=read
    try: return C.faults()
    finally: K.read=keep
draft=by(lambda sp,n,p:S.check_all(sp,[n],p,S.layouts()).get(n,[]) if sp['slides'][n-1].get('type')!='end' else [])
one=C.faults()
W=getattr(S,'faults_of',None); w=by(lambda sp,n,p:W(sp,[n],p,S.layouts()).get(n,[])) if W else [(a,b,'-') for a,b,_ in one]
for (i,r,a),(_,_,b),(_,_,c) in zip(draft,one,w): print(f"{r:22} {i[:60]:60} draft: {'caught' if not a else a[:60]:62} contract: {'caught' if not b else b[:40]}  writer: {c or 'caught'}")
