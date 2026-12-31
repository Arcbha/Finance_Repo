"""insurance trial, second demonstration: words by hand from the saved facts. No model is called. Pictures and colours are the bought ones. Each slide keeps its layout;
the oldest cases move to slide 2, so the post goes from the pending sum to its oldest part."""
import json
slug='evening-2026-12-30-v3'; D=f'studio/carousels/{slug}/'
S=json.load(open(D+'carousel.json')); s=S['slides']; C=json.load(open(D+'color.json'))
s[1],s[4]=s[4],s[1]                                       # the ₹20,758 crore slide and the 110.3% slide change places, each with its own colours
s[1]['slot'],s[4]['slot']=s[4].get('slot'),s[1].get('slot')
if s[4]['slot'] is None: s[4].pop('slot')
c=C.get('slides') or {}
if '2' in c or '5' in c: c['2'],c['5']=c.get('5'),c.get('2')
json.dump(C,open(D+'color.json','w'),indent=2,ensure_ascii=False)
def put(n,drop=(),**k):
    x=s[n-1]
    for a in drop: x.pop(a,None)
    for a,b in k.items():
        x[a]=b
        if a in (x.get('lockedCopy') or {}): x['lockedCopy'][a]=b
put(2,('rows','composition'),heading="₹20,758 crore is tied to claims pending over five years",dek="The figure is in the Reserve Bank of India's report, for the end of March.",block="para",blockFixed="para",
    copy=["These old claims hold 25.8% of the reserves at state-run insurers and 20% at private ones."])
s[1]['pictureOrder'].update(page='bleed',at='full page')
put(3,('copy',),heading="Private insurers set aside more for each pending claim",dek="These are average reserves for third-party motor claims at the end of March.",block="rows",blockFixed="rows",
    rows=[{"name":"State-run insurers","value":"₹8.3 lakh"},{"name":"Private insurers","value":"₹10 lakh"}])
put(4,dek="It is an average reserve for families claiming for a road death. A tribunal may award more or less.",copy=["For an injury claim, the average is ₹4.7 lakh."])
put(5,heading="State-run insurers' motor claims reached 110.3% of premium",dek="Motor claims were larger than the motor premium they earned in FY26.",
    rows=[{"name":"State-run insurers, FY22","value":"93.2%"},{"name":"Private insurers, FY26","value":"about 74%"}])
put(6,dek="Yet they hold less of the money set aside: 20 private insurers have the larger part.",
    rows=[{"name":"Four state-run insurers","value":"₹41,373 crore"},{"name":"20 private insurers","value":"₹50,554 crore"}])
put(7,('bullets',),heading="Insurers resolved 57,403 tribunal matters in November",dek="It happened during a drive organised by the insurance regulator, Irdai.",block="para",blockFixed="para",
    copy=["The last full count of pending claims is older. It was more than 1 million at the end of March."])
end="Follow The Rupee Magazine for the next count of pending accident claims."; dek="Watch how many are older than five years."
put(8,line=end,heading=end,dek=dek,cta=dek)
json.dump(S,open(D+'carousel.json','w'),indent=2,ensure_ascii=False)
