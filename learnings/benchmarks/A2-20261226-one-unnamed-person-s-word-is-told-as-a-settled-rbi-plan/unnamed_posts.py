"""python3 unnamed_posts.py <repository with unnamed-source.patch> — every saved post. No calls, nothing written."""
import glob, json, os, sys
os.chdir(sys.argv[1]); sys.path.insert(0, "engine")
import clear_copy as c, slide_build as S
n = 0
for p in sorted(glob.glob("studio/carousels/*/facts.json")):
    slug = p.split("/")[-2]
    try: pack, sl = S.facts(slug), json.load(open(f"studio/carousels/{slug}/carousel.json"))["slides"]
    except Exception: continue
    n += 1
    for i, ps in c.read(sl, pack, None, slug).items():
        for x in ps:
            if "told as settled" in x: print(slug, i, x)
print(n, "posts")
