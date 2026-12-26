# replay the review round's free part on the slides as the paid review saw them
import sys,json,subprocess,os,pathlib,shutil;sys.path.insert(0,'engine')
import repair_round as r
S='midday-2026-12-25-v2';d=pathlib.Path('studio/carousels')/S
old=json.loads(subprocess.run(f"git show 2c746de3c:{d}/carousel.json",shell=True,capture_output=True,text=True).stdout)
cur=json.load(open(d/'carousel.json'))
json.dump(old,open(d/'carousel.json','w'),ensure_ascii=False)
for x in ('.repair-round.json',):
    pass
try:
    rec=json.load(open(d/'cold-read.json'))
    f=r.review_findings(d,old,rec['export'])
    per={}
    for x in f:
        print(x['owner'],x['slide'],x['what'][:170],x['drop'],x.get('once',''))
        if x['owner']=='copy': per.setdefault(x['slide'],[]).append(x)
    print('GIVEN',json.dumps(r.finished_words(d,old),ensure_ascii=False))
    notes,whole=r.print_reviewer_words(d,old,per)
    print(notes,whole)
    for n in(2,3,4,5,6): print(n,{k:old['slides'][n-1].get(k) for k in('heading','dek','copy','bullets') if old['slides'][n-1].get(k)})
finally:
    subprocess.run('git checkout -q -- studio/carousels',shell=True)
