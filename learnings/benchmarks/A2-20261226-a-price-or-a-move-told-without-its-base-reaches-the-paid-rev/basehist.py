import sys,json,re,glob,os,subprocess;sys.path.insert(0,'engine')
import base_told as B, slide_build as S, claims as C
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
K=('title','heading','dek','rows','items','bullets','copy');n=nc=0;seen=set();posts=set()
for p in sorted(glob.glob('studio/carousels/*/facts.json')):
    d=os.path.dirname(p);slug=os.path.basename(d);pack=S.facts(slug)
    for h in g('log','--all','--format=%h','--',d+'/carousel.json').split():
        try: sl=json.loads(g('show',f'{h}:{d}/carousel.json'))['slides']
        except Exception: continue
        T=[{k:C.field_text(s.get(k)) for k in K if s.get(k)} for s in sl if s.get('type')!='end']
        f=lambda m:[pack[c].get(x) or '' for c in S.cites(sl[m-1]) if c in pack for x in('text','compare')]
        if not T: continue
        ck=json.dumps(T,ensure_ascii=False)
        if (slug,ck) in seen: continue
        seen.add((slug,ck));nc+=1;posts.add(slug)
        for y in B.cover(T,f(1)): print('COVER',h,slug,y,'||',T[0].get('heading'),'|',T[0].get('dek','')[:80])
        for i,L in enumerate(T,1):
            k=(slug,json.dumps(L,ensure_ascii=False))
            if k in seen or not f(i): continue
            seen.add(k);n+=1
            for k2,y in B.missing(L,f(i)): print('SLIDE',h,slug,i,k2,'|',y[:200],'||',' / '.join(L.values())[:330].replace('\n',' / '))
print(n,'slide versions',nc,'post versions',len(posts),'posts')
