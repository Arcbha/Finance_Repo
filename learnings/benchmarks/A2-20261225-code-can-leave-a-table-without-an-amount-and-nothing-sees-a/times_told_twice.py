"""times_told_twice.py <repo with the patch>: every saved post, the lengths of time told on two story slides"""
import json,sys; from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine')); import slide_build as S, clear_copy as c
n=0
for f in sorted(R.glob('studio/carousels/*/carousel.json')):
    n+=1; sl=json.loads(f.read_text())['slides']; r=c.spans_twice(sl[:-1],S.facts(f.parent.name))
    if r: print(f.parent.name,r)
print(n,'posts')
