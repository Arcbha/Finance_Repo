"""every inner slide of every saved post as the one changed slide: is every fact with one of its figures, and its cited fact, still in the short pack?"""
import sys,glob,json,re
sys.path.insert(0,'engine')
import cold_read,short_recheck as Q
n=bad=whole=0
for f in glob.glob('studio/carousels/*/notes.md'):
    s=f.split('/')[2]
    try: full=cold_read.desk_pack(s).read_text(); spec=json.load(open(f'studio/carousels/{s}/carousel.json'))
    except Exception: continue
    if '## Confirmed' not in full: continue
    F={m[1]:m[2] for m in re.finditer(r'(?m)^- ([A-Za-z]+\d*\w*): (.*)',full)}
    if not F: continue
    try: words=Q.printed(s,spec)
    except Exception: continue
    for i in range(1,len(spec['slides'])+1):
        p=Q.pack(s,full,[i]); n+=1; whole+=p==full
        need={k for k,v in F.items() if Q.figures(v)&Q.figures(words[i])}|(Q.cited(spec['slides'][i-1])&set(F))
        miss=[k for k in need if f'- {k}: ' not in p]
        if miss: bad+=1; print(s,i,miss)
print(n,'slides,',whole,'get the whole pack,',bad,'lose a fact with one of their figures')
