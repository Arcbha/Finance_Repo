"""how many measured pairs each finished December post had, and which the review was never asked about (it is shown the first three). Saved slides, no model."""
import sys,glob,json,re;sys.path.insert(0,'engine')
import sameness as s
L=s.ledger(); n=0
for p in sorted(glob.glob('studio/carousels/*-2026-12-2[1-6]*/out/03.png'),key=lambda p:re.search(r'2026-12-\d\d',p)[0]):
    o=p.split('/')[2]
    if not glob.glob(f'studio/carousels/{o}/sameness.md'): continue
    try: a=s.asked(o)
    except Exception as e: print(o,e); continue
    left=[x[0] for x in a[3:]]
    miss=[x for x in left if not s.names_shared(L,o,x)]
    print(o,'pairs',len(a),'never asked',len(left),'unnamed',miss, 'closest not shown' if left and max(a,key=lambda x:x[1])[0] in left else '')
