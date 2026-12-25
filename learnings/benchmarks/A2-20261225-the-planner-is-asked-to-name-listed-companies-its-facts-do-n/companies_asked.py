import json,glob,re,sys
n=c=0
for p in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    s=p.split('/')[2]
    for k,r in json.load(open(p)).items():
        if r['step']!='plan': continue
        x=r.get('reply') or r.get('refused_reply'); x=x if isinstance(x,str) else (x or [''])[0]
        l=re.search(r'"lens"\s*:\s*"(\w+)"',x); m=re.search(r'"companies"\s*:\s*\[(.*?)\]',x,re.S)
        if l and l[1] in('sector','macro'): n+=1; print(s,r['at'][5:16],l[1],'refused' if r.get('refused_reply') else 'taken',re.sub(r'\s+',' ',m[1])[:110] if m else None)
print(n)
