import sys,json,glob;sys.path.insert(0,'engine')
import fact_pack as fp
from pathlib import Path
out={}
for f in sorted(glob.glob('studio/carousels/*/facts.json')):
    s=f.split('/')[2]
    try: rows=json.load(open(f)).get('facts') or []; t=fp.source_texts(s)
    except Exception: continue
    if not t or not rows: continue
    ask=[{**{k:v for k,v in r.items() if k in('id','who','why','background','compare')},'text':r.get('asked') or r.get('text'),'sources':r.get('sources') or r.get('cited') or []} for r in rows]
    try: got=fp.check(ask,t,True,dates=True)
    except Exception as e: print(s,e); continue
    for r in got: out[f"{s} {r['id']}"]=[r['status'],r['reason'],r['text']]
json.dump(out,open(sys.argv[1],'w'),indent=1,ensure_ascii=False)
from collections import Counter
print(len(out),Counter((v[0],v[1]) for v in out.values()))
