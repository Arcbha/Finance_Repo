import sys,json,glob,re,collections;sys.path.insert(0,'engine')
import creative_director as cd
new=cd.EVENT_VERB; i=new.pattern.index('|weigh'); old=re.compile(new.pattern[:i]+r")\b",re.I)
heads=collections.OrderedDict(); posts=0
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    posts+=1
    c=json.load(open(f)); c=c.get('calls',c)
    for k,v in c.items():
        for key in ('reply','earlier_reply'):
            r=v.get(key) if isinstance(v,dict) else None
            if not r or not k.startswith('creative'): continue
            try: o=cd.extract(r)
            except Exception: continue
            for x in ((o.get('cover_spec') or {}).get('options') or []):
                h=' '.join(map(str,((x.get('claim') or {}).get('lines') or []) ))
                if h: heads[(f.split('/')[2],h)]=1
for f in glob.glob('studio/posters/*/cover-spec.json'):
    try:
        for x in json.load(open(f))['options']: heads[(f.split('/')[2],' '.join(map(str,x['claim']['lines'])))]=1
    except Exception: pass
print(posts,'posts',len(heads),'headlines')
for (p,h) in heads:
    t=h.replace('*',''); b=lambda e: bool(cd.NUMBER.search(t) or cd.CHANGE.search(t) or e.search(t))
    if not b(old): print('refused before',p,'|',h,'| now','ok' if b(new) else 'refused')
