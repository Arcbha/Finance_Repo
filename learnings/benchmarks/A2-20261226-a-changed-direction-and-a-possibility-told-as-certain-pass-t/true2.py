import sys,json;R=sys.argv[1] if len(sys.argv)>1 else '.';sys.path.insert(0,R+'/engine')
import line_way as L,collections
c=json.load(open('/tmp/tt/corpus.json')); seen=set(); n=collections.Counter()
for x in c:
    for s in L.turned(x['text'],x['told'],x['beside'])+L.promised(x['text'],x['told'],x['every']):
        n[x['kind']]+=1
        if (x['slug'],s) not in seen: seen.add((x['slug'],s)); print(x['kind'],x['slug'],x['n'],x['k'],s[:230],'||',x['text'][:160])
print(n)
