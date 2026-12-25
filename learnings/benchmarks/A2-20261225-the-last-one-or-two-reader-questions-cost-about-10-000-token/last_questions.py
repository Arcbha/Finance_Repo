import json,subprocess,re
R=__import__("sys").argv[1]      # a clone of the repository
g=lambda *a:subprocess.run(["git","-C",R,*a],capture_output=True,text=True).stdout
P=sorted({l.split("/")[2] for l in g("ls-tree","-r","--name-only","origin/main","studio/carousels").split("\n") if l.endswith("/steps.jsonl")})
fl=lambda s:re.sub(r"[^a-z0-9]+"," ",s.lower()).strip()
tok=n=0;pas=0
for s in P:
    rows=[json.loads(l) for l in g("show",f"origin/main:studio/carousels/{s}/steps.jsonl").split("\n") if l.strip()]
    L=[r for r in rows if r["step"]=="review" and r.get("calls") and r["at"]>"2026-12-24T18"]
    prev=None
    for r in L:
        p=[x for x in r.get("problems",[]) if "✓" not in x]
        rd=[x for x in p if re.match(r"slide \d+: ‘",x)];desk=[x for x in p if x.startswith("desk")];low=any("reader score" in x for x in p)
        t=sum(c.get("tokens") or 0 for c in r["calls"])
        tailp= prev is not None and prev
        if tailp: n+=1;tok+=t;pas+= (not rd and not desk and not low)
        prev=0<len(rd)<=2 and not desk and not low
        if prev:
            for x in rd: print(s,r["at"][5:16],x)
print("paid looks bought after a look that left only 1-2 reader questions, score 4+, desk clean:",n,tok,"passed",pas)
