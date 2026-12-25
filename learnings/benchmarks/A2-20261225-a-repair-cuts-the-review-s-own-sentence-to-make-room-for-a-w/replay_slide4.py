"""slide 4 of the saved post, before the last repair, given the review's line again. Run from the repository root."""
import json,sys,subprocess; sys.path.insert(0,'engine')
import repair_round as R, slide_build as S
slug='postmarket-2026-12-16-v2'; d=f'studio/carousels/{slug}/'
sp=json.loads(subprocess.run(['git','show','bfa97944cd13030f5b3c98f144c0eee93af36222'+':'+d+'carousel.json'],capture_output=True,text=True).stdout)
s=sp['slides'][3]; print('BEFORE',s['dek'],s['copy'])
print(R.one_answer(sp,4,[R.finding('copy','desk: replace the dek',4,set())],{'dek':"This bond is a loan to India's government, repaid in 2036. Higher yields mean lower prices."},S.facts(slug),None,True))
s=sp['slides'][3]; print('AFTER',s['heading'],'|',s['dek'],s['copy'],S.check_all(sp,[4],S.facts(slug),S.layouts()))
