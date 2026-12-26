import json,glob,re
MOVE=re.compile(r"(?i)\b(closed|closes|closing|ended|ends|settled|finished|opened|traded|trading|trades|quoted)(?: the (?:day|session|week))?(?: (?:by|about|around|nearly|over))? (\d[\d.]*(?:%| per ?cent)) (?=(?:at|to|on)\b)")
DIR=re.compile(r"(?i)\b(?:up|down|high|higher|low|lower|rose|risen|rise|fell|fall\w*|gain\w*|loss\w*|lost|losing|jump\w*|slid\w*|slip\w*|drop\w*|declin\w*|surg\w*|climb\w*|rall\w*|above|below|premium|discount|green|red|plus|minus|weak\w*|strong\w*|advanc\w*|shed|tumbl\w*|plung\w*)\b|[+−-]\s?\d")
n=0
for f in sorted(glob.glob('studio/carousels/*/facts.json')):
    for r in json.load(open(f)).get('facts',[]):
        n+=1; t=r.get('text') or ''
        if MOVE.search(t): print(f.split('/')[2],r['id'],r['status'],bool(DIR.search(t)),t[:200])
print('facts',n)
k=h=0
for f in glob.glob('studio/carousels/*/sources/S*.md')+glob.glob('news/**/*.md',recursive=True):
    k+=1; seen=set()
    for s in re.split(r'(?<=[.!?])\s+',open(f,errors='ignore').read()):
        if MOVE.search(s): h+=1; print('  ART',f[-60:],'DIR' if DIR.search(s) else '---', s[:200].replace('\n',' '))
print('articles',k,h)
