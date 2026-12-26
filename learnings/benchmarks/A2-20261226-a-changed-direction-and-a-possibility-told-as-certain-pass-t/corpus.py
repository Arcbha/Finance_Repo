"""true lines: every field of finished slides, of older posts, and of raw drafts saved in .paid-calls.json"""
import sys,json,re,os
from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine')); os.chdir(R)
import slide_build as S, claims as C
import hashlib
aside=lambda slug:int(hashlib.md5(("k"+slug).encode()).hexdigest(),16)%2==0
out=[]
def add(kind,slug,n,s,rows,pack):
    refs=[r.get('text') or '' for r in rows]+[str(s.get('fact') or '')]
    told=refs+[str(r.get(x) or '') for r in rows for x in('why','background','compare')]
    for k in("heading","dek","rows","items","bullets","copy"):
        t=C.field_text(s.get(k)) if s.get(k) else ''
        if t: out.append(dict(kind=kind,slug=slug,n=n,k=k,text=t,told=told,every=[r.get('text') or '' for r in pack.values()],heading=str(s.get('heading') or ''),aside=aside(slug),beside=[C.field_text(s.get(o)) for o in ('heading','dek','rows','items','bullets','copy') if o!=k and s.get(o)]))
def slides_in(x):
    if isinstance(x,str):
        t=x.strip()
        if t[:1] in '{[' or '```' in t:
            try: yield from slides_in(json.loads(re.sub(r'^```\w*|```$','',t).strip()))
            except Exception: pass
    elif isinstance(x,dict):
        if isinstance(x.get('heading'),str) and isinstance(x.get('dek'),str) : yield x
        for v in x.values(): yield from slides_in(v)
    elif isinstance(x,list):
        for v in x: yield from slides_in(v)
for p in sorted((R/'studio/carousels').glob('*/carousel.json')):
    slug=p.parent.name
    try: spec=json.load(open(p))
    except Exception: continue
    has=(p.parent/'facts.json').is_file(); pack=S.facts(slug) if has else {}
    for n,s in enumerate(spec.get('slides') or [],1):
        if s.get('type')=='end': continue
        if has:
            rows=[pack[c] for c in S.cites(s) if c in pack]
            if rows: add('finished',slug,n,s,rows,pack)
        elif len(str(s.get('fact') or ''))>30:
            F={i:{'text':C.bare(x.get('fact'))} for i,x in enumerate(spec['slides']) if x.get('fact')}
            add('older',slug,n,s,[],F)
for f in sorted((R/'studio/carousels').glob('*/.paid-calls.json')):
    slug=f.parent.name
    if not (f.parent/'facts.json').is_file(): continue
    pack=S.facts(slug); p=json.load(open(f)); r=p if isinstance(p,list) else p.get('calls',p); seen=set()
    cite={n:S.cites(s) for n,s in enumerate(json.load(open(f.parent/'carousel.json'))['slides'],1)} if (f.parent/'carousel.json').is_file() else {}
    for x in (r if isinstance(r,list) else r.values()):
        for s in slides_in(x.get('reply') if isinstance(x,dict) else None):
            c=[c for c in (S.cites(s) or []) if c in pack] or [c for c in ([str((s.get('answers') or {}).get('fact'))] if isinstance(s.get('answers'),dict) else []) if c in pack]
            key=json.dumps([s.get('heading'),s.get('dek'),s.get('copy'),s.get('bullets'),s.get('rows')])
            if not c or key in seen: continue
            seen.add(key); add('draft',slug,s.get('n'),s,[pack[i] for i in c],pack)
import collections
print(collections.Counter(x['kind'] for x in out),{k:len({x['slug'] for x in out if x['kind']==k}) for k in('finished','older','draft')})
json.dump(out,open('/tmp/tt/corpus.json','w'),ensure_ascii=False)
w=[x for x in out if re.search(r'(?i)\bwill\b',x['text'])]
print(len(w),'fields with will; no will/shall in told',sum(not re.search(r'(?i)\b(will|shall)\b',' '.join(x['told'])) for x in w))
for x in w:
    if not re.search(r"(?i)\b(will|shall)\b",' '.join(x['told'])): print(x['kind'][:3],x['slug'],x['n'],x['k'],'|',' '.join(y for y in re.split(r'(?<=[.!?])\s+|\n',x['text']) if 'will' in y.lower())[:190],'|| ',' / '.join(x['told'])[:260])
