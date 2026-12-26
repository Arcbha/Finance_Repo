"""the 8 looks with only the desk's own wording open, on the rule of the checkout this runs in (repository root)"""
import json,sys,copy
sys.path.insert(0,'engine'); import cold_read as c
E=[("evening-2026-12-24-v2","26T04:48"),("evening-2026-12-24-v4","26T08:09"),("midday-2026-12-19-v3","26T04:15"),("midday-2026-12-20-v3","25T23:52"),("midday-2026-12-25-v4","26T01:49"),("midday-2026-12-26-v7","26T10:55"),("postmarket-2026-12-16-v2","25T22:25"),("postmarket-2026-12-16-v2","25T22:26")]
D=dict(json.load(open('/tmp/first.json')))
for p,t in E:
    m=next(m for a,_,_,m in D[p] if a[8:16]==t); d=f'studio/carousels/{p}'; q=m['confusions'][0]; de=m['desk']
    b=copy.deepcopy(m); b['desk']['question']={"slide":q['slide'],"understood":True,"missing":"none","kind":"minor"}
    w=c.IN_DOUBT.search(q['why'])
    print('\n##',p,t,'score',m['score'],'n',len(m['confusions']),'today',bool(c.minor_question(d,m)),'| with a perfect desk answer',bool(c.minor_question(d,b)))
    print('  line:',q['line'],'\n  why:',q['why'],'\n  desk answer:',de.get('question'),'\n  doubt word:',w and w[0],'| told twice',c.told_twice(m,d),c.told_twice(m),'| fixes',de.get('fixes'),'voice',de.get('voice'),de.get('verdict'),'| bad figures',[f for f in de.get('figures') or [] if f.get('ok') is not True],'| fresh',(m.get('freshness')or{}).get('verdict'))
    print('  desk why:',de.get('why'))
