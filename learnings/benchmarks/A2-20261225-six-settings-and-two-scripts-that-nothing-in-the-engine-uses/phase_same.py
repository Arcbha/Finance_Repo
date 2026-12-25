import json,subprocess,sys
code='''import sys,json,glob,os
sys.path.insert(0,"engine")
import post_budget as p, editorial_coordinator as e, produce, edition_flow
slugs=sorted({s for s in json.load(open("slugs.json"))})+[None]
import re
names=sorted(set(re.findall(r'"(\\d+_\\w+|article_figures)"',open("main1/studio/model-routing.json").read())))
print(json.dumps([[s,[n for n in names if p.phase_on(n,s)],bool(s) and e.copy_rules_on(s),bool(s) and produce.controller_on(s),bool(s) and produce.words_first(s)] for s in slugs]))'''
print(len(sys.argv)); r=[json.loads(subprocess.run([sys.executable,'-c',code],cwd=c,capture_output=True,text=True,check=True).stdout.splitlines()[-1]) for c in('main1','pp21')]
d=[(x,y) for x,y in zip(*r) if ([x[0],[n for n in x[1] if n not in ('0_budget','1_repair_engine')],*x[2:]]!=y)]; print(len(r[0]),'posts compared,',len(d),'differ',{n for x,y in d for n in set(x[1])^set(y[1])})
