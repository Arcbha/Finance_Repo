"""every saved paid read since 17 Dec: each committed version of cold-read.json, with the slide and the facts as they stood"""
import subprocess,json,sys
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
paths=sorted({x for x in g('log','--since=2026-12-15','--format=','--name-only','--','studio/carousels/*/cold-read.json').split() if x})
out=[];seen=set()
for p in paths:
    d=p.rsplit('/',1)[0]
    for h in reversed(g('log','--since=2026-12-15','--format=%H','--',p).split()):
        try: r=json.loads(g('show',f'{h}:{p}'))
        except Exception: continue
        k=(d,r.get('at'))
        if k in seen or not r.get('at'): continue
        seen.add(k)
        try: spec=json.loads(g('show',f'{h}:{d}/carousel.json'))
        except Exception: spec={}
        out.append({'slug':d.split('/')[-1],'commit':h,'rec':r,'slides':[{f:s.get(f) for f in('type','kicker','heading','title','dek','copy','rows','items','bullets','line','cta','fact','cite','who')} for s in spec.get('slides',[])]})
json.dump(out,open('/tmp/reader-rule/reads.json','w'),ensure_ascii=False)
print(len(out))
for o in out:
    r=o['rec']; print(o['slug'],r['at'][:16],r.get('model') or r.get('reader'),'score',r.get('score'),'conf',len(r.get('confusions')or[]),'rep',len(r.get('repeats')or[]),'desk',(r.get('desk') or {}).get('verdict') if isinstance(r.get('desk'),dict) else '-',len((r.get('desk') or {}).get('fixes') or []) if isinstance(r.get('desk'),dict) else '', [k for k in r if k not in('what','why','soWhat','at','score','confusions','repeats')] if o is out[-1] else '')
