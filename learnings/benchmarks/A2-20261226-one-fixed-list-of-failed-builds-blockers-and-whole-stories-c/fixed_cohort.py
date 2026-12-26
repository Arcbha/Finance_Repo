"""cohort.py <base card> <card> … — one fixed list of failed builds, read on every engine: original blockers cleared and whole stories completed, apart.
A card is studio/benchmarks/history.json as committed. The list is every build of the base card."""
import json,sys
from collections import Counter
load=lambda p:json.load(open(p))
base=load(sys.argv[1]);ids=[b['id'] for b in base['builds']];posts=sorted({b['slug'] for b in base['builds']})
print(f"fixed list: {len(ids)} builds, {len(posts)} stories, from the card of engine {base['engine']}")
print('engine|card time (UTC)|cleared|earlier|open|other|review|untestable|builds finishing|stories: latest build finishes|stories: any build finishes')
for p in sys.argv[2:]:
    h=load(p);b={x['id']:x for x in h['builds']}
    if any(i not in b for i in ids): print(h['engine'],'incomplete',sum(i not in b for i in ids));continue
    r=[b[i] for i in ids];c=Counter(x['original'] for x in r);last={};anyb=set()
    for x in sorted(r,key=lambda x:x['id']):
        last[x['slug']]=bool(x['completed'])
        if x['completed']: anyb.add(x['slug'])
    print(h['engine'],h['at'][5:16],c['cleared'],c['earlier'],c['open'],c['other'],c['review'],c['outage']+c['unsaved']+c['untested'],sum(bool(x['completed']) for x in r),sum(last.values()),len(anyb),sep='|')
