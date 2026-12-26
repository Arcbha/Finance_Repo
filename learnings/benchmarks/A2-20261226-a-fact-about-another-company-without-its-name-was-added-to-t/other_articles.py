"""which sentences of OTHER articles top_up may add under #763, on each saved deep dive. No calls, no writes."""
import glob,os,sys,json
os.chdir(sys.argv[1]);sys.path.insert(0,"engine")
import fact_pack as f
n=0
for d in sorted(glob.glob("studio/carousels/midday-*")+glob.glob("studio/carousels/evening-*")):
    slug=d.split("/")[-1]
    try: every=f.source_texts(slug); rows=json.load(open(d+"/facts.json"))["facts"]
    except Exception as e: continue
    if len(every)<2: continue
    texts=f.independent_sources(every); first=next(iter(texts))
    ok=[r for r in rows if r.get("status")=="OK" and not r.get("own_sentence")]
    stood={s for r in ok for s in [*(r.get("cited") or []),*(r.get("verified_in") or [])]}
    lead=set(f.names(texts[first].partition("\n")[0].removeprefix("# ")))-f.COMMON
    for sid,t in texts.items():
        if sid==first: continue
        hd=set(f.names(t.partition("\n")[0].removeprefix("# ")))-f.COMMON
        print("##",slug,sid,"stood" if sid in stood else "NOT stood","lead",sorted(lead)[:6],"| other",sorted(hd)[:6])
        if sid not in stood: continue
        for x in f.sentences(t)[2:]:
            if set(f.names(x))&hd and not set(f.names(x))&lead and 9<=len(x.split())<=32 and f.names(x[1:]) and x.endswith(".") and not f.ALONE.search(x) and not f.TARGET.search(x) and not f.ADVICE.search(x):
                n+=1; print("   +",x[:170])
print(n,"sentences name the other article's subject and nothing of the lead")
