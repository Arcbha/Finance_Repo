cd /tmp/w/demo/repo; S=evening-2026-12-30-v3; V=/tmp/v/bin/python
export GIT_CONFIG_GLOBAL=/dev/null STUDIO_CHROME=/opt/pw-browsers/chromium
cp studio/carousels/$S/carousel.json /tmp/w/fixed-base.json; mkdir -p /tmp/w/fx/r18; D=studio/carousels/$S; rm -rf /tmp/w/fixed-dir; cp -r $D /tmp/w/fixed-dir; rm -f /tmp/w/fx/r18/*
for i in 0 1 2 3 4; do
rm -rf $D; cp -r /tmp/w/fixed-dir $D
$V - $i <<'P'
import sys,json;sys.path.insert(0,'engine')
import repair_round as r, art_direction as a
from pathlib import Path
S='evening-2026-12-30-v3'; p=Path(f'studio/carousels/{S}/carousel.json'); s=json.loads(p.read_text()); x=list(json.load(open('/tmp/w/gen/shots.json')).items())
pick=[v for k,v in x if k[:2] in('A2','A3','J2','J3','U1')][int(sys.argv[1])]
fa,ar=pick.pop('_fact'),pick.pop('_art'); d=p.parent
f=json.loads((d/'facts.json').read_text()); f['facts'].append({**f['facts'][0],'id':'F99','text':fa,'sources':['S99']}); [f['facts'][-1].pop(k,None) for k in('cited','compare','values','quotes')]; (d/'facts.json').write_text(json.dumps(f))
g=json.loads((d/'sources.json').read_text()); g.append({**g[0],'id':'S99'}); (d/'sources.json').write_text(json.dumps(g)); (d/'sources/S99.md').write_text(ar)
t=s['slides'][4]; [t.pop(k,None) for k in('cite','facts')]; row='F99 | '+fa+' | Test readers | S99 | — | OK'; nn=(d/'notes.md').read_text().split('\n'); i=max(k for k,l in enumerate(nn) if l.startswith('| F')); nn.insert(i+1,'| '+row+' |'); (d/'notes.md').write_text('\n'.join(nn)); t['fact']=row; t['cite']='F99'; t.update(pick); t.pop('labels',None); t['lockedCopy']={k:pick[k] for k in('heading','dek')}; p.write_text(json.dumps(s,ensure_ascii=False,indent=1))
print(pick['heading'],r.compose_slides(S,{5}) or 'ok')
P
timeout 170 $V engine/carousel.py $S --no-preview > /tmp/w/fx/r18/$i.log 2>&1; cp studio/carousels/$S/out/05.png /tmp/w/fx/r18/$i.png; done
cp /tmp/w/fixed-base.json studio/carousels/$S/carousel.json
rm -rf $D; cp -r /tmp/w/fixed-dir $D
