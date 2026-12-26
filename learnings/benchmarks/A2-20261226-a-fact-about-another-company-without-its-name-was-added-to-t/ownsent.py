"""which sentences top_up may add, with and without the check, on every saved deep dive with several articles. No calls; nothing is written."""
import glob, os, sys
os.chdir(sys.argv[1]); sys.path.insert(0, "engine")
import fact_pack as f
kept = out = posts = 0
for d in sorted(glob.glob("studio/carousels/midday-*") + glob.glob("studio/carousels/evening-*")):
    slug = d.split("/")[-1]; every = f.source_texts(slug)
    if len(every) < 2: continue
    posts += 1
    for sid, t in f.independent_sources(every).items():
        for x in f.sentences(t)[2:]:
            if not (9 <= len(x.split()) <= 32 and f.names(x[1:]) and x.endswith(".") and not f.ALONE.search(x) and not f.TARGET.search(x) and not f.ADVICE.search(x)): continue
            if f.of_the_story(x, sid, every): kept += 1
            else:
                out += 1
                if out % 25 == 1: print(slug, sid, x[:150])
print(posts, "posts with several articles ·", kept, "sentences may still be added ·", out, "are no longer")
