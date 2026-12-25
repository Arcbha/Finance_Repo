import sys; sys.path.insert(0,'engine')
import step_gaps as s, post_cost, run_report as rr
from collections import Counter
post_cost.ROOT=s.HERE; runs=post_cost.receipts(); T={}; R={}
for k,r in runs.items():
    day=str(r.get('at'))[:10]
    if day<'2026-12-22' : continue
    g=s.gaps(k,r); t=T.setdefault(day,[0,0,0,0]); t[0]+=1;t[1]+=g['receipt'];t[2]+=g['in_rows'];t[3]+=g['unexplained']
    for x in g['gaps']:
        w=x['reason'].split(':')[0] if x['reason'].startswith('worker') else x['reason']
        R.setdefault(day,Counter())[x['model']+' '+(w[:16] if w.startswith('worker') else w)]+=x['tokens'] or 0
        if day>='2026-12-24' and x['reason'].startswith('unexp'): print(k,x)
for d in sorted(T): print(d,T[d]); [print('   ',n,w) for w,n in R.get(d,Counter()).most_common()]
