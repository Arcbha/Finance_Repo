"""which saved words the 21:10 review's dek became, and why the fuller version was refused (actual saved inputs)"""
import json,sys; sys.path.insert(0,'engine')
import repair_round as R, slide_build as S, copy
slug='postmarket-2026-12-16-v2'; sp=json.load(open(f'studio/carousels/{slug}/carousel.json')); pack=S.facts(slug)
old="A bond is a loan; its yield is the return. Yields rise when prices fall."
new="This bond is a loan to India's government, repaid in 2036. Higher yields mean lower prices."
W=["'yields' unexplained ('Bond yields rise') — say on this slide what it does","explain Yields at first use, in the sentence that uses it"]
base=None
for name,dek in [('old',old),('review',new)]+[(f'version {i+1}',v) for i,v in enumerate(R.with_meaning(old,new,W))]+[('printed',sp['slides'][3]['dek'])]:
    q=copy.deepcopy(sp); q['slides'][3]['dek']=dek
    print(name,'|',len(dek.split()),'words |',dek,'\n   ',list({**R.complaints(q,4,pack),**R.writing(q,4)}.values()), S.check_all(q,[4],pack,S.layouts()))
