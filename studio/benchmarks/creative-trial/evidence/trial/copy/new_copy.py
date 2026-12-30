"""the reworded Yes Bank slides: same layout, art and colours; words only. Written by hand (a stand-in for the writer), checked and drawn by the engine. No model is called."""
import sys,json,re;sys.path.insert(0,'engine')
import claims, fact_pack
slug='evening-2026-12-30-v2'; D=f'studio/carousels/{slug}/'; P=f'studio/posters/{slug}-cover/'
F=json.load(open(D+'facts.json')); rows=F['facts']
src=fact_pack.source_texts(slug)
if not any(r.get('needs') for r in rows): F['facts']=rows=claims.keep_condition(rows,src)
N=open(D+'notes.md').read()
def more(i,t,figs):          # the saved fact is widened by the article's own next sentence, or by a sum worked out from its two figures
    global N
    r=next(r for r in rows if r['id']==i)
    N=N.replace(r['text'],r['text']+' '+t); r['text']+=' '+t; r['figures']=[*r.get('figures',[]),*figs]
more('F02',"The transaction is expected to increase Yes Bank’s pro forma net worth from ₹53,268 crore to ₹1.2 trillion (₹1.2 lakh crore).",["53268cr","1.2trillion"])
more('F03',"SMBC’s stake could rise to 71.42% if the entire 26% of the shares are tendered in the open offer.",["71.42%"])
more('F04',"The close was ₹0.39 (39 paise), or 1.8%, below the transaction price.",["0.39","39","1.8%"])
n=next(r for r in rows if r.get('needs'))
if n['id'] not in N: N=re.sub(r"(\| F08 [^\n]*\n)",lambda m:m[1]+f"| {n['id']} | {n['text']} |  | S01 | — | OK |\n",N)
open(D+'notes.md','w').write(N)
json.dump(F,open(D+'facts.json','w'),indent=1,ensure_ascii=False)
need=next(r for r in rows if r.get('needs'))['id']; print('condition fact',need)
S=json.load(open(D+'carousel.json')); s=S['slides']
def put(n,**k):
    x=s[n-1]
    for a,b in k.items():
        x[a]=b
        if a in (x.get('lockedCopy') or {}): x['lockedCopy'][a]=b
put(1,dek="Up 2.41% at ₹21.71, against ₹22.1 a share. The Japanese deal still needs approvals.",sub="Up 2.41% at ₹21.71, against ₹22.1 a share. The Japanese deal still needs approvals.")
put(2,heading="Japan’s SMFG could own 62% of Yes Bank",dek="Yes Bank’s board approved the proposal. Regulators and shareholders must still clear it.",rows=[{"name":"New money planned","value":"Up to ₹53,180 crore"},{"name":"Investor","value":"SMBC, SMFG’s bank"}])
put(3,heading="Yes Bank ended 39 paise below deal price",dek="That is about 1.8%. It does not say if the deal will close.",bullets=["The deal price is set in the proposal.","The share price moves daily.","SMBC would gain control if the deal closes."])
put(4,heading="SMBC would pay for new Yes Bank shares",dek="The money would go into the bank as fresh capital.",copy=["Yes Bank expects net worth, assets minus debts, to rise from ₹53,268 crore to ₹1.2 lakh crore.","SMBC’s four Indian branches would merge in."])
put(5,heading="Yes Bank shareholders could get a chance to sell",dek="An open offer is an incoming owner’s bid to existing shareholders.",copy=["Eligible public shareholders could sell up to 26% of enlarged capital. If all is sold, SMBC could own 71.42%.","Watch for the offer price."])
put(6,heading="SMBC would choose most of Yes Bank’s board",dek="The board can have up to 15 directors.",copy=["SMBC’s choices would include executive directors, the people who run the bank day to day."])
put(7,heading="SMBC’s board rights would need over 50%",dek="With that stake, SMBC would name every director who is not independent.",bullets=["One exception: directors named by other existing shareholders.","Independent directors should have no ties to the owner."])
put(8,heading="Follow The Rupee Magazine for the decision on Yes Bank.",line="Follow The Rupee Magazine for the decision on Yes Bank.",dek="Still undecided: the approvals, and how many shareholders would sell.",cta="Still undecided: the approvals, and how many shareholders would sell.")
for x in s:
    r=next((r for r in rows if r['id']==x.get('cite')),None)
    if r and x['cite'] in('F02','F03','F04'): x['fact']=re.sub(r'^(F\d+ \| ).*?( \| )',lambda m:m[1]+r['text']+m[2],x['fact'],count=1)
json.dump(S,open(D+'carousel.json','w'),indent=2,ensure_ascii=False)
C=json.load(open(P+'cover-spec.json')); o=C['options'][0]; print('old cover dek',o['dek'])
o['dek']['lines']=["Up 2.41% at ₹21.71, against ₹22.1 a share.","The Japanese deal still needs approvals."]
json.dump(C,open(P+'cover-spec.json','w'),indent=2,ensure_ascii=False)
