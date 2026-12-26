"""does any slide tell the reason that the cover's own confirmed fact gives? Every saved carousel with a facts.json. No calls, nothing written.
usage: python3 lead_reason.py <repository>"""
import glob, json, os, re, sys
REASON = re.compile(r"(?i)\b(citing|because(?: of)?|due to|owing to|amid|on account of|blaming|prompted by|driven by|led by|after)\b ([^.;]{8,140})")
SMALL = set("that this with from their they them have been were will would could which into over more than company shares share stock price market after before because".split())
stem = lambda w: re.sub(r"(?:ity|ile|ing|ed|es|s|e)$", "", w.lower())[:7]
def words(t): return {stem(w) for w in re.findall(r"[A-Za-z]{4,}", t) if w.lower() not in SMALL}
def text(s):
    out = []
    def walk(x):
        if isinstance(x, str): out.append(x)
        elif isinstance(x, dict): [walk(v) for v in x.values()]
        elif isinstance(x, list): [walk(v) for v in x]
    for k in ("title", "heading", "dek", "sub", "copy", "bullets", "items", "rows", "line"): walk(s.get(k))
    return " ".join(out).replace("*", "")
def missing(slides, fact):
    m = REASON.search(fact)
    if not m: return None
    head = words(fact[:m.start()])                       # the event's own words are no reason
    why = words(m[2]) - head
    if not why: return None
    return "" if why & words(" ".join(map(text, slides))) else f"{m[1]} {m[2]}"
if __name__ == "__main__":
    os.chdir(sys.argv[1]); had = lost = 0
    for d in sorted(glob.glob("studio/carousels/*/")):
        try:
            F = json.load(open(d + "facts.json"))["facts"]; S = json.load(open(d + "carousel.json"))["slides"]
        except (OSError, ValueError, KeyError): continue
        cite = str(S[0].get("cite") or "")
        for f in F:
            if f.get("status") == "OK" and re.search(rf"\b{f['id']}\b", cite):
                r = missing(S, f["text"])
                if r is None: continue
                had += 1; lost += bool(r)
                print("MISSING" if r else "told   ", d.split("/")[2], f["id"], (r or REASON.search(f["text"])[0])[:150])
    print(had, "cover facts give a reason ·", lost, "posts never tell it")
