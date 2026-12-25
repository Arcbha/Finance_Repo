"""Letters a post prints though its own facts spell them out, and neither that slide nor an earlier one does.
Run from the repo root. Actual saved posts, no paid call. The last column: did a saved paid review call the letters unexplained?"""
import json,glob,re,sys
from pathlib import Path
import collections
FULL=re.compile(r"((?:[A-Za-z][\w'’-]*[ -]){1,6})\(([A-Z][A-Z&]{1,6})s?\)")
HOUSE=set("NSE BSE SEBI RBI IPO GDP US UK AI CEO MD USD FY".split())
def words(s):
    out=[s.get(k) for k in('heading','title','dek','text','line','caption')]+list(s.get('copy') or [])+[b if isinstance(b,str) else ' '.join(map(str,b.values())) for b in s.get('bullets') or []]
    out+=[' '.join(str(v) for v in r.values()) for r in s.get('rows') or [] if isinstance(r,dict)]
    return ' '.join(str(x) for x in out if x)
n=hit=told=0; by=collections.Counter()
for p in sorted(Path('studio/carousels').glob('*-2026-12-*/carousel.json')):
    d=p.parent
    if not (d/'notes.md').is_file() and not (d/'facts.md').is_file(): continue
    try: S=json.loads(p.read_text())['slides']
    except Exception: continue
    facts=' '.join((d/f).read_text() for f in('notes.md','facts.md') if (d/f).is_file()); n+=1
    full={}
    for m in FULL.finditer(facts):
        w=re.findall(r"[A-Za-z]+",m[1]); L=m[2].replace('&','')
        k=len(L)
        if len(w)>=2 and w[-1][0].upper()==L[-1] and any(x[0].upper()==L[0] for x in w[-k-1:]): full.setdefault(m[2],w[-1].lower())
    rev=(d/'steps.jsonl').read_text() if (d/'steps.jsonl').is_file() else ''
    seen='';done=set()
    for i,s in enumerate(S,1):
        t=words(s); seen+=' '+t.lower()
        for a,last in full.items():
            if a in HOUSE or a in done or not re.search(rf"\b{re.escape(a)}s?\b",t): continue
            done.add(a)
            if not re.search(rf"\b{re.escape(last)}",seen) and not re.search(rf"\b{re.escape(a)}s?\b\s*(?:\(|,| is | are |—)",t):
                hit+=1; r=bool(re.search(rf"{re.escape(a)}[^\"]{{0,160}}(?:never|not|un)[ -]?(?:expanded|explained)",rev)); told+=r; by[a]+=1
                print(d.name,'slide',i,a,'REVIEW SAID SO' if r else '')
print(n,'posts',hit,'letters printed without their words;',told,'named by a saved review;',dict(by))
