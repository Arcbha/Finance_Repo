"""What the full review would send for each post that has a measured-pairs sheet, before and after. Saved files, no calls.
usage: measure.py <copy before> <copy after>"""
import glob
import os
import statistics as st
import subprocess
import sys

CODE = ("import os,sys;os.environ['RM_SMALL_REVIEW']='1';sys.path.insert(0,'engine');import cold_read as c,small_review as s;"
        "print('EST',s.estimate(c.inline_messages(sys.argv[1],True)))")
rows = []
posts = [f.split("/")[-3] for f in sorted(glob.glob(sys.argv[1] + "/studio/carousels/*/cold-read/measured-pairs.jpg"))]
for p in posts:
    got = [subprocess.Popen([sys.executable, "-c", CODE, p], cwd=c, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for c in sys.argv[1:3]]
    try:
        a, b = (int(x.communicate()[0].rsplit("EST", 1)[1]) for x in got)
    except (IndexError, ValueError):
        print(p, "not measured")
        continue
    rows.append((a, b, a - b))
    print(p, a, "->", b, flush=True)
print("median", [st.median(x) for x in zip(*rows)], len(rows), "posts")
