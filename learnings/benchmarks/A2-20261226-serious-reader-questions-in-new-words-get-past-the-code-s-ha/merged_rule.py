"""the merged rule (E-503) on every saved review: as saved, with the most lenient desk answer possible, and each labelled question alone"""
import sys,json,copy,pathlib
sys.path.insert(0,'engine');import cold_read as C
L=json.load(open('../tests/labelled_questions.json'))
reads=json.load(open('reads.json')); old={(x['slug'],x['rec']['at']) for x in json.load(open('reads_before.json'))}
lab={(r['slug'],r['at'],r['line']):r['label'] for r in L}
d='/nonexistent'
print(len(reads),'reviews,',len([x for x in reads if (x['slug'],x['rec']['at']) not in old]),'new since the labels')
for x in reads:
    r=x['rec'];dk=r.get('desk') if isinstance(r.get('desk'),dict) else {}
    if 'question' in dk: print('ASKED',x['slug'],r['at'][:16],r.get('score'),dk['question'],r.get('confusions'),'->',bool(C.minor_question(d,r)))
print('as saved, let through:',[x['slug'] for x in reads if C.minor_question(d,x['rec'])])
print('--- the desk calls every last question minor')
for x in reads:
    r=copy.deepcopy(x['rec']);c=r.get('confusions') or []
    if len(c)!=1 or not isinstance(r.get('desk'),dict): continue
    if C.verdict(d,{**r,'confusions':[]}) or r['desk'].get('verdict')!='PASS': continue
    r['desk']['question']={'slide':c[0].get('slide'),'understood':True,'missing':'none','kind':'minor'}
    print('PASS' if C.minor_question(d,r) else 'stop',x['slug'],r['at'][:16],r.get('score'),lab.get((x['slug'],r['at'],c[0]['line']),'unlabelled'),'| s',c[0].get('slide'),c[0]['line'][:110],'—',c[0]['why'][:260], '| fixes',len(r['desk'].get('fixes') or []),[f for f in r['desk'].get('figures') or [] if f.get('ok') is not True][:1])
print('--- each labelled question alone in a clean review')
good={'what':'one two three four five six','why':'one two three four five six','soWhat':'one two three four five six','score':4,'repeats':[],'desk':{'verdict':'PASS','voice':'PASS','fixes':[],'figures':[]}}
import collections;n=collections.Counter()
for r in L:
    q={**good,'confusions':[{'slide':r['slide'],'line':r['line'],'why':r['why']}],'desk':{**good['desk'],'question':{'slide':r['slide'],'understood':True,'missing':'none','kind':'minor'}}}
    ok=bool(C.minor_question(d,q)); n[r['label'],ok]+=1
    if ok and r['label']!='minor': print('LET THROUGH',r['label'],r['slug'],r['slide'],r['line'][:100],'—',r['why'][:240])
print(n)
