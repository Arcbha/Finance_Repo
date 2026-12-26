"""run one stage command with a stand-in for every paid answer. Prompt → /tmp/w/v9/<step>-<n>.txt; my answer is read from <step>-<n>.json. Nothing is called or pushed."""
import sys,os,json,runpy
sys.path.insert(0,'engine'); D='/tmp/w/v9/'; n={}
os.environ.update(RM_STUDIO_ROLE_SOCKET='',RM_FLASH_RELAY='http://127.0.0.1:9',REQ='build-20261226-215900-midday-2026-12-26-v9')
import paid_calls,run_save
run_save.push=lambda *a,**k:None
WRAP={'deepseek':lambda t,s:({"content":[{"type":"text","text":t}],"usage":{"input_tokens":0,"output_tokens":0}} if s.startswith('facts') else [__import__('slide_build').slides_in(t) if s.startswith('slides') else json.loads(t),{"input_tokens":0,"output_tokens":0}])}
def ask(d,step,provider,request,send,files=()):
    n[step]=n.get(step,0)+1; b=f'{D}{step}-{n[step]}'
    text=request if isinstance(request,str) else '\n\n#### '.join(x if isinstance(x,str) else json.dumps(x,ensure_ascii=False) for x in request)
    open(b+'.txt','w').write(text)
    if not os.path.isfile(b+'.json'): print(f'>>> NEEDS {b}.json ({provider}, {len(text)} chars)'); raise SystemExit(9)
    t=open(b+'.json').read(); print(f'>>> stand-in answer {b}.json for {provider}')
    return (WRAP.get(provider,lambda t,s:t)(t,step)),paid_calls.key_of(step,provider,request,files),False
paid_calls.ask=ask
sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0],run_name='__main__')
