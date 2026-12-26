"""python3 plural_caps.py <engine folder> <repository> — words the facts print in capitals that the slides would set small. Reads only."""
import glob, json, re, sys
sys.path.insert(0, sys.argv[1])
import preflight as p
for f in sorted(glob.glob(sys.argv[2] + "/studio/carousels/*/notes.md")):
    notes = open(f).read(); extra = p.notes_acronyms(notes)
    rows = [l for l in notes.splitlines() if re.match(r"\s*\|?\s*F\d+\b", l)]
    said = [(l.strip().strip("|").split("|") + [""])[1] for l in rows]
    gone = {w for t in said for w in re.findall(r"\b([A-Z]{3,6})s?\b", t) if p._decap("the " + w, extra) != "the " + w}
    if gone: print(f.split("/")[-2], sorted(gone))
