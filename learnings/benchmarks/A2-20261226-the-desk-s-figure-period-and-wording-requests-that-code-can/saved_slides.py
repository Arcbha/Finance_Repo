import sys,json,glob,re,os,subprocess;sys.path.insert(0,'engine')
import slide_build as S, claims as C, desk_asks as D
H={'midday-2026-12-17-v3','evening-2026-12-18-v2','midday-2026-12-26-v2'}
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
K=('title','heading','sub','dek','rows','items','bullets','copy');n=0;seen=set()
def lines(s): return [y for k in K if s.get(k) for y in C.field_text(s.get(k)).split('\n')]
for p in sorted(glob.glob('studio/carousels/*/facts.json')):
    d=os.path.dirname(p);slug=os.path.basename(d)
    if slug in H: continue
    pack=S.facts(slug); now=True
    for h in ['HEAD',*g('log','--all','--format=%h','--',d+'/carousel.json').split()]:
        try: sl=json.loads(g('show',f'{h}:{d}/carousel.json'))['slides']
        except Exception: continue
        for i,s in enumerate(sl,1):
            if s.get('type')=='end': continue
            key=(slug,json.dumps(lines(s)))
            if key in seen: continue
            seen.add(key); n+=1
            for y in D.problems(lines(s),[pack[c].get('text') for c in S.cites(s) if c in pack],pack): print('NOW ' if h=='HEAD' else 'old ',slug,i,y[:170],'||',' | '.join(lines(s))[:230])
print(n,'slide versions')
