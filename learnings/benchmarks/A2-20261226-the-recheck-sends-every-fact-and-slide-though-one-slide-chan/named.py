import json,glob,ast,re,sys
sys.path.insert(0,'engine')
import cold_read
def load(rep):
    if isinstance(rep,dict): return rep
    for f in(json.loads,ast.literal_eval):
        try: return f(rep)
        except Exception: pass
def rows():
    for f in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
        p=f.split('/')[2]
        for r in sorted(json.load(open(f)).values(),key=lambda r:r['at']):
            if r['step']!='recheck': continue
            j=load(r.get('reply') or r.get('earlier_reply') or r.get('refused_reply'))
            if not isinstance(j,dict): yield p,r,None,None;continue
            try: a=cold_read.merge(j['results']) if j.get('results') else cold_read.parse(j.get('result',''))
            except Exception as e: yield p,r,j,None;continue
            yield p,r,j,a
if __name__=='__main__':
    n=0;far=[];ff=[];tot=0
    for p,r,j,a in rows():
        if not a: print('unreadable',p,r['at'][5:16],str(r.get('earlier_reply') or r.get('reply'))[-60:]);continue
        n+=1
        spec=json.load(open(f'studio/carousels/{p}/carousel.json'))['slides']
        dk=a.get('desk') or {}
        ch={x.get('slide') for x in dk.get('figures') or []}|{x.get('slide') for x in a.get('confusions') or []}|{x.get('slide') for x in dk.get('fixes') or []}
        near={c+k for c in ch if c for k in(-1,0,1)}
        for q in a.get('repeats') or []:
            tot+=1
            if set(q.get('slides') or [])-near: far.append((p,r['at'][5:16],sorted(c for c in ch if c),q))
        cites={re.search(r'F\d+',str(spec[i-1].get('cite') or spec[i-1].get('fact') or '') ) and re.search(r'F\d+',str(spec[i-1].get('cite') or spec[i-1].get('fact') or ''))[0] for i in near if 0<i<=len(spec)}
        for x in dk.get('figures') or []:
            for k in re.findall(r'F\d+',str(x.get('fact'))):
                if k not in cites: ff.append((p,r['at'][5:16],x,sorted(c for c in cites if c)))
        blob=json.dumps(dk.get('fixes'),ensure_ascii=False)
    print(n,'readable; repeats',tot,'far',len(far)); [print(' ',*x) for x in far]
    print('figures to facts not cited near',len(ff)); [print(' ',*x) for x in ff[:40]]
