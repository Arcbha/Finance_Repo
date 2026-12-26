import sys,json,shutil;sys.path.insert(0,'engine')
from datetime import datetime
import edition_clock as ck,fact_pack,edition_flow as ef,trial_facts,article
trial_facts.run=lambda *a,**k:"FACTS DONE (stub)"
m=json.load(open('studio/benchmarks/milestone-v2.json'))
for S in ('midday-2026-12-26-v8','midday-2026-12-26-v9'):
    for when in ("2026-12-26T21:30:00+05:30","2026-12-27T11:00:00+05:30"):
        d=ef.folder(S); shutil.rmtree(d,ignore_errors=True); d.mkdir(parents=True)
        c=ck.context(S,datetime.fromisoformat(when))
        sub={"subject":"","urls":[m['links'][S]],"session":{},"angle":"","figures":[],"note":"","lens":"","title":"","ticker":""}
        why=ef.thin(S,sub); r=json.loads((d/'sources.json').read_text())[0]
        print(S,when[:10],'cutoff',c['data_cutoff'][11:16],'|',why or 'used','|',r['ok'],r.get('published'),r.get('words'),'|',ck.line(S)[-110:])
    shutil.rmtree(d)
