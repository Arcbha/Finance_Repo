import json,sys,re
sys.path.insert(0,'engine'); import cold_read as c
L=json.load(open('/mnt/project-files/optimisation-research/preflight/learnings/minor-question-rule/tests/labelled_questions.json'))
for lab in ('serious','minor'):
    r=[q for q in L if q['label']==lab]; g=[q for q in r if not c.IN_DOUBT.search(q['why'])]
    print(lab,len(r),'code alone would call minor',len(g)); 
    if lab=='serious':
        for q in g: print('   ',q['line'][:80],'|',q['why'][:200])
known={(q['slug'],q['line']) for q in L}
seen=set()
for p,K in json.load(open('/tmp/first.json')):
    for a,s,_,m in K:
        for q in m.get('confusions')or[]:
            if (p,q['line']) in known or (p,q['line']) in seen or q.get('slide')==1: continue
            seen.add((p,q['line']))
            if not c.IN_DOUBT.search(q['why']): print('U',p[-13:],a[8:16],s[:3],'open',len(m['confusions']),'s',q['slide'],q['line'][:110],'|',q['why'][:260])
print('unseen',len(seen))
