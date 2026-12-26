import subprocess,json,re,collections
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
out={}
for p in [x for x in g('log','origin/main','--since=2026-12-20','--format=','--name-only').split('\n') if x.endswith('.repair-round.json')]: out.setdefault(p,0)
rows=[];seen=set()
for p in sorted(out):
    s=p.split('/')[2]
    for h in g('log','origin/main','--reverse','--format=%h','--',p).split():
        try:d=json.loads(g('show',f'{h}:{p}'))
        except: continue
        if (s,d.get('at')) in seen: continue
        seen.add((s,d.get('at')))
        for st,r in (d.get('stages') or {}).items():
            ref={}
            for f in r.get('left') or []:
                m=re.search(r'\[repair refused: (.*)\]$',f['what'],re.S)
                if m: ref.setdefault(f['slide'],m[1])
            for n,w in ref.items(): rows.append(dict(slug=s,commit=h,at=d.get('at'),stage=st,slide=n,why=w,left=[f for f in r['left'] if f['slide']==n]))
json.dump(rows,open('refused.json','w'),ensure_ascii=False)
for r in rows: print(r['slug'],r['commit'],r['at'][5:16],r['stage'],r['slide'],'|',r['why'][:240])
pc=collections.Counter()
for f in g('ls-files').split('\n'):
    if f.endswith('.paid-calls.json'):
        for k,v in json.loads(g('show','HEAD:'+f)).items(): pc[(v.get('step'),v.get('status'))]+=1
print(pc)
