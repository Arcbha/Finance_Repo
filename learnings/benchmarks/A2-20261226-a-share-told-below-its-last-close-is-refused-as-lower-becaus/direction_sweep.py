"""Every heading, dek and body line of every saved carousel against the fact it cites, engine before and after. usage: direction_sweep.py <engine> <old dir> <repo>"""
import sys,json,subprocess
sys.path[:0]=[sys.argv[1],sys.argv[2]]; R=sys.argv[3]
import meaning_words as new, meaning_old as old, grammar
g=lambda p: subprocess.run(['git','-C',R,'show','origin/main:'+p],capture_output=True).stdout
names=subprocess.run(['git','-C',R,'ls-tree','-r','--name-only','origin/main','studio/carousels'],capture_output=True,text=True).stdout.split()
L=a=b=P=0
for f in [f for f in names if f.count('/')==3 and f.endswith('/facts.json')]:
    c=f.replace('facts.json','carousel.json')
    if c not in names: continue
    F=json.loads(g(f)); rows=F.get('facts',F) if isinstance(F,dict) else F
    rows=rows.values() if isinstance(rows,dict) else rows
    by={r.get('id'):[r.get('text',''),r.get('why',''),r.get('compare','')] for r in rows if isinstance(r,dict)}
    if not by: continue
    P+=1
    for n,s in enumerate(json.loads(g(c)).get('slides',[]),1):
        refs=[x for k in str(s.get('cite','')).replace(',',' ').split() for x in by.get(k,[]) if x]
        if not refs: continue
        for k in ('heading','dek','copy','items','rows'):
            for t in grammar.words_of([s.get(k)]):
                L+=1; o=old.swapped(t,refs,slide=True,head=k=='heading'); w=new.swapped(t,refs,slide=True,head=k=='heading'); a+=bool(o); b+=bool(w)
                if o!=w: print(f.split('/')[2],n,k,repr(t[:90]),o,'->',w)
print(P,'posts,',L,'lines:',a,'refused before,',b,'after')
