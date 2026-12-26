"""every saved cover option through today's settle(): which words still get a box over the picture (free, nothing written)"""
import sys,json,glob,io,contextlib
from pathlib import Path
sys.path.insert(0,'engine')
import cover_build as cb
R=Path('.').resolve(); n=0; out=[]
for f in sorted(glob.glob('studio/posters/*-2026-12-*-cover/cover-spec.json')):
    d=Path(f).parent
    try: spec=json.loads(Path(f).read_text()); color=json.loads((d/'color.json').read_text())
    except Exception as e: continue
    for o in spec.get('options') or []:
        art=[p for p in (d/f"assets/seedream/option-{o['id']}.png",) if p.is_file()]
        if not art: continue
        n+=1; o=json.loads(json.dumps(o)); (o.get('art') or {}).pop('shift',None)
        try: notes=cb.settle(o,cb.placed(art[0],(o.get('art') or {}).get('position','50% 50%')),color)
        except Exception as e: print('ERR',d.name,o['id'],repr(e)[:90]); continue
        b=[k for k in('label','claim','dek') if (o.get(k) or {}).get('plate')]
        if b: print(d.name,o['id'],'chosen' if spec.get('chosen')==o['id'] else '-',b,[x[-90:] for x in notes])
print(n,'options')
