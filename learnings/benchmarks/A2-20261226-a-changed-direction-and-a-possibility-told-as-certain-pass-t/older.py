"""altered lines of the older posts (their slide's own saved fact, no fact table): never looked at while the rule was written"""
import sys,json,collections;R=sys.argv[1];sys.argv=['x',R,'/dev/null'];sys.path.insert(0,'.')
from dirsure import muts
import meaning_words as M
try: import line_way as L
except ImportError: L=None
c=[x for x in json.load(open('/tmp/tt/corpus.json')) if x['kind']=='older'];n=collections.Counter();miss=[]
for x in c:
    for line in x['text'].split('\n'):
        for k,m in muts(line.replace('*','')):
            w=x['text'].replace('*','').replace(line.replace('*',''),m)
            a=[y for y in M.swapped(w,x['told'],2026,slide=True,head=x['k'] in('heading','rows'),table=x['every']) if y not in M.swapped(x['text'],x['told'],2026,slide=True,head=x['k'] in('heading','rows'),table=x['every'])]
            b=L and L.turned(w,x['told'],x['beside'])+L.promised(w,x['told'],x['every'])
            n[k,'all']+=1; n[k,'before']+=bool(a); n[k,'after']+=bool(a or b)
            if not(a or b): miss.append((k,x['slug'],x['n'],x['k'],m,x['told'][0][:330]))
print(dict(n),len({x['slug'] for x in c}),'posts')
if '-v' in sys.argv or 1: json.dump(miss,open('/tmp/tt/oldmiss.json','w'),ensure_ascii=False)
