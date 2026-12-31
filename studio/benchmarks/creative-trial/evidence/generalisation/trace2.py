"""Codex's repeated amount through the engine's own path: refused answer, refused retry, the plan's own line. The slide is built by hand on the saved Jio article, inside the folder of a saved
trial; the answers are written by hand to be wrong. No model is called. usage: trace2.py"""
import sys,json,os,shutil,re
from pathlib import Path
exec(open('/tmp/w/gen/trace.py').read().split("def start():")[0])
import fact_pack
ART=re.sub(r'<!--.*?-->','',Path('/home/user/trial/news/inbox/menutmp-jio/article.md').read_text(),flags=re.S)
REV='2026-12-01\n\n'+' '.join(reversed(re.split(r'(?<=[.!?])\s+',' '.join(fact_pack.unglued(ART).split()))))
DONE=ART+"\n\nReliance cleared the ₹8,800 crore of debt on 5 October.\n"
def run(name,art,answers,own="Its debt had come down to that level in the September quarter."):
    shutil.rmtree(D); shutil.copytree(K,D); shutil.rmtree(D/'out',ignore_errors=True); [(D/f).unlink(missing_ok=True) for f in ('.paid-calls.json','copy-answers.json')]
    reg=json.loads((D/'sources.json').read_text()); reg.append({**reg[0],'id':'S99'}); (D/'sources.json').write_text(json.dumps(reg)); (D/'sources/S99.md').write_text(art)
    f=json.loads((D/'facts.json').read_text())
    for x in f['facts']:
        if x['id']=='F06': x.update(text="Reliance is expected to clear its ₹8,800 crore debt with the net proceeds of the Jio Platforms IPO in the third quarter.",sources=['S99']); [x.pop(k,None) for k in ('cited','compare','values','quotes')]
    (D/'facts.json').write_text(json.dumps(f)); sp=json.loads((D/'carousel.json').read_text()); new=L.reorder(sp,[1,2,3,4,6,5,7,8]); [s.pop('n',None) for s in new['slides']]
    s=new['slides'][4]; s.update(heading="Reliance may clear its debt with Jio money",dek="It is expected in the third quarter.",copy=[own],who="Reliance",kicker="Jio IPO",fact="F06 | x"); s['lockedCopy']={'heading':s['heading'],'dek':s['dek']}; sb.save(S,new)
    print(f'\n== {name}'); print('held before anything is asked:',[x for x in W.stops(S,sb.load(S),sb.facts(S)) if 'slide 5' in x] or 'nothing'); seq=list(answers); n=[0]
    def ask(msg):
        a=seq[min(n[0],len(seq)-1)]; n[0]+=1
        if n[0]>1: print('  told:',[x.strip()[:260] for x in msg.splitlines() if 'nowhere says' in x or 'forecast in the article' in x][:2])
        print(f'  answer {n[0]}:',a); return {'5':{'layout':'','block':'para','copy':[a]}},{'input_tokens':0,'output_tokens':0}
    rc=sb.plan(S,nums=[5],overwrite=True,ask_fn=ask); sp=sb.load(S); s=sp['slides'][4]
    print('result',rc,'| slide 5:',s.get('copy'),'| fact',s.get('cite')); print('held at the end:',[x for x in W.stops(S,sp,sb.facts(S)) if 'slide 5' in x] or 'nothing')
bad=["Reliance cleared ₹8,800 crore of debt with the Jio IPO money.","It has repaid ₹8,800 crore.","Reliance paid off ₹8,800 crore of loans."]
run('wrong every time, the article as it stands',ART,bad)
run('the same, its sentences in reverse',REV,bad)
run('wrong, then right on the retry',ART,[bad[0],"Its debt was ₹8,800 crore in the September quarter."])
run('the article does say that it was repaid: the first answer stands',DONE,[bad[0]])
run('the plan\'s own line is wrong as well: nothing is let through',ART,bad,own=bad[0])
