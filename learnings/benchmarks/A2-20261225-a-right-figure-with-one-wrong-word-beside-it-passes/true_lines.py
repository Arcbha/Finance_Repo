"""alarms on true lines: every saved OK fact against its own articles, every slide field against its cited facts"""
import sys,json; from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine'))
import fact_pack as F, slide_build as S, meaning_words as W, claims as C
nf=af=ns=as_=0
for p in sorted((R/'studio/carousels').glob('*/facts.json')):
    slug=p.parent.name; y=2026
    if (p.parent/'sources.json').is_file():
        T=F.source_texts(slug)
        for r in json.load(open(p)).get('facts',[]):
            if not isinstance(r,dict) or r.get('status')!='OK': continue
            arts=[T[s] for s in dict.fromkeys([*(r.get('verified_in') or []),*(r.get('sources') or [])]) if s in T]
            w=[x for a in arts for x in W.near(r['text'],a)]
            if not w: continue
            nf+=1; a=W.swapped(r['text'],w,y,whole=arts)
            if a: af+=1; print('FACT',slug,r['id'],a,'|',r['text'][:190])
    if (p.parent/'carousel.json').is_file():
        spec=json.load(open(p.parent/'carousel.json')); pack=S.facts(slug)
        for n,s in enumerate(spec['slides'],1):
            rows=[pack[c] for c in S.cites(s) if c in pack]
            if s.get('type')=='end' or not rows: continue
            refs=[str(r.get(k) or '') for r in rows for k in('text','why','background','compare')]+[str(s.get('fact') or '')]
            for k in("heading","dek","rows","items","bullets","copy"):
                t=C.field_text(s.get(k))
                if not t: continue
                ns+=1; a=W.swapped(t,refs,y,slide=True,head=k in('heading','rows'),table=[r['text'] for r in pack.values()])
                if a: as_+=1; print('SLIDE',slug,n,k,a,'|',t[:190],'||',' / '.join(r['text'][:150] for r in rows))
print(f'facts {af}/{nf}  slide fields {as_}/{ns}')
