# the slide-word stage of the Sebi post again, with its two saved answers, on this code
import sys,json,subprocess;sys.path.insert(0,'engine')
import slide_build as b,clear_copy
S='midday-2026-12-25-v2';d=b.folder(S)
p=json.load(open(d/'.paid-calls.json'))
R=[(v.get('reply') or v.get('refused_reply')) for v in p.values() if v['step']=='slides'];R=[r[0] if isinstance(r,list) else r for r in R]
old=json.loads(subprocess.run(f"git show 2c746de3c:studio/carousels/{S}/carousel.json",shell=True,capture_output=True,text=True).stdout)
for i,s in enumerate(old['slides'],1):
    if str(i) in R[0]:
        for k in('builtBy','copy','items','bullets','rows','seedreamAssets'): s.pop(k,None)
json.dump(old,open(d/'carousel.json','w'),ensure_ascii=False);(d/'.paid-calls.json').unlink()
i=[0]
def ask(msg):
    k=i[0];i[0]+=1
    if k: print('--- ASKED AGAIN'); print(msg[msg.index('Slides to '):][:6500] if len(sys.argv)>1 else '')
    return (R[k] if k<2 else {}),{}
try:
    print('CODE',b.plan(S,ask_fn=ask)); c=json.load(open(d/'carousel.json'))
    for n in range(2,8): print(n,{k:c['slides'][n-1].get(k) for k in('dek','copy','bullets') if c['slides'][n-1].get(k)})
finally: subprocess.run('git checkout -q -- studio/carousels',shell=True)
