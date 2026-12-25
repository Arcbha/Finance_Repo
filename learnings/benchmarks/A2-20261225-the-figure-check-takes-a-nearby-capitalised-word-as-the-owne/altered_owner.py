"""Altered facts: the WHOLE name that opens an accepted saved fact is replaced by another whole name the same article gives. None is true."""
import sys,json,re,glob,collections;sys.path.insert(0,'engine')
import fact_pack as f, fig_meaning as fm
RUN=r"[A-Z][\w&-]+(?: [A-Z][\w&-]+)*"
C=collections.Counter(); bad=[]
for p in sorted(glob.glob('studio/carousels/*/facts.json')):
    s=p.split('/')[2]
    try: T=f.source_texts(s); rows=json.load(open(p))['facts']
    except Exception: continue
    for r in rows:
        if r.get('reason')=='market_data' or not r.get('sources'): continue
        base={'id':r['id'],'text':r.get('asked') or r['text'],'sources':r['sources']}
        n=f.check([dict(base)],T,single_source=True,dates=True)[0]
        m=re.match(r"(?:The )?("+RUN+r")(?= [a-z])",base['text'])
        if n['status']!='OK' or n['reason'] not in('article','corroborated') or not m: continue
        own=set(m[1].split()); src=' '.join(T[x] for x in base['sources'] if x in T)
        if not fm.names(m[1]) or m[1] not in src: continue
        cand=[w for w,k in collections.Counter(re.findall(r"(?<=[a-z,] )"+RUN,src)).most_common(40)
              if k>1 and len(w.split())>1 and not own&set(w.split()) and not set(w.split())&set(base['text'].split()) and fm.names(w)][:3]
        for w in cand:
            a=f.check([{**base,'text':base['text'].replace(m[1],w)}],T,single_source=True,dates=True)[0]
            C['altered']+=1
            if a['status']=='OK': C['accepted']+=1; bad.append((s,r['id'],m[1],w,a['reason'],base['text'][:150]))
print(dict(C)); pass
for b in bad: print(b)
