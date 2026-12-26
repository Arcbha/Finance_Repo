"""do the reader's questions stand on the lines that carry the slide's affected group? Actual saved first full reviews."""
import json,glob,sys,re,collections
sys.path.insert(0,'engine')
import editorial_coordinator as ec, edition
since,deep_only=sys.argv[1],len(sys.argv)>2
def sents(t): return [x.strip() for x in re.split(r'(?<=[.!?])\s+',t or '') if x.strip()]
n=lambda s:re.sub(r'[^a-z0-9₹%]+',' ',s.lower()).strip()
tot=collections.Counter(); per=[]
import subprocess
for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    s=f.split('/')[2]; d=json.load(open(f))
    rows=sorted(d.values(),key=lambda r:r.get('at',''))
    def rep(r):
        x=r.get('reply') or r.get('refused_reply') or r.get('earlier_reply')
        if isinstance(x,dict): x=x.get("results") or [json.dumps(x)]
        return x if isinstance(x,str) else (x or [''])[0]
    rv=[r for r in rows if r['step']=='review' and r['at']>=since]
    if not rv: continue
    t=rep(rv[0])
    try: j=json.loads(t[t.index('{'):t.rindex('}')+1])
    except Exception as e: print(s,'unreadable',e); continue
    per.append((s,rv[0]['at'],j,rows))

def lines_of(rows):
    """headings and deks as the last plan before the review left them"""
    out={}
    for r in rows:
        if r['step']!='plan': continue
        try: p=ec.parse(rep(r))
        except Exception: continue
        for x in p.get('slides') or []: out[x.get('n')]={**out.get(x.get('n'),{}),**x}
    return out
if __name__=='__main__':
    allq=0; g=collections.defaultdict(lambda:[0,0]); ex=[]
    for s,at,j,rows in per:
        import edition_flow
        deep=edition_flow.deep(s)
        if deep_only and not deep: continue
        conf=j.get('confusions') or (j.get('reader') or {}).get('confusions') or []
        L=lines_of(rows); 
        if not L: continue
        allq+=len(conf); hits=0
        for k,x in L.items():
            if not k or k<2: continue
            who=edition.norm(x.get('who') or '')
            for part in [x.get('heading')]+sents(x.get('dek')):
                if not part: continue
                has=bool(who) and edition.group_named(who,{'heading':part})
                if who in('its shareholders','shareholders'): has='shareholders' in n(part)
                q=[c for c in conf if str(c.get('slide'))==str(k) and len(n(c.get('quote') or c.get('line') or '').split())>=3 and (n(c.get('quote') or c.get('line'))[:200] in n(part) or n(part) in n(c.get('quote') or c.get('line')))]
                key='group' if has else 'other'
                kind='heading' if part==x.get('heading') else 'dek'
                g[kind,key][0]+=1; g[kind,key][1]+=bool(q); hits+=bool(q)
                if q and has: ex.append((s,k,part,(q[0].get('why') or q[0].get('note') or q[0].get('problem') or '')[:150]))
        print(s,at[5:16],'deep' if deep else 'roundup','questions',len(conf),'on plan lines',hits)
    print('questions',allq)
    for k,(a,b) in sorted(g.items()): print(k,'lines',a,'questioned',b,f'{100*b/a:.0f}%')
    for e in ex: print(' ·',e)
