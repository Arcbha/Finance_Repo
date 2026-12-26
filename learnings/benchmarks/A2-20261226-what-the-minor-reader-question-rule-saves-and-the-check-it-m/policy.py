"""the minor-reader-question policy on every saved paid review whose desk had passed. Labels are one auditor's reading, by hand.
serious: a figure's base, period or date is missing or misread, a status or cause may be misread, or the slide contradicts itself.
minor: the reader got the right meaning, or asked for more than the article says. picture: about the picture only"""
import json,sys,re,glob
sys.path.insert(0,'engine'); import cold_read
from pathlib import Path
R=json.load(open('/tmp/reader-rule/reads.json'))
L={1:'m',2:'S',3:'S',4:'S',5:'m',6:'m',7:'m',8:'S',9:'m',10:'m',11:'m',12:'m',13:'m',14:'S',15:'S',16:'S',17:'m',18:'S',19:'m',20:'m',21:'S',22:'m',23:'S',24:'S',25:'S',26:'S',27:'S',28:'m',29:'S',30:'m',31:'m',32:'m',33:'m',34:'m',35:'m',36:'S',37:'S',38:'S',39:'m',40:'m',41:'S',42:'m',43:'p',44:'m',45:'m',46:'S',47:'m',48:'m',49:'p'}
cost={}
for f in glob.glob('studio/carousels/*/steps.jsonl'):
    for l in open(f):
        j=json.loads(l)
        if j.get('step')=='review' and j.get('calls'): cost.setdefault(f.split('/')[-2],{})[j['at'][:15]]=sum(c.get('tokens') or 0 for c in j['calls'])
q=0; rows=[]
for o in R:
    r=o['rec']; d=r.get('desk') if isinstance(r.get('desk'),dict) else {}
    if r['at']<'2026-12-23' or d.get('verdict')!='PASS': continue
    ks=[]
    for c in r.get('confusions') or []: q+=1; ks.append(q)
    # repeats that still block, as the engine reads them
    import tempfile
    t=Path(tempfile.mkdtemp()); (t/'carousel.json').write_text(json.dumps({'slides':o['slides']}))
    rep=cold_read.told_twice(r,t)
    rows.append(dict(slug=o['slug'],at=r['at'][:16],score=int(r['score']),q=ks,lab=''.join(L[k] for k in ks),rep=len(rep)))
P={'today':lambda x:not x['q'] and x['score']>=4,
 'score 4 or 5 is enough':lambda x:x['score']>=4,
 'at most 1 question, score 4+':lambda x:x['score']>=4 and len(x['q'])<=1,
 'at most 2 questions, score 4+':lambda x:x['score']>=4 and len(x['q'])<=2,
 'no serious question, score 4+':lambda x:x['score']>=4 and 'S' not in x['lab'],
 'no serious question, any score':lambda x:'S' not in x['lab']}
if __name__=='__main__':
    for x in rows: print(x['slug'],x['at'],x['score'],x['q'],x['lab'],'repeats',x['rep'], cost.get(x['slug'],{}).get(x['at'][:15],''))
    print(len(rows),'reviews with desk PASS;',q,'questions;',{k:list(L.values()).count(k) for k in 'mSp'})
    for n,f in P.items():
        ok=[x for x in rows if f(x) and not x['rep']]
        print(f"{n:34} pass {len(ok)}; newly {sum(bool(x['q'] or x['score']<4) for x in ok)}; with a serious line {sum('S' in x['lab'] for x in ok)}; serious lines {sum(x['lab'].count('S') for x in ok)}", [(x['slug'],x['at'][8:]) for x in ok if x['q']])
RIGHT={1,5,6,12,13,16,17,23,26,30,31,32,33,36,40,42,44,45,47}      # the reader said a meaning and it is the fact's own
DIGIT={}
q=0
for o in R:
    r=o['rec']; d=r.get('desk') if isinstance(r.get('desk'),dict) else {}
    if r['at']<'2026-12-23' or d.get('verdict')!='PASS': continue
    for c in r.get('confusions') or []: q+=1; DIGIT[q]=bool(re.search(r'\d',str(c['line'])))
P2={'(a) right meaning passes':lambda x:all(k in RIGHT for k in x['q']),
 '(b) blocks on figure, date, name, wrong meaning (read by hand)':lambda x:'S' not in x['lab'],
 '(b) by code: any digit in the line blocks':lambda x:'S' not in x['lab'] and not any(DIGIT[k] for k in x['q']),
 '(b) by code alone: only a digit in the line blocks':lambda x:not any(DIGIT[k] for k in x['q'])}
if __name__=='__main__':
    print()
    last={}
    for x in rows: last[x['slug']]=x['at']
    for n,f in {**P2}.items():
        for floor in (4,):
            ok=[x for x in rows if f(x) and x['score']>=floor and not x['rep']]
            print(f"{n}\n    newly {sum(bool(x['q']) for x in ok)}; serious lines let through {sum(x['lab'].count('S') for x in ok)}", [(x['slug'],x['at'][8:],x['lab']) for x in ok if x['q']])
    print('\nafter the first look that passes under (b) by hand: later looks bought')
    for s in dict.fromkeys(x['slug'] for x in rows):
        first=next((x for x in rows if x['slug']==s and not x['rep'] and x['score']>=4 and 'S' not in x['lab']),None)
        if first and first['q']:
            later={k:v for k,v in cost.get(s,{}).items() if k>first['at'][:15]}
            print(s,first['at'],'then',later,sum(later.values()))
