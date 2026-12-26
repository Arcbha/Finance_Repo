"""every committed state of a cover: was the chosen cover boxed, did its clip pass, and what the audit said"""
import json,subprocess,glob,re,sys
g=lambda *a: subprocess.run(['git',*a],capture_output=True,text=True).stdout
def at(c,p):
    try: return g('show',f'{c}:{p}')
    except Exception: return ''
for f in sorted(glob.glob('studio/carousels/*/.produce-loop.json')):
    s=f.split('/')[2]
    for c in reversed(g('log','--format=%h','origin/main','--',f).split()):
        try: L=json.loads(at(c,f))
        except Exception: continue
        rc=[x.get('rc') for x in L.get('calls') or [] if x.get('model')=='seedance']
        P=f'studio/posters/{s}-cover/'
        try: st=json.loads(at(c,P+'cover-settled.json'))
        except Exception: st={}
        pick=(at(c,f'studio/carousels/{s}/.cover-pick').strip() or st.get('chosen'))
        box={o['id']:[k for k in('label','claim','dek') if (o.get(k) or {}).get('plate')] for o in st.get('options') or []}
        a=at(c,f'studio/carousels/{s}/audit.txt')
        bad=[x[2:170] for x in a.splitlines() if x.startswith('✗') and re.search('over|loop|motion|clip',x,re.I)]
        print(L.get('at','')[:16],s,'pick',pick,'box',box,'rc',rc,L.get('problems'),bad)
