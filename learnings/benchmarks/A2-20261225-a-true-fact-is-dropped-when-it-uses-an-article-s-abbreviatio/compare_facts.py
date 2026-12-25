import sys,json,glob,re;sys.path.insert(0,'engine')
from pathlib import Path
import fact_pack as fp, fig_meaning as fm
new=fm.plain_short_forms;seen={};n=facts=0;texts={}
for base in ['ENGINE_CHECKOUT/studio/carousels/*','SAVED_STATE/*/studio/carousels/*']:
    for d in sorted(glob.glob(base)):
        d=Path(d)
        if not (d/'facts.json').is_file(): continue
        fp.folder=lambda s,d=d:d
        try: src=fp.source_texts(d.name);rows=json.loads((d/'facts.json').read_text())['facts']
        except Exception: continue
        for r in rows:
            t=fm.rupees(r.get('text') or '')
            for s,x in (src or {}).items():
                k=(t,hash(x))
                if k in seen: continue
                seen[k]=1
                if hash(x) not in texts: texts[hash(x)]=new(x)
                hit=[w for w in texts[hash(x)] if re.search(rf"\b{w}s?\b",t)]
                if not hit: continue
                n+=1;fm.plain_short_forms=lambda _:();a=bool(fm.backs(t,x,fp.NOT_FIGURES));fm.plain_short_forms=new;b=bool(fm.backs(t,x,fp.NOT_FIGURES))
                print(a,'->',b,hit,d.name,t[:170])
print(len(seen),'pairs',len(texts),'articles',n,'where the fact uses such letters; articles with some',sum(1 for v in texts.values() if v))
