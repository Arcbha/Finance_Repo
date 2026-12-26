"""every saved slide through the changed checks: what they say, to compare two checkouts"""
import json,glob,sys;sys.path.insert(0,'engine')
import carousel,editorial,claims,grammar as G,repair
out={};n=0
for f in sorted(glob.glob('studio/carousels/*/carousel.json')):
    p=f.split('/')[2]
    try: S=json.load(open(f)); L=S['slides']
    except Exception: continue
    try: out[p]=[x for x in editorial.writing_issues(S)]
    except Exception as e: out[p]=[repr(e)]
    facts=[str(s.get('fact')) for s in L if s.get('fact')]
    for i,s in enumerate(L,1):
        w=[str(x) for x in G.words_of({k:s.get(k) for k in G.PUBLIC if s.get(k) is not None})]; n+=1
        try: out[f'{p}/{i}/english']=carousel.english_problems({**s,'slot':'data'},w)
        except Exception as e: out[f'{p}/{i}/english']=[repr(e)]
        if s.get('fact'): 
            try: out[f'{p}/{i}/owner']=claims.owner('\n'.join(w),[s['fact']],facts,str(s.get('heading')or''))
            except Exception as e: out[f'{p}/{i}/owner']=[repr(e)]
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False); print(n,'slides',sum(len(v) for v in out.values()),'findings')
