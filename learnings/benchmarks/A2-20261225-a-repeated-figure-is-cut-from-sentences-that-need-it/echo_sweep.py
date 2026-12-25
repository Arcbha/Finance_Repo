"""Runs slide_build.heading_echo on every saved slide and prints each line it changes. Run from the repository root; no paid call.
Actual saved words. Older posts were not all built through this stage, so this measures exposure, not printed faults."""
import sys,json,glob,copy;sys.path.insert(0,'engine')
import slide_build as b
n=ch=0;out=[]
for p in sorted(glob.glob('studio/carousels/*/carousel.json')):
    try: S=json.load(open(p)).get('slides',[])
    except Exception: continue
    for i,s in enumerate(S,1):
        if not isinstance(s,dict) or not isinstance(s.get('copy'),list): continue
        n+=1; t=copy.deepcopy(s)
        try: b.heading_echo(t)
        except Exception as e: out.append((p.split('/')[2],i,'ERR',str(e))); continue
        if t.get('copy')!=s['copy']: ch+=1; out.append((p.split('/')[2],i,s['copy'],t['copy']))
print(n,'slides',ch,'changed')
[print(x) for x in out]
