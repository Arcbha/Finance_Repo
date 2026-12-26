import sys,json;sys.path.insert(0,'engine')
import edition_flow as ef,trial_facts,edition_clock as ck
trial_facts.run=lambda *a,**k:"FACTS DONE (stub, no model asked)"
S='midday-2026-12-26-v8'; d=ef.folder(S)
print('before',[(r.get('ok'),r.get('why') or r.get('error')) for r in json.loads((d/'sources.json').read_text())])
print('exit',ef.facts(S)); print('after',[(r.get('ok'),r.get('words')) for r in json.loads((d/'sources.json').read_text())]); print(ck.line(S)[-120:])
