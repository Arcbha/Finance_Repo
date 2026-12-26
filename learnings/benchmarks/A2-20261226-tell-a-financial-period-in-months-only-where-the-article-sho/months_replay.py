"""every saved post with a facts pack: its saved facts get their months as a new build would write them, then its saved slides are read and mended"""
import sys,json,glob,io,re,contextlib
from pathlib import Path
sys.path.insert(0,'engine')
import slide_build as sb, period_words as pw, settle_words as sw, fact_pack, clear_copy
posts=ch=codes=noted=0; al=sb.layouts()
for f in sorted(glob.glob('studio/carousels/*/carousel.json')):
    slug=f.split('/')[2]; spec=json.load(open(f))
    if not (Path(f).parent/'facts.json').is_file(): continue
    with contextlib.redirect_stdout(io.StringIO()): pack=sb.facts(slug)
    posts+=1; texts=fact_pack.source_texts(slug); nums=list(range(2,len(spec['slides'])))
    look=lambda n:[*sb.check_all(spec,[n],pack,al).get(n,[]),*(clear_copy.read(spec['slides'],pack,[n],slug).get(n,[]) if clear_copy.on(slug) else [])]
    b0={n:look(n) for n in nums}; old={k:r['text'] for k,r in pack.items()}
    for k,r in pack.items():
        if r.get('status')=='OK': codes+=bool(pw.CODE.search(old[k]))
    pw.note(list(pack.values()),texts)
    for k,r in pack.items():
        if r['text']!=old[k]: noted+=1; print(slug,k,'FACT',r['text'][:230])
        elif r.get('status')=='OK' and pw.CODE.search(old[k]): print('  no evidence',slug,k,pw.CODE.search(old[k])[0],'|',old[k][:110])
    for s in spec['slides']:
        for k,r in pack.items():
            if r['text']!=old[k] and s.get('fact'): s['fact']=s['fact'].replace(old[k],r['text'])
    for n in nums:
        if x:=sw.opened(b0[n],look(n)): print('  NEW FROM FACT',slug,n,x)
    for x in pw.apply(spec,nums,look): ch+=1; print(slug,'SLIDE',x)
    for n in nums:
        if x:=sw.opened(b0[n],look(n)): print('  NEW FINDING',slug,n,x)
print(posts,'posts',codes,'facts with a code',noted,'told in months',ch,'slide lines changed')
