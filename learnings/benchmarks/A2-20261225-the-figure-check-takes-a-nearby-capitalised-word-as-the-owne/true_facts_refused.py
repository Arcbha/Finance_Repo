"""Rechecks every saved fact offline. Run from the repository root. Actual saved inputs: facts.json and the saved articles."""
import sys,json,re,glob,os,collections;sys.path.insert(0,'engine')
import fact_pack as f, edition
MON='January|February|March|April|May|June|July|August|September|October|November|December'
C=collections.Counter(); yr=[]; miss=[]
for p in sorted(glob.glob('studio/carousels/*/facts.json')):
    s=p.split('/')[2]
    try: T=f.source_texts(s); rows=json.load(open(p))['facts']
    except Exception as e: C['unreadable']+=1; continue
    if not T: C['no sources']+=1; continue
    C['posts']+=1
    for r in rows:
        if r.get('reason')=='market_data' or not r.get('sources'): continue
        txt=r.get('asked') or r['text']; C['facts']+=1
        cited=[T[x] for x in r['sources'] if x in T]
        if not cited: continue
        # year not printed near that day in any cited source
        for m in re.finditer(rf'(?:(\d{{1,2}}) ({MON})|({MON}) (\d{{1,2}})),? (20\d\d)',txt):
            d,mo=(m[1] or m[4]),(m[2] or m[3]); y=m[5]
            pr=any(re.search(rf'(?:{d}(?:st|nd|rd|th)? {mo[:3]}\w*|{mo[:3]}\w* {d}(?:st|nd|rd|th)?),? {y}',t) for t in cited)
            pub=[t.split('\n')[1][:10] for t in cited if '\n' in t]
            if not pr:
                C['year added']+=1
                import datetime
                try:
                    dd=datetime.date(int(y),MON.split('|').index(mo)+1,int(d)); pd=datetime.date.fromisoformat(pub[0]); gap=(dd-pd).days
                    if abs(gap)>200: yr.append((s,r['id'],r['status'],gap,txt[:170]))
                except Exception: pass
        n=f.check([{k:r.get(k) for k in('id','text','sources')}],T,single_source=True,dates=True)[0]
        C[n['status']+' '+str(n['reason'])]+=1
        if n['status']!='OK':
            figs=re.findall(r'\d[\d,.]*\d|\d',txt)
            if figs and any(all(re.search(rf'(?<![\d.,]){re.escape(x)}(?![\d])',t) for x in figs) for t in cited): miss.append((s,r['id'],n['status'],n['reason'],txt[:230]))
print(dict(C)); print('FAR YEARS'); [print(x) for x in yr]; print('REFUSED, every figure in one cited article',len(miss)); [print(x) for x in miss]
