"""Which engine/ and scripts/ files a production path imports or runs. Offline, reads the checkout only.
usage: inventory_scripts.py <checkout>. A name in a comment or docstring is never taken as a use; it is shown separately."""
import ast,io,re,subprocess,sys,tokenize
from collections import deque
from pathlib import Path
R=Path(sys.argv[1]).resolve()
files=[f for f in subprocess.run(['git','ls-files'],cwd=R,capture_output=True,text=True).stdout.split('\n') if f]
code=[f for f in files if re.match(r'(engine|scripts)/[^/]+\.(py|sh|mjs|js)$',f) or re.match(r'\.github/scripts/.+',f)]
stem={Path(f).stem:f for f in code if f.endswith('.py')}
tests={f for f in code if Path(f).name.startswith('test_') or f.endswith('.test.mjs')}
subj=[f for f in code if f not in tests]
NAME={Path(s).name:s for s in subj}
import functools
def strip_py(t):
    """code with comments and docstrings blanked; strings kept (they name scripts to run)"""
    try: tree=ast.parse(t)
    except SyntaxError: return t,set()
    L=t.split('\n'); kill=set(); imp=set()
    for n in ast.walk(tree):
        if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(getattr(n.body[0],'value',None),ast.Constant) and isinstance(n.body[0].value.value,str):
            kill|=set(range(n.body[0].lineno,n.body[0].end_lineno+1))
        if isinstance(n,ast.Import): imp|={a.name.split('.')[0] for a in n.names}
        if isinstance(n,ast.ImportFrom) and n.module: imp|={n.module.split('.')[0]}|{a.name for a in n.names if n.module in('engine','scripts')}
        if isinstance(n,ast.Call) and getattr(n.func,'attr',getattr(n.func,'id','')) in('import_module','__import__') and n.args and isinstance(n.args[0],ast.Constant): imp.add(str(n.args[0].value).split('.')[-1])
    out='\n'.join('' if i in kill else x for i,x in enumerate(L,1))
    try:
        rows=out.split('\n')
        for tk in tokenize.generate_tokens(io.StringIO(t).readline):
            if tk.type==tokenize.COMMENT: r,c=tk.start; rows[r-1]=rows[r-1][:c]
        out='\n'.join(rows)
    except Exception: pass
    return out,imp
@functools.lru_cache(None)
def uses(f):
    p=R/f
    if not p.is_file(): return set(),set()
    t=p.read_text(errors='ignore'); imp=set()
    if f.endswith('.py'): c,imp=strip_py(t)
    elif f.endswith(('.sh','.yml')): c='\n'.join(re.sub(r'(^|\s)#.*','',x) for x in t.split('\n'))
    elif f.endswith(('.mjs','.js','.ts')): c=re.sub(r'(^|\s)//.*|/\*.*?\*/','',t,flags=re.S if False else 0)
    else: c=t
    got={stem[i] for i in imp if i in stem}
    find=lambda x:{NAME[m] for m in re.findall(r'(?<![\w.-])[\w-]+\.(?:py|sh|mjs|js)(?!\w)',x) if m in NAME}
    got|=find(c); said=find(t)-got
    # `python3 -c "import x"` inside shell and workflow text, and Path("engine")/"x" stems
    if f.endswith(('.sh','.yml','.mjs')) or f.endswith('.md') or f.startswith('engine/prompts'):
        for m in re.finditer(r'\bimport ([\w, ]+)|\bfrom (\w+) import',c):
            for x in re.split(r'[,\s]+',(m[1] or m[2] or '')):
                if x in stem: got.add(stem[x])
    return got-{f},said
G={f:uses(f) for f in subj}
def reach(roots):
    seen=set(); q=deque(roots)
    for r in list(q):
        pass
    while q:
        f=q.popleft()
        if f in seen: continue
        seen.add(f); q.extend((G[f] if f in G else uses(f))[0]-seen)
    return seen
wf=[f for f in files if f.startswith('.github/workflows/')]
TRIAL={'tests.yml','coordinator-bench.yml','copy-bench.yml','failure-replay.yml','postmarket-provider-trial.yml','wake-trial.yml','market-probe.yml','learnings-check.yml'}
prod=[f for f in wf if Path(f).name not in TRIAL]+['engine/build_now.py','engine/produce.py','engine/kick.sh']
prompts=[f for f in files if f.startswith('engine/prompts/')]
P=reach(prod+prompts)
T=reach([f for f in wf if Path(f).name in TRIAL])
A=reach([f for f in files if f.startswith(('.claude/','.opencode/','.devcontainer/')) or f in('package.json','AGENTS.md','CLAUDE.md','opencode.json') or re.match(r'(engine|studio)/(.+/)?[^/]+\.md$',f) and not re.match('studio/(carousels|journal|jobs|posters|reels|editor-assets|artwork|bookmarks|popculture)/',f)])
S=reach(tests)
rows=[]
for s in subj:
    if s in P: continue
    by=sorted(x for x in subj if s in G[x][0]); ts=sorted(t for t in tests if s in uses(t)[0])
    rows.append((s,'trial workflow' if s in T else 'person or agent (command, npm script or guide)' if s in A else 'tests only' if ts else 'another unused tool' if by else 'nothing',by,ts))
print(len(subj),'files;',sum(s in P for s in subj),'on a production path')
for r in sorted(rows,key=lambda r:(r[1],r[0])): print(f'{r[1]:<46} {r[0]:<42} used by {[Path(x).name for x in r[2]]} tests {[Path(x).name for x in r[3]][:4]}')
