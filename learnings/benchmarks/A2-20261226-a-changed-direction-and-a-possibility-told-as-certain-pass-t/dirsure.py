"""lines of real slides and facts with only the direction turned, or only a possibility told as certain, through the whole slide check
usage: dirsure.py <repo> <out.json>"""
import sys,json,copy,collections,re,hashlib,os
from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine')); sys.path.insert(0,str(Path(__file__).resolve().parent)); OUT=os.path.abspath(sys.argv[2]); os.chdir(R)
import slide_build as S
from changed_slides import spots,get,put
from mutate import swap
from concurrent.futures import ProcessPoolExecutor
FLIP=[("rose","fell"),("rises","falls"),("rise","fall"),("rising","falling"),("gained","lost"),("gains","losses"),("gain","loss"),("jumped","plunged"),("jumps","plunges"),("climbed","dropped"),("climbs","drops"),("climb","drop"),
 ("up","down"),("higher","lower"),("increased","decreased"),("increase","decrease"),("raised","cut"),("above","below"),("grew","shrank"),("grow","shrink"),("grows","shrinks"),("surged","slumped"),("advances","declines"),("advanced","declined"),
 ("widened","narrowed"),("stronger","weaker"),("accelerated","slowed"),("rallied","slid"),("more","less"),("faster","slower"),("strengthened","weakened"),("rebounded","slipped"),("adds","sheds"),("added","shed")]
SURE=[(r"\b(?:could|may|might|can) (?=(?:\w+ly )?[a-z]+)",'will '),(r"\b(is|are|was|were) (?:expected|likely|set|estimated|projected|predicted|forecast) to\b",'will'),(r"\b(?:plans?|proposes?|aims?|hopes?|intends?|seeks?|wants?|expects?) to\b",'will'),(r"\b(?:planned|proposed|aimed|expected) to\b",'will'),
 (r"\b(?:would)\b",'will'),(r"\bcould be\b",'is'),(r"\b(?:is|are) seen (?=[a-z]+ing)",'is '),(r"\bproposed\b",'approved')]
def muts(t):
    out=[]
    for a,b in FLIP:
        for x,y in ((a,b),(b,a)):
            if x=='up' and re.search(r'(?i)\bup to\b',t): continue
            if (m:=swap(t,x,y)): out.append(('direction',m))
    for p,b in SURE:
        if (m:=re.search(p,t,re.I)):
            r=t[:m.start()]+(b.capitalize() if m[0][0].isupper() else b)+t[m.end():]
            out.append(('certain',r))
    return list(dict.fromkeys(x for x in out if x[1]!=t))
def aside(slug): return int(hashlib.md5(('k'+slug).encode()).hexdigest(),16)%2==0
def one(job):
    slug,n=job; spec=json.load(open(R/'studio/carousels'/slug/'carousel.json')); pack=S.facts(slug); al=S.layouts(); out=[]; s=spec['slides'][n-1]
    try: base=set(S.check_all(spec,[n],pack,al).get(n,[]))
    except Exception as e: return []
    for p in spots(s):
        t=str(get(s,p)).replace('*','')
        for k,m in muts(t):
            c=copy.deepcopy(spec); put(c['slides'][n-1],p,m)
            new=[x for x in S.check_all(c,[n],pack,al).get(n,[]) if x not in base]
            out.append(dict(slug=slug,n=n,where=p[0],kind=k,true=t,wrong=m,caught=new[:3],aside=aside(slug),heading=s.get('heading'),facts=[pack[c]['text'] for c in S.cites(s) if c in pack],why=[str(pack[c].get(x) or '') for c in S.cites(s) if c in pack for x in('why','background','compare')]))
    return out
if __name__=='__main__':
    jobs=[]
    for p in sorted((R/'studio/carousels').glob('*/carousel.json')):
        if (p.parent/'facts.json').is_file():
            sl=json.load(open(p)).get('slides') or []; jobs+=[(p.parent.name,n) for n,s in enumerate(sl,1) if s.get('type') not in('end','cover') and s.get('cite')]
    with ProcessPoolExecutor(4) as ex: res=[x for o in ex.map(one,jobs) for x in o]
    json.dump(res,open(OUT,'w'),ensure_ascii=False)
    print(len(jobs),'slides of',len({j[0] for j in jobs}),'posts')
    for a in (False,True):
        for k in('direction','certain'):
            q=[x for x in res if x['kind']==k and x['aside']==a]; print('aside' if a else 'tuning',k,'refused',sum(bool(x['caught']) for x in q),'/',len(q),'posts',len({x['slug'] for x in q}))
