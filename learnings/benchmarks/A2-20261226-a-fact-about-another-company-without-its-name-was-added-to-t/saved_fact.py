import os,sys,json,shutil
os.chdir(sys.argv[1]);sys.path.insert(0,"engine")
import fact_pack as f
s="midday-2026-12-26-v6"; rows=f.saved_rows(s)
print(len(rows),[(r["id"],r["status"],r.get("own_sentence")) for r in rows])
rel=[r for r in rows if r["id"]!="F07"]
out=f.top_up(s,rel,rows,len([r for r in rel if r["status"]=="OK"])+2)
print([ (r["id"],r["text"][:110]) for r in out if r not in rel])
