"""Print ground/accent/counter of the newest carousel color.json files (palette novelty check)."""
import json, glob, os
fs = sorted(glob.glob("studio/carousels/*/color.json"), key=os.path.getmtime, reverse=True)[:7]
for f in fs:
    d = json.load(open(f))
    print(f.split("/")[2], d.get("ground"), d.get("accent"), d.get("counter"), d.get("type"))
