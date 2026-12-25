"""Actual saved answers of finished 25 Dec builds -> the rows the patched engine would have written -> the comparison again. Usage is the saved one."""
import json,os,shutil,sys,tempfile
from pathlib import Path
sys.path.insert(0,'engine')
import post_cost,run_report as rr,step_gaps as g,step_result as sr
root=Path('.').resolve(); post_cost.ROOT=root; runs=post_cost.receipts(); tot=[0,0,0,0]; n=0
for k,r in sorted(runs.items()):
    if not k.startswith('build-20261225'): continue
    run=k[:-2]; s=rr.post_of(run,r,root); d=root/'studio/carousels'/s
    dm=[m for m in r['measurements'] if m['model']=='deepseek' and m.get('tokens')]
    if not dm or not d.is_dir(): continue
    saved=[c for c in post_cost.rj(d/'.paid-calls.json',{}).values() if c.get('req')==run and c['provider']=='deepseek']
    use=[]
    for c in saved:
        a=c.get('reply') or c.get('refused_reply'); u=a.get('usage') if isinstance(a,dict) else a[1] if isinstance(a,list) and len(a)>1 else None
        if u: use.append((c['step'],u,c['at']))
    if len(use)<len(saved) or not use: continue
    before=g.gaps(k,r,root)
    t=Path(tempfile.mkdtemp()); e=t/'studio/carousels'/s; e.mkdir(parents=True); (t/'studio/schedule/build').mkdir(parents=True)
    shutil.copy(root/f'studio/schedule/build/{run}.json',t/'studio/schedule/build'); (t/'studio/carousel-usage.json').write_text(json.dumps({'runs':{k:r}}))
    keep=[x for x in rr.rows_of(root,s,k) if not any(c.get('provider')=='deepseek' for c in x.get('calls') or [])]
    (e/'steps.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in keep)); shutil.copy(d/'stages.jsonl',e); shutil.copy(d/'.paid-calls.json',e)
    os.environ['REQ']=run; sr.ROOT=t
    for step,u,at in use: sr.deepseek_call(s,step,u,purpose='repair' if 'repair' in step else 'production')
    after=g.gaps(k,r,t); st=rr.report(k,t)['stages']; ds=sum(v['models']['deepseek'][x] for v in st.values() if 'deepseek' in v['models'] for x in('input','cached','output'))
    print(k[6:21],s,'DeepSeek paid',dm[0]['tokens'],'missing before',before['receipt']-before['in_rows'],'after',after['receipt']-after['in_rows'],[x['reason'] for x in after['gaps']],'stages sum',ds,'|',rr.reconcile(k,t))
    n+=1; tot[0]+=dm[0]['tokens']; tot[1]+=before['receipt']-before['in_rows']; tot[2]+=after['receipt']-after['in_rows']
    shutil.rmtree(t)
print(n,'builds',tot)
