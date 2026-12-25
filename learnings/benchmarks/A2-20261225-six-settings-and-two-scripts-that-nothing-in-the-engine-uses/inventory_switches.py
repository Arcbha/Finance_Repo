"""Every switch in studio/model-routing.json and the code lines that read its name (tests and this file's own notes aside)."""
import json,re,subprocess,sys
from pathlib import Path
R=Path(sys.argv[1]).resolve(); r=json.load(open(R/'studio/model-routing.json'))
files=[f for f in subprocess.run(['git','ls-files','engine','scripts','.github','.claude','.opencode','src'],cwd=R,capture_output=True,text=True).stdout.split() if re.search(r'\.(py|sh|mjs|js|yml|ts|tsx|md|json)$',f) and 'fixtures' not in f]
T={f:(R/f).read_text(errors='ignore').split('\n') for f in files if (R/f).is_file()}
def walk(o,p=()):
    for k,v in o.items():
        yield p+(k,),v
        if isinstance(v,dict): yield from walk(v,p+(k,))
for p,v in walk(r):
    k=p[-1]
    if k=='note' or k.endswith('_note'): continue
    pat=re.compile(r'''["'`]'''+re.escape(k)+r'''["'`]|\.'''+re.escape(k)+r'''\b|["' ]'''+re.escape(k)+r'''["' ]''')
    hit=[f'{f}:{i}' for f,ls in T.items() for i,x in enumerate(ls,1) if pat.search(x) and not x.lstrip().startswith('#')]
    code=[h for h in hit if not Path(h.split(':')[0]).name.startswith('test_') and not h.split(':')[0].endswith('.md')]
    print('.'.join(p),'|',len(code),'code |',len(hit)-len(code),'tests/guides |',' '.join(code[:4]))
