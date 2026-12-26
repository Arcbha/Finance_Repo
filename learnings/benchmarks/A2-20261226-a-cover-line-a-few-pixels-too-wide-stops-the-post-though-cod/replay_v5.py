import json,sys,os
os.chdir(sys.argv[1]);sys.path.insert(0,'engine')
import creative_director as cd
cd.record=lambda *a,**k:None
S='midday-2026-12-26-v5'
rs=[r for r in json.load(open(f'studio/carousels/{S}/.paid-calls.json')).values() if r['step']=='creative']
reps=[r['refused_reply'] if isinstance(r['refused_reply'],str) else r['refused_reply'][0] for r in rs]
got,iss,calls,rows=cd.direct(S,write=False,replies=reps,context='replay')
print(calls,iss,[r.get('normalized') for r in rows])
if got: print(json.dumps(got['cover_spec']['options'][0]['dek']))
