"""lines of every earlier committed version of the posts with facts, not in the first corpus"""
import sys,json,subprocess,glob,os
sys.path.insert(0,'engine');import claims as C,line_way as L,slide_build as S
known={x['text'] for x in json.load(open('/tmp/tt/corpus.json'))}
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
n=0;seen=set();posts=set()
K=('heading','dek','rows','items','bullets','copy')
for p in sorted(glob.glob('studio/carousels/*/facts.json')):
    d=os.path.dirname(p);slug=os.path.basename(d);pack=S.facts(slug)
    for h in g('log','--all','--format=%H','--',d+'/carousel.json').split():
        try: sl=json.loads(g('show',f'{h}:{d}/carousel.json'))['slides']
        except Exception: continue
        for i,s in enumerate(sl,1):
            if s.get('type')=='end': continue
            rows=[pack[c] for c in S.cites(s) if c in pack]
            if not rows: continue
            told=[r.get('text') or '' for r in rows]+[str(s.get('fact') or '')]+[str(r.get(x) or '') for r in rows for x in('why','background','compare')]
            for k in K:
                t=C.field_text(s.get(k)) if s.get(k) else ''
                if not t or t in known or (slug,t) in seen: continue
                seen.add((slug,t));n+=1;posts.add(slug)
                for y in L.turned(t,told,[C.field_text(s.get(o)) for o in K if o!=k and s.get(o)])+L.promised(t,told,[r.get('text') or '' for r in pack.values()]): print('-',slug,i,k,'|',y[:230],'||',t[:200].replace('\n',' / '),'||',told[0][:200])
print(n,'new lines',len(posts),'posts')
