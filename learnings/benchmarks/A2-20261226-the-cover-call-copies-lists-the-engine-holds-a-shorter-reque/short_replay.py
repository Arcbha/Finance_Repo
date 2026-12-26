"""25_short_cover_answer on every saved post: the request's size, the saved answer without the parts it no longer asks for, and whether that
answer passes the same checks. Actual saved inputs and answers. No calls"""
import sys,json,glob,io,contextlib,statistics as st,re
sys.path.insert(0,'engine')
import creative_director as cd, post_budget
_on=post_budget.phase_on; SW=[False]
post_budget.phase_on=lambda n,s=None,*a,**k: (SW[0] if n=="25_short_cover_answer" else True if n=="13_lean_creative" else _on(n,s,*a,**k))
cd.record=lambda *a,**k:None
def J(r): return json.loads(r[r.find('{'):r.rfind('}')+1])
def quiet(f,*a,**k):
    with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()): return f(*a,**k)
rows=[]
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    p=f.split('/')[2]
    rs=[r for r in sorted(json.load(open(f)).values(),key=lambda r:r['at']) if r['step']=='creative' and isinstance(r.get('reply'),str)]
    if not rs: continue
    try: j=J(rs[0]['reply'])
    except Exception: continue
    SW[0]=False; a=len(quiet(cd.brief,p)[0]); base=quiet(cd.direct,p,write=False,replies=[rs[0]['reply']],context='replay')
    SW[0]=True; b=len(quiet(cd.brief,p)[0])
    k=json.loads(json.dumps(j)); c=k['color']
    for x in cd.UNREAD_KEYS: c.pop(x,None)
    for o in k['cover_spec']['options']: (o.get('coverTest') or {}).get('artwork',{}).pop('offered',None)
    lines=[l for l in k['strategy'].split('\n') if l.strip() and not l.startswith('#')]
    import leaders
    k['strategy']='\n'.join((lines[:5])+[l for l in lines[5:] if 'leader face' in l.lower()])
    cut=json.dumps(k,ensure_ascii=False,separators=(',',':')); full=json.dumps(j,ensure_ascii=False,separators=(',',':'))
    got=quiet(cd.direct,p,write=False,replies=[cut],context='replay')
    rows.append((a,b,len(full),len(cut))); same=sorted(base[1])==sorted(got[1])
    ap=lambda r:{h.upper() for h in ((r or {}).get('color') or {}).get('approved') or []}
    two=''
    if base[1]:
        w=json.loads(json.dumps(got[0] or k)); notes=open(f'studio/carousels/{p}/notes.md').read()
        two=f"second {len(cd.patch_prompt(j,base[1]))} -> {len(cd.patch_prompt(k,base[1],[cd.fact_line(x,v)[:240] for x,v in cd.confirmed_facts(notes).items()]))}"
    print(p,'request',a,'->',b,'answer',len(full),'->',len(cut),'same checks' if same else 'DIFFERENT '+str(set(got[1])^set(base[1]))[:300], 'open',len(got[1]),two)
print('median',[st.median(x) for x in zip(*rows)],len(rows))
