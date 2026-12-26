import sys,json,re,glob,os;sys.path.insert(0,'engine')
import base_told as B, slide_build as S, claims as C
n=0;hits=0
for p in sorted(glob.glob('studio/carousels/*/facts.json')):
    slug=p.split('/')[-2]
    if not os.path.isfile(f'studio/carousels/{slug}/carousel.json'): continue
    pack=S.facts(slug);sl=json.load(open(f'studio/carousels/{slug}/carousel.json'))['slides']
    for i,s in enumerate(sl,1):
        if s.get('type')=='end': continue
        rows=[pack[c] for c in S.cites(s) if c in pack]
        if not rows: continue
        n+=1; L={k:C.field_text(s.get(k)) for k in('heading','dek','rows','items','bullets','copy') if s.get(k)}
        for k,y in B.missing(L,[r.get('text') or '' for r in rows]+[str(r.get('compare') or '') for r in rows]): hits+=1; print(slug,i,k,'|',y[:240],'||',str(L)[:400])
print(n,'slides',hits,'lines')
print('--- cover')
for p in sorted(glob.glob('studio/carousels/*/facts.json')):
    slug=p.split('/')[-2]
    if not os.path.isfile(f'studio/carousels/{slug}/carousel.json'): continue
    pack=S.facts(slug);sl=json.load(open(f'studio/carousels/{slug}/carousel.json'))['slides']
    T=[{k:C.field_text(s.get(k)) for k in('title','heading','dek','rows','items','bullets','copy') if s.get(k)} for s in sl if s.get('type')!='end']
    f=lambda n:[pack[c].get(x) or '' for c in S.cites(sl[n-1]) if c in pack for x in('text','compare')]
    for y in B.cover(T,f(1)): print(slug,y,T[0])
