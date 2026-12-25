import sys,json,glob,re,collections,time
from pathlib import Path
R=Path(sys.argv[1]).resolve(); sys.path.insert(0,str(R/'engine')); sys.path.insert(0,str(Path(__file__).parent))
import fact_pack as F, claims as C, mutate as M
from concurrent.futures import ProcessPoolExecutor
COMP=re.compile(r"\b(?:[A-Z][\w&]+ ){1,3}(?:Ltd|Limited|Industries|Bank|Foods|Motors|Finance|Metal|Infotech|Technologies|Pharma|Power|Energy|Steel|Capital)\b")
def post(slug):
    out=[]; d=R/'studio/carousels'/slug; j=json.load(open(d/'facts.json')); rows=[r for r in j.get('facts',[]) if isinstance(r,dict) and r.get('status')=='OK']
    texts=F.source_texts(slug)
    if not rows or not texts: return slug,[],0
    pack={r['id']:r for r in rows}; ok=0
    for r in rows:
        base={'id':r['id'],'text':r['text'],'sources':r.get('sources') or []}
        chk=lambda t:F.check([{**base,'text':t}],texts,single_source=True,dates=True)[0]
        b=chk(r['text']); arts=[texts[s] for s in base['sources'] if s in texts]
        others=[x for x,_ in collections.Counter(COMP.findall(' '.join(arts))).most_common(6)]
        sl=lambda t:set(C.slide({'block':'para','copy':[t],'fact':r['text'],'facts':[r['id']]},[r],pack))|set(C.stronger({'block':'para','copy':[t]},arts))
        s0=sl(r['text']); okb=b['status']=='OK'; ok+=okb
        for k,m in M.mutants(r['text'],others):
            a=chk(m) if okb else None
            fs=None if not okb else 'stopped' if a['status']!='OK' else 'corrected' if a['text']!=m and a['text']!=F.fig_meaning.rupees(m) else 'PASSED'
            new=sl(m)-s0
            out.append({'slug':slug,'id':r['id'],'kind':k,'true':r['text'],'wrong':m,'fact_check':fs,'now':a['text'] if a else None,'slide_check':'stopped' if new else 'PASSED'})
    return slug,out,(ok,len(rows))
if __name__=='__main__':
    S=[p.parent.name for p in (R/'studio/carousels').glob('*/facts.json') if (p.parent/'sources.json').is_file()]
    res=[];t=time.time()
    with ProcessPoolExecutor(4) as ex:
        for s,o,n in ex.map(post,S): res+=o; print(s,n,len(o),flush=True)
    json.dump(res,open(sys.argv[2],'w'),ensure_ascii=False)
    print(round(time.time()-t),'s',len(res))
    K=collections.defaultdict(lambda:[0,0,0,0])
    for x in res:
        k=K[x['kind']]; k[0]+=x['fact_check'] is not None; k[1]+=x['fact_check']=='PASSED'; k[2]+=1; k[3]+=x['slide_check']=='PASSED'
    for k,v in sorted(K.items(),key=lambda z:-z[1][3]): print(f'{k:38} facts passed {v[1]:3}/{v[0]:3}   slides passed {v[3]:3}/{v[2]:3}')
