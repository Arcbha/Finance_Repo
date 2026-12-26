import sys;sys.path.insert(0,'engine')
import creative_director as cd, cover_build as cb
S='midday-2026-12-26-v8'
H=["RBI *weighs* relief for gold loan lenders","RBI may *relax* gold loan rules","Gold loan lenders *ask* the RBI for relief","Gold lenders *seek* RBI relief as gold falls","Gold loan lenders *want* a softer rule","IIFL Finance *stops* all gold auctions","IIFL Finance *suspends* gold auctions","IIFL Finance *halts* every gold auction","Gold falls. Lenders *turn* to the RBI","RBI *considers* help for gold lenders","RBI *explores* gold loan relief","₹23 trillion of gold loans *under pressure*","Gold loans grew *61%*. Now lenders want help","Your pledged gold may get *two more years*","Gold loan growth *slows* to 67%", "RBI *reviews* gold loan rules","Gold lenders *press* RBI for relief"]
for h in H:
    o={"id":"a","claim":{"lines":[h]},"label":{"text":""},"dek":{"text":"A fall in gold prices puts borrowers and lenders under pressure"}}
    r=cd.cover_headlines({"options":[o]},S)+cb.fact_words(o,S)+cb.told_negatives(o)
    print('OK ' if not r else 'NO ',h,'|',[x[:230] for x in r])
