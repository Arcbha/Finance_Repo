"""every bought take of the saved posters, as it is and with an invention painted in (synthetic)
    bench_takes.py <repo> """
import json,sys,time; from concurrent.futures import ProcessPoolExecutor; from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine'))
import cv2, numpy as np, clip_invention as C
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
FAKE=["Wderliro!","Bankosta","MARVENT","Golpiria","Trasonde"]
FONTS=[p for p in sorted(str(p) for p in Path('/usr/share/fonts').rglob('*.ttf')) if any(n in p for n in ('Liberation','DejaVu'))]
rd=lambda f:cv2.resize(cv2.cvtColor(cv2.imread(str(f)),cv2.COLOR_BGR2RGB),(1080,1350),interpolation=cv2.INTER_AREA)
def one(a):
    i,d,other=a; t=time.time(); r=C.of_poster(d); t=time.time()-t
    s=rd(d/'loop-plate.png'); f=C.frames(d/'assets/seedance/loop.mp4'); g=[]; h=[]
    o=rd(other/'loop-plate.png'); font=ImageFont.truetype(FONTS[i*7%len(FONTS)],120)
    for k,x in enumerate(f):
        im=Image.fromarray(x.copy()); y=x.copy()
        if k>=len(f)//2:
            dr=ImageDraw.Draw(im); lum=x[150:330,200:900].mean(); dr.text((200+k*4,170),FAKE[i%5],font=font,fill=(60,10,90) if lum>110 else (250,230,90))
            y[:560]=o[-560:]
        g.append(np.asarray(im)); h.append(y)
    lj=json.loads((d/'loop.json').read_text()); c,w=(max(z) for z in zip(*C.scenery(s,h)))
    return d.name,lj.get('ok'),r,bool(C.lettering(s,g)),c>=C.NEW_COLOUR or w>=C.NEW_DRAWING,round(t,1)
if __name__=='__main__':
    D=[p.parents[2] for p in sorted((R/'studio/posters').glob('*/assets/seedance/loop.mp4')) if (p.parents[2]/'loop-plate.png').is_file()]
    with ProcessPoolExecutor(4) as ex: X=list(ex.map(one,[(i,d,D[(i+5)%len(D)]) for i,d in enumerate(D)]))
    print('| Poster | Motion checks | Invented | New colour | New drawing | Seconds |\n|---|---|---|---|---|---|')
    for n,ok,r,a,b,t in X: print(f"| {n} | {'passed' if ok else 'refused'} | {'; '.join(r['invents']) or 'nothing'} | {r['new_colour']} | {r['new_drawing']} | {t} |")
    print(f"\nReal takes: {len(X)}; flagged {sum(bool(x[2]['invents']) for x in X)}. Passed the motion checks: {sum(bool(x[1]) for x in X)}, of those flagged {sum(bool(x[1] and x[2]['invents']) for x in X)}")
    print(f"Synthetic: fake word painted in, seen {sum(x[3] for x in X)} of {len(X)}; other scenery pasted over the top 41%, seen {sum(x[4] for x in X)} of {len(X)}")
