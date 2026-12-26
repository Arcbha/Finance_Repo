"""each saved Opus cover answer through today's checks: is a second call still needed, and why. No calls, nothing written."""
import json,glob,sys,io,contextlib
sys.path.insert(0,'engine')
import creative_director as cd
cd.record=lambda *a,**k:None
free=n=0
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    p=f.split('/')[2]
    rs=[r for r in sorted(json.load(open(f)).values(),key=lambda r:r['at']) if r['step']=='creative' and isinstance(r.get('reply'),str)]
    if not rs: continue
    b=io.StringIO()
    try:
        with contextlib.redirect_stdout(b),contextlib.redirect_stderr(b): rep,iss,c,rows=cd.direct(p,write=False,replies=[rs[0]['reply']],context='replay')
    except Exception as e: iss=['ERR '+repr(e)[:200]]
    n+=1; free+=not iss
    print('FREE' if not iss else 'CALL',p,rs[0]['at'][:16],'calls that day',len(rs))
    for x in iss: print('     -',x[:260])
    for r in rs[1:]: print('     patch:',r['reply'][:260].replace('\n',' '))
print(free,'of',n)
