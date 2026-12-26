import json,re,glob,subprocess,collections
L=json.load(open('/mnt/project-files/optimisation-research/preflight/learnings/minor-question-rule/tests/labelled_questions.json'))
R=re.compile(r"(?:^|(?<=[.!?;] ))(The|That|These|Those|This|Both|Such) ((?:[a-z][a-z-]*\s?){1,4})")
STOP=set("the a an of in on at to for and or is was were are be by with from as it its that this these those more most only also not than one two three first last same new day week month year company companies shares share price market bank banks money investors shareholders rupee india indian latest other others rest move figure period deal next past full total whole move gap change most".split())
VERB=set("is was were are be can could may might will would has have had do does did closed fell rose gained lost sold bought left moved came went means meant kept made gave says said shows showed covers covered runs ran stood ended lets let puts put pays paid sits took takes gets got brings brought adds added leaves needs need follows followed started marks marked helped".split())
def heads(line):
    out=[]
    for m in R.finditer(line):
        ws=[]
        for w in m[2].split():
            if w in VERB or w.endswith('ed') and ws or w in('of','in','on','at','to','for','from','by','and','with','than','after','before','as'): break
            ws.append(w)
        if ws: out.append((m[1],ws[-1],m[0]))
    return out
st=lambda w:re.sub(r'(?:ies|es|s|ing|ed)$','',w.lower())[:6]
def words(o):
    return {st(w) for w in re.findall(r'[A-Za-z]{3,}',json.dumps(o,ensure_ascii=False))}
def txt(s): return [s.get(k) for k in('kicker','title','heading','dek','copy','bullets','items','rows') if s.get(k)]
def unknown(line,before):
    return [(a,b,c) for a,b,c in heads(line) if b not in STOP and st(b) not in before]
pos=0;hit=[]
for q in L:
    try:S=json.load(open(f"studio/carousels/{q['slug']}/carousel.json"))['slides']
    except: continue
    n=q['slide']
    if not isinstance(n,int) or not 1<n<=len(S): continue
    pos+=1
    b=words([txt(s) for s in S[:n-1]])
    own=words([S[n-1].get('heading')]) ; pre=q['line']
    u=unknown(q['line'],b|own)
    if u: hit.append((q['slug'],n,u,q['line'][:90],q['label']))
print('questions',pos,'hit',len(hit)); [print(' ',h) for h in hit]
neg=0;fa=[]
for f in sorted(glob.glob('studio/carousels/*/cold-read.json')):
    d=json.load(open(f)); slug=f.split('/')[-2]
    if d.get('confusions') or slug<'evening-2026-12-1' : continue
    S=json.load(open(f.replace('cold-read','carousel')))['slides']
    for i,s in enumerate(S[1:-1],1):
        b=words([txt(x) for x in S[:i]])
        seq=[s.get('heading') or '',s.get('dek') or '',*[x for x in (s.get('copy') or s.get('bullets') or []) if isinstance(x,str)]]
        for j,x in enumerate(seq):
            for sent in re.split(r'(?<=[.!?])\s+',x):
                neg+=1
                if u:=unknown(sent,b|words(seq[:j])|words(x.split(sent)[0])): fa.append((slug,i+1,u,sent[:100]))
print('passed sentences',neg,'flag',len(fa)); [print(' ',h) for h in fa[:60]]
