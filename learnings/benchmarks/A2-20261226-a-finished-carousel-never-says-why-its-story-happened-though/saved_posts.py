"""python3 saved_posts.py <repository with the patch> — runs reason_lost on every saved carousel with facts. No calls."""
import glob, json, os, sys
os.chdir(sys.argv[1]); sys.path.insert(0, "engine")
import clear_copy as c
n = given = 0
for d in sorted(glob.glob("studio/carousels/*/")):
    try: F = {f["id"]: f for f in json.load(open(d + "facts.json"))["facts"]}; S = json.load(open(d + "carousel.json"))["slides"]
    except (OSError, ValueError, KeyError): continue
    n += 1; given += any(c.GIVEN.search(str((F.get(x) or {}).get("text") or "")) for x in c.cited(S[0]))
    if r := c.reason_lost(S, F): print(d.split("/")[2], r)
print(n, "posts ·", given, "whose cover fact gives a reason")
