import sys,json,re,subprocess,tempfile,os,copy
from pathlib import Path
sys.path.insert(0,'engine')
import repair_round as rr, slide_build
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
R=json.load(open('refused.json'))
ORIG={('evening-2026-12-21-v5',7):dict(heading='RBI plans to favour loans of varying lengths',dek='Bank funding teams will watch these loan terms as certificates of deposit come due.'),
 ('midday-2026-12-17-v3',3):dict(dek='Siemens Limited order watchers can separate work lined up from profit already earned.')}
for r in R:
    s,h,n=r['slug'],r['commit'],r['slide']
    if len(sys.argv)>1 and sys.argv[1] not in s: continue
    sp=json.loads(g('show',f'{h}:studio/carousels/{s}/carousel.json'))
    if (s,n) in ORIG:
        x=sp['slides'][n-1]; x.update(ORIG[(s,n)]); 
        for k in x.get('lockedCopy') or {}: x['lockedCopy'][k]=x[k]
    t=Path(tempfile.mkdtemp())/s; t.mkdir()
    (t/'cold-read.json').write_text(g('show',f'{h}:studio/carousels/{s}/cold-read.json'))
    found=[{**f,'what':re.sub(r' \[repair refused: .*\]$','',f['what'],flags=re.S),'drop':list(f['drop'])} for f in r['left']]
    print('\n=====',s,n,r['at'][5:16],'|',r['why'][:120])
    if n>1:
        a=copy.deepcopy(sp); notes,whole=rr.print_reviewer_words(t,a,{n:copy.deepcopy(found)}); x=a['slides'][n-1]
        print('  review words:',notes,whole,'\n   →',[x.get(k) for k in('heading','dek','copy','bullets','rows') if x.get(k)])
    else: a=copy.deepcopy(sp)
    pc=json.loads(g('show',f'{h}:studio/carousels/{s}/.paid-calls.json'))
    for k,v in pc.items():
        if str(v.get('step','')).startswith('repair-round') and v.get('reply') and v['at'][:10]==r['at'][:10] and abs(int(v['at'][11:13])*60+int(v['at'][14:16])-int(r['at'][11:13])*60-int(r['at'][14:16]))<4:
            p=(v['reply'][0].get(str(n)) or {}).get('set') if isinstance(v['reply'][0],dict) else None
            if not p: continue
            b=copy.deepcopy(a); cov=None
            if n==1:
                pd=f'studio/posters/{s}-cover'
                try: 
                    cs=json.loads(g('show',f'{h}:{pd}/cover-spec.json')); cov=rr.cover_of(Path('studio/carousels')/s,sp)
                except Exception as e: print('no cover',e); continue
                if not cov: print('  no cover option'); continue
                cov=copy.deepcopy(cov)
            print('  ',v['step'],'→',rr.one_answer(b,n,found,p,slide_build.facts(s),cov))
            print('      ',json.dumps(p,ensure_ascii=False)[:300])
