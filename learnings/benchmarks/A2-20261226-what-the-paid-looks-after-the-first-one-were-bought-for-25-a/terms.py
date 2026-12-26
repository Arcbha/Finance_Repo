import json,glob,re,sys
sys.path.insert(0,'/tmp/w-s/engine'); import clear_copy as c
C={"cash segment":r"cash segment","index options":r"index options|options (?:trad|charg|fee|contract|premium|turnover)\w*","mainboard":r"mainboard","book-running":r"book[- ]running","adjusted":r"adjusted (?:profit|ebitda|margin|net)","share capital":r"share capital","trading window":r"trading window","trackers":r"index trackers?|trackers\b|passive fund|index fund","treasury team":r"(?:bank )?treasur(?:y|ies)\b(?! yield| bond| bill)","certificate of deposit":r"certificates? of deposit","depreciation":r"depreciation","bonus ratio":r"\b\d+:\d+\b (?:bonus|issue|split)|\b\d:\d\b","median":r"\bmedian\b","futures":r"\bfutures\b","open interest":r"open interest","anchor":r"anchor investors?","yield":r"\byields?\b","half/quarter":r"\b[HQ][1-4] ?FY ?\d\d","greenshoe":r"green ?shoe","order book":r"order book","price-to-earnings":r"price[- ]to[- ]earnings|times (?:its )?earnings|\bP/E\b","terms of reference":r"terms of reference","subscription":r"\bsubscri(?:bed|ption)","tranche":r"\btranche","promoter":r"\bpromoters?\b","FTSE":r"\bFTSE\b","delivery":r"delivery (?:volume|percentage)","pledge":r"\bpledged? shares|shares? pledged","moving average":r"moving average","sebi observ":r"observation letter"}
Q=[]
for p,r,f in json.load(open('/tmp/looks.json')):
    for a,_,d in r:
        for q in d.get('confusions') or []: Q.append((p,a[:16],q.get('line')or'',q.get('why')or''))
for q in json.load(open('/mnt/project-files/optimisation-research/preflight/learnings/minor-question-rule/tests/labelled_questions.json')): Q.append((q['slug'],q['at'][:16],q['line'],q['why']))
for p,L in json.load(open('/tmp/first.json')):
    for a,s,_,m in L:
        for q in m.get('confusions') or []: Q.append((p,a[:16],q.get('line')or'',q.get('why')or''))
Q=sorted(set(Q)); print('questions',len(Q),'posts',len({q[0] for q in Q}))
P={}
for f in glob.glob('/home/user/finance_repo/studio/carousels/*/carousel.json'):
    try: P[f.split('/')[-2]]=' '.join(x for s in json.load(open(f))['slides'][1:] for x in c.lines(s))
    except Exception: pass
J=re.compile(r"(?i)explain|jargon|don.t know what|did not know what|what .{0,40} (?:is|are|means?)\b|unexplained|new term|not defined|term")
print('posts',len(P)); G=c.terms()
for k,r in {**C,**{'* '+t:re.escape(t)+'s?' for t in G}}.items():
    R=re.compile('(?i)'+r); use=[p for p,t in P.items() if R.search(t)]
    qs=[q for q in Q if R.search(q[2]) and J.search(q[3]) and R.search(q[3]+q[2])]
    qq=[q for q in qs if re.search(r'(?i)'+r,q[3])]
    if use or qq: print(f"{k:26} used in {len(use):3} posts, asked in {len({q[0] for q in qq}):2} posts, {len(qq)} questions {sorted({q[0][-15:] for q in qq})[:6]}")
