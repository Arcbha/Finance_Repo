"""Swaps never looked at while the fix was written: rarer names (4th on), single-word names, and the second name of a fact instead of the first."""
import sys,json,re,glob,collections;sys.path.insert(0,'engine')
import fact_pack as f, fig_meaning as fm
RUN=r"[A-Z][\w&-]+(?: [A-Z][\w&-]+)*"; out=[];n=0
for p in sorted(glob.glob('studio/carousels/*/facts.json')):
    s=p.split('/')[2]
    try: T=f.source_texts(s); rows=json.load(open(p))['facts']
    except Exception: continue
    for r in rows:
        if r.get('reason')=='market_data' or not r.get('sources'): continue
        t=r.get('asked') or r['text']; src=' '.join(T[x] for x in r['sources'] if x in T); own=set(re.findall(r"\w+",t))
        m=re.match(r"(?:The )?("+RUN+r")(?= [a-z])",t)
        if not m or m[1] not in src or not fm.names(m[1]): continue
        c=[w for w,k in collections.Counter(re.findall(r"(?<=[a-z,] )"+RUN,src)).most_common(80) if not own&set(w.split()) and fm.names(w)]
        multi=[w for w in c if len(w.split())>1][3:9]; one=[w for w in c if len(w.split())==1 and len(w)>3][:5]
        for w in multi+one:
            n+=1; a=f.check([{'id':r['id'],'text':t.replace(m[1],w),'sources':r['sources']}],T,single_source=True,dates=True)[0]
            if a['status']=='OK' and a['reason'] in('article','corroborated'): out.append((s,r['id'],m[1],w))
print(n,len(out)); [print(x) for x in out]
