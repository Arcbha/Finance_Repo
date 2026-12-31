"""insurance trial: words by hand from the saved facts, for an offline demonstration. No model is called. Pictures and colours are the bought ones."""
import json,sys
slug='evening-2026-12-30-v3'; D=f'studio/carousels/{slug}/'
S=json.load(open(D+'carousel.json')); s=S['slides']
def put(n,drop=(),**k):
    x=s[n-1]
    for a in drop: x.pop(a,None)
    for a,b in k.items():
        x[a]=b
        if a in (x.get('lockedCopy') or {}): x['lockedCopy'][a]=b
put(2,heading="State-run insurers' motor claims reached 110.3% of premium",dek="Motor claims alone cost them more than the premium they earned in FY26.",
    rows=[{"name":"State-run insurers, FY22","value":"93.2%"},{"name":"Private insurers, FY26","value":"about 74%"}])
put(3,('copy',),heading="Private insurers set aside more for each pending claim",dek="These are averages at the end of March. The money is reserved, not yet paid.",block="rows",blockFixed="rows",
    rows=[{"name":"State-run insurers","value":"₹8.3 lakh"},{"name":"Private insurers","value":"₹10 lakh"}])
put(4,dek="Families claiming for a road death have not received the money. Insurers hold it until a case is settled.",copy=["For an injury claim, the average is ₹4.7 lakh."])
put(5,('rows',),heading="₹20,758 crore is tied to claims pending over five years",dek="The Reserve Bank's report suggests that larger, contested claims stay unresolved the longest.",block="para",blockFixed="para",
    copy=["These old claims hold 25.8% of the reserves at state-run insurers and 20% at private ones."])
put(6,dek="Yet they hold less of the money set aside: 20 private insurers have the larger part.",
    rows=[{"name":"Four state-run insurers","value":"₹41,373 crore"},{"name":"20 private insurers","value":"₹50,554 crore"}])
put(7,('bullets',),dek="It happened during a drive organised by the insurance regulator, Irdai.",block="para",blockFixed="para",
    copy=["Motor accident tribunals decide compensation after a crash. At the end of March, more than 1 million claims were pending."])
put(8,line="Follow The Rupee Magazine for the next count of pending accident claims.",heading="Follow The Rupee Magazine for the next count of pending accident claims.",dek="Watch whether the count falls, and how old the open claims are.",cta="Watch whether the count falls, and how old the open claims are.")
json.dump(S,open(D+'carousel.json','w'),indent=2,ensure_ascii=False)
