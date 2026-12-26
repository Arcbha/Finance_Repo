import sys;sys.path.insert(0,'engine')
import editorial_coordinator as ec,claims as C,line_way as L
hits={}
import inspect
o1,o2=L.turned,L.promised
def w(f):
    def g(t,*a,**k):
        r=f(t,*a,**k)
        for x in r: hits.setdefault(x,t)
        return r
    return g
L.turned,L.promised=w(o1),w(o2)
n=0
for run in sorted(ec.BENCH.rglob("responses")):
    try: r=ec.regression(run.parent); n+=len(r)
    except Exception as e: print(run,e)
print(n,'replays')
for x,t in hits.items(): print('-',x[:200],'||',t[:260].replace('\n',' / '))
