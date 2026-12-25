"""For every saved carousel cover: the best contrast any allowed ink reaches where "Swipe" is printed. Run from the repo root. No paid call.
The house rule is 3:1 at the 10th percentile. Optional: folders to add after the root's own."""
import sys,json,re,glob;sys.path.insert(0,'engine')
from pathlib import Path
import numpy as np; from PIL import Image
import slide_fields as sf
x0,y0,x1,y1=sf.REGIONS['swipe']; n=low=0
roots=[Path('.')]+[Path(a) for a in sys.argv[1:]]
for r in roots:
    for p in sorted(r.glob('studio/posters/*-cover/poster.png')):
        s=p.parent.name[:-6]
        if not re.search(r'2026-12-',s): continue
        cols=[]
        for c in (p.parent/'color.json',r/'studio/carousels'/s/'color.json'):
            if c.is_file():
                try: cols+=[h.upper() for h in json.loads(c.read_text()).get('approved') or [] if re.fullmatch('#[0-9A-Fa-f]{6}',str(h))]
                except Exception: pass
        im=np.asarray(Image.open(p).convert('RGB').resize((1080,1350)),dtype=float)
        def best(a,b,c,d): 
            px=im[b:d,a:c].reshape(-1,3); return max((round(sf.p10(h,px),1),h) for h in dict.fromkeys(cols+['#000000','#FFFFFF']))
        k,h=best(x0,y0,x1,y1); n+=1
        if k<3: low+=1
        left=best(64,y0,240,y1)[0]
        if k<4.5: print(s,'Swipe',k,h,'LOW' if k<3 else '','| bottom left',left,'| lowest band',best(x0,1290,x1,1340)[0])
print(n,'covers',low,'below 3:1')
