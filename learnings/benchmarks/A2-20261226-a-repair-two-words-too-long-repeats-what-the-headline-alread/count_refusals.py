import json,glob,re
from collections import Counter,defaultdict
L=re.compile(r"\d+ words on the slide|words on the slide under|does not fit where|runs to \d+ lines|do not fit: the slide")
rows=[];n=0
for f in glob.glob('studio/carousels/*/stages.jsonl'):
    s=f.split('/')[2]
    for l in open(f):
        r=json.loads(l)
        if not r['stage'].startswith('repair-round'): continue
        n+=1
        for p in re.split(r"; (?=slide \d+: )",r.get('notes') or ''):
            m=re.match(r"slide (\d+): (.*)",p)
            if not m or not L.search(p): continue
            only=all(L.search(x) for x in re.sub(r'^adds: ','',m[2]).split('; '))
            rows.append((s,r['at'][:16],r['stage'],int(m[1]),'cover' if m[1]=='1' else 'slide',only,m[2][:160]))
print(n,'rewrite calls;',len(rows),'answers refused with length;',Counter((x[4],x[5]) for x in rows))
for x in rows: print(x) if x[5] else None
