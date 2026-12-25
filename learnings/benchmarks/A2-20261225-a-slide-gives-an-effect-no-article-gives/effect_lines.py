import sys,json,re; from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine'))
import slide_build as S, fact_pack as F, claims as C, clear_copy as cc
EFFECT=re.compile(r"(?i),\s*(?:thus |thereby |potentially )?((?:lower|reduc|cutt|rais|boost|increas|eas|improv|hurt|help|lift|limit|weaken|strengthen|protect|threaten|squeez|driv|push)ing\b[^.;]*)")
REP=re.compile(r"(?i)\b(?:a |the |media |news )?reports?(?: said| says|ed(?:ly)?)\b|\breportedly\b|\bsources said\b|\baccording to (?:people|sources|a report)\b|\bper a report\b|\bunconfirmed\b")
e=r_=n=0
for p in sorted((R/'studio/carousels').glob('*/carousel.json')):
    slug=p.parent.name
    if not (p.parent/'facts.json').is_file(): continue
    pack=S.facts(slug); T=F.source_texts(slug) if (p.parent/'sources.json').is_file() else {}
    src=[x for t in T.values() for x in F.sentences(t)]+[' '.join(str(r.get(k) or '') for k in('text','why','background','compare')) for r in pack.values()]
    for i,s in enumerate(json.load(open(p))['slides'],1):
        if s.get('type')=='end': continue
        lines=[(k,x) for k in('heading','dek','copy','bullets','items') for x in F.sentences(C.field_text(s.get(k)))]
        n+=len(lines)
        for k,x in lines:
            m=EFFECT.search(x.replace('*',''))
            if m and T:
                w=cc.content(m[1]); best=max((len(w&cc.content(y))/max(len(w),1) for y in src),default=0)
                e+=1; print('EFFECT',slug,i,k,round(best,2),x[:150])
        told=' '.join(x for _,x in lines)
        if REP.search(told): continue
        for r in pack.values():
            if REP.search(r['text']):
                for k,x in lines:
                    sh=cc.content(x)&cc.content(r['text'])
                    if len(sh)>=3: r_+=1; print('REPORT',slug,i,k,sorted(sh),x[:120],'||',r['id'],r['text'][:160])
print(n,e,r_)
print('--- older posts')
n=h=0
for p in sorted((R/'studio/carousels').glob('*/carousel.json')):
    if (p.parent/'facts.json').is_file(): continue
    try: sl=json.load(open(p))['slides']
    except Exception: continue
    nt=p.parent/'notes.md'; src=(F.sentences(nt.read_text()) if nt.is_file() else [])+[str(s.get('fact') or '') for s in sl]
    for i,s in enumerate(sl,1):
        if s.get('type')=='end': continue
        for k in('heading','dek','copy','bullets','items'):
            for x in F.sentences(C.field_text(s.get(k))):
                n+=1; m=EFFECT.search(x.replace('*',''))
                if m:
                    w=cc.content(m[1]); best=max((len(w&cc.content(y))/max(len(w),1) for y in src),default=0)
                    h+=1; print(p.parent.name,i,k,round(best,2),x[:170])
print(n,h)
