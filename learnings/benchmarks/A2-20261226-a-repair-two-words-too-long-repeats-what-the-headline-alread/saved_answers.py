import sys,json,copy,glob,io,contextlib;sys.path.insert(0,'engine')
import repair_round as rr, slide_build
from pathlib import Path
out={}
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    d=Path(f).parent;s=d.name
    try: spec0=json.load(open(d/'carousel.json'));spec0['slug']=s;pack=slide_build.facts(s)
    except BaseException: continue
    todo=[]
    for k,v in json.load(open(f)).items():
        if isinstance(v,dict) and str(v.get('step','')).startswith('repair-round'):
            r=v.get('reply') or v.get('earlier_reply')
            r=r[0] if isinstance(r,list) else r
            for n,a in (r or {}).items():
                if str(n).isdigit() and int(n)>1 and isinstance(a,dict) and isinstance(a.get('set'),dict): todo.append((k[:26],int(n),a['set'],False))
    for g in glob.glob(str(d/'cold-read.json')):
        try:
            for n,p in rr.finished_words(d,spec0).items(): todo.append(('desk',n,p,True))
        except BaseException: pass
    for k,n,p,t in todo:
        if n>len(spec0['slides']): continue
        sp=copy.deepcopy(spec0)
        fo=[rr.finding('copy','desk: replace the headline and the dek and the body',n)]
        try:
            with contextlib.redirect_stdout(io.StringIO()): got=rr.one_answer(sp,n,fo,p,pack,None,t)
        except BaseException as e: got=('',repr(e)[:80])
        out[f'{s}|{k}|{n}']=[bool(got[0]),got[1][:200],{x:sp['slides'][n-1].get(x) for x in('heading','dek','copy','bullets','items')},p]
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False)
print(len(out),sum(v[0] for v in out.values()))
