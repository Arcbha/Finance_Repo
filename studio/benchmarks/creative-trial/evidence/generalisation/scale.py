"""every saved article: (a) its own sentences that tell a sum as repaid, spent, raised, bought … must pass; (b) its sentences that tell one as to come, with the verb put into the past by code, must be held.
(b) is damage made by a machine, so nobody chose it; some of it is still true elsewhere in the article, which the second count shows"""
import sys,re,glob
sys.path.insert(0,'/home/user/trial/engine')
import status_words as Z, fact_pack
from deal_words import SENT
PAST={"invest":"invested","spend":"spent","raise":"raised","mobilise":"mobilised","garner":"garnered","clear":"cleared","repay":"repaid","pay":"paid","buy":"bought","acquire":"acquired","purchase":"purchased","sell":"sold","build":"built","receive":"received","collect":"collected","lend":"lent","disburse":"disbursed","earn":"earned"}
AHEAD=re.compile(r"(?i)\b(?:will|would|could|may|might|plans? to|aims? to|intends? to|proposes? to|(?:is|are) (?:expected|set|likely|planning|looking) to|seeks? to|looks? to) ("+"|".join(PAST)+r")\b(?= [^,;.]{0,40}(?:₹|Rs|\$)[^,;]{0,25}(?:crore|lakh|illion))")
ok=[0,0]; bad=[0,0]; A=[];M=[]
for p in sorted(glob.glob('/home/user/trial/news/inbox/*/article.md')):
    t=fact_pack.unglued(re.sub(r'<!--.*?-->','',open(p).read(),flags=re.S)); S=[' '.join(y.split()) for l in t.split('\n') for y in SENT.split(re.sub(r"([.!?][”\"])(?=[A-Z])", r"\1 ", l)) if 20<len(y)<400]
    S=[y for y in S if not re.match(r'Link:|Headline|Standfirst|https?:|\|',y)]
    whole=[' '.join(y.split()) for l in t.split('\n') for y in SENT.split(re.sub(r"([.!?][”\"])(?=[A-Z])", r"\1 ", l)) if y.strip()]
    for y in dict.fromkeys(S):
        if any(re.search(rf"(?i)\b(?:{d})\b",y) for d in Z.MOVES.values()) and any(re.search('crore|lakh|illion',f) for f,_ in Z.figures(y)):
            ok[0]+=1; r=Z.of_moves(y,y,whole)
            if r: ok[1]+=1; A.append((p.split('/')[-2],r[0][-75:],y[:220]))
        if m:=AHEAD.search(y):
            x=y[:m.start()]+PAST[m[1].lower()]+y[m.end():]; bad[0]+=1
            if Z.of_moves(x,x,whole)+Z.of_figures(x,x,whole)+Z.of_acts(x,x,whole): bad[1]+=1
            else: M.append((p.split('/')[-2],x[:260]))
print(f"article's own finished acts: {ok[0]}, held by mistake {ok[1]}\nplanned acts put into the past: {bad[0]}, held {bad[1]}")
if '-v' in sys.argv:
    print('\nheld by mistake'); [print(' ',a) for a in A]; print('\nlet through'); [print(' ',a) for a in M]
