"""one story the rules were not tuned on (bank frauds, saved trial evening-2026-12-29-v4) through a new order, a refused answer, a refused retry and the fallback. The answers are written
by hand to be wrong; everything after them is the engine's own path. No model is called."""
import sys,json,os,shutil,re
from pathlib import Path
S='evening-2026-12-29-v4'; R=Path('/tmp/w/demo/repo'); os.chdir(R); sys.path.insert(0,'engine'); D=R/'studio/carousels'/S; K=Path('/tmp/w/p/v4/studio/carousels')/S
r=json.loads(Path('studio/model-routing.json').read_text()); b=r['primary']['economics']['budget']['phase_slugs']
for k in ('38_deal_words','36_story_surprise','37_open_direction','15_clear_copy'):
    if S not in b.setdefault(k,[]): b[k].append(S)
Path('studio/model-routing.json').write_text(json.dumps(r,indent=1,ensure_ascii=False))
import slide_build as sb, deal_words as W, story_line as L
def start():
    shutil.rmtree(D); shutil.copytree(K,D); shutil.rmtree(D/'out',ignore_errors=True); (D/'.paid-calls.json').unlink(missing_ok=True); (D/'copy-answers.json').unlink(missing_ok=True)
    sp=json.loads((D/'carousel.json').read_text())
    new=L.reorder(sp,[1,2,3,4,6,5,7,8]); [s.pop('n',None) for s in new['slides']]; sb.save(S,new); return new
def ids(sp): return [f"{i}:{s.get('cite')}" for i,s in enumerate(sp['slides'],1)]
def body(s): return s.get('copy') or s.get('bullets') or s.get('items') or s.get('rows')
def run(name,answers):
    sp=start(); print(f'\n== {name}\nnew order, slide:fact',' '.join(ids(sp))); print('held before anything is asked:',W.stops(S,sb.load(S),sb.facts(S)) or 'nothing')
    seq=list(answers); print('slide 5 as the plan left it:',body(sp['slides'][4])); n=[0]
    def ask(msg):
        a=seq[min(n[0],len(seq)-1)]; n[0]+=1
        if n[0]>1:
            told=[x.strip()[:300] for x in msg.splitlines() if 'reported then' in x or 'happened' in x or 'tax collected' in x][:3]; print(f'  told before answer {n[0]}:',' '.join(told)[:420])
        print(f'  answer {n[0]}:',a.get('copy')); return {'5':dict(a)},{'input_tokens':0,'output_tokens':0}
    rc=sb.plan(S,nums=[5],overwrite=True,ask_fn=ask); sp=sb.load(S)
    print('result',rc,'| slide 5:',body(sp['slides'][4]),'| fact',sp['slides'][4].get('cite'),'| facts of all slides',' '.join(ids(sp))); print('held at the end:',W.stops(S,sp,sb.facts(S)) or 'nothing')
A=lambda *x:{'layout':'','block':'para','copy':list(x)}
wrong="Bank frauds worth ₹19,326 crore happened a year earlier."; wrong2="Customers lost ₹21,951 crore to these frauds in six months."
right="These six months came after FY26, and this is what banks reported in them."
run('wrong, then right on the retry',[A(wrong),A(right)])
run('wrong every time: the plan\'s own line comes back',[A(wrong),A(wrong2),A(wrong)])
