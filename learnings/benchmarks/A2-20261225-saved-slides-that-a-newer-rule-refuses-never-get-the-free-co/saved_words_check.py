"""saved_words_check.py <disposable checkout> <out.json>: the actual saved slide words of every failed build, through `slide_build.py check`.
It overwrites the posts in that checkout. Fetch the commits named in studio/benchmarks/failed-builds.json first; no paid call, no network after that"""
import json,sys,subprocess,shutil,tarfile,io,os
from pathlib import Path
W=Path(sys.argv[1]); os.chdir(W); sys.path.insert(0,str(W/'engine'))
import replay_history as rh
rows=json.loads((W/'studio/benchmarks/failed-builds.json').read_text())['builds']
out={}
for r in rows:
    if not r['testable'] or r['stage'] in ('readiness','market','selection','facts','plan','slides'): continue
    if len(sys.argv)>3 and sys.argv[3] not in r['id']: continue
    try: d=rh.lay(r,W)
    except SystemExit as e: out[r['id']]={'err':str(e)[:200]}; continue
    p=subprocess.run([sys.executable,'-W','ignore','engine/slide_build.py','check',r['slug']],capture_output=True,text=True,env={**os.environ,'REQ':'history'})
    spec=json.loads((d/'carousel.json').read_text())
    out[r['id']]={'rc':p.returncode,'lines':[x for x in p.stdout.splitlines()],'err':p.stderr[-300:] if p.returncode not in(0,3) else '','slides':[{k:s.get(k) for k in('kicker','heading','dek','block','copy','bullets','items','rows','who','fact')} for s in spec['slides']]}
Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,indent=1))
print(len(out),sum(v.get('rc')==0 for v in out.values()),sum(v.get('rc')==3 for v in out.values()),[k for k,v in out.items() if v.get('err')])
