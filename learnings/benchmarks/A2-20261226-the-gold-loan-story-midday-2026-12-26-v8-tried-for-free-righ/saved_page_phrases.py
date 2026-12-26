import sys,json,glob;sys.path.insert(0,'engine')
from pathlib import Path
import voice
corp=voice.corpus(); print(len(corp),'pages'); n=0
for f in sorted(glob.glob('studio/carousels/*/carousel.json')):
    d=Path(f).parent
    try: sl=json.load(open(f))['slides']
    except Exception: continue
    if not isinstance(sl,list): continue
    src=' '.join(voice.as_names(voice.words(' '.join(p.read_text(errors='ignore') for p in d.glob('sources/*.md')))))
    n+=1
    for i,s in enumerate(sl,1):
        for k in ('heading','title','dek','sub','copy','bullets','items','rows'):
            t=json.dumps(s.get(k),ensure_ascii=False) if not isinstance(s.get(k),str) else s[k]
            for c,p in voice.copied(t or '',corp): print(d.name,i,k,'|',p,'|',c,'| in article' if ' '.join(p.split()) in src else '')
print(n,'posts')
