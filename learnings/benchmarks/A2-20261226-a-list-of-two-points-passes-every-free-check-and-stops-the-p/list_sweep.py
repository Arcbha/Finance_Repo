import json,glob
c=0
for f in sorted(glob.glob('studio/carousels/*/carousel.json')):
    try: d=json.load(open(f))
    except Exception: continue
    s=d.get('slides') or []
    for i,x in enumerate(s[:-2],1):
        if i==1 or x.get('type')=='end': continue
        b=x.get('block'); k={'numbered':'items','bullets':'bullets'}.get(b)
        if k:
            c+=1; n=len(x.get(k) or [])
            if n<3: print(f.split('/')[2],i,b,n,x.get(k))
print(c,'list slides')
