"""today.py <slug> <early commit> <main commit> <out.json> [good|saved] — the whole post from `facts` on today's engine with the FIRST answers each model gave"""
import sys, os, json, re, tempfile, shutil, subprocess, time, threading, base64
from io import BytesIO
from pathlib import Path
ROOT=Path.cwd(); sys.path.insert(0,str(ROOT/"engine"))
import replay_history as H, edition_case as ec, rehearse as rh
slug,early,main,out=sys.argv[1:5]; mode=(sys.argv[5:] or ["good"])[0]; start=(sys.argv[6:] or ["facts"])[0]; REAL=Path(tempfile.mkdtemp(prefix="today-real-")); loc=threading.local(); used=[]
KEEP={"sources","sources.json","subject.json","market-context.json","market-gate.json","market-evidence.json","session.json","gift-nifty.json","taste-sheet.jpg","palette-seeds.json","palette-seeds.jpg","recent.jpg"}
os.environ.update(REQ="history",GITHUB_RUN_ID="1",GITHUB_RUN_ATTEMPT="1")
row={"id":"today","slug":slug,"commit":main,"stage":"facts","cause":"","outage":False,"testable":True}
with H.alone(): sb=rh.scratch(slug,None)
work=Path(tempfile.mkdtemp(prefix="today-"));log=[];studio=relay=None
def answers(d,into):
    calls=H.read(d/".paid-calls.json");calls=calls.get("calls",calls)
    rows=sorted(calls.values(),key=lambda v:str(v.get("at") or ""));firstreq={};o={};into.mkdir(parents=True);rev=None
    for v in rows:
        k=H.ANSWERS.get(v["step"]);got=H.said(v) or v.get("earlier_reply")
        if v["step"]=="review" and got and not rev: rev=got
        if not k or not got: continue
        if firstreq.setdefault(k,v["req"])!=v["req"]: continue
        o.setdefault(k,[]).append(got["content"][0]["text"] if k=="facts" else json.dumps({"slides":got[0]},ensure_ascii=False) if k=="words" else got)
    for k,t in o.items():
        if k!="creative":
            for n,x in enumerate(t,1): (into/f"{k}{'' if n==1 else f'-{n}'}.json").write_text(x)
    return o,rev,firstreq
try:
    d=H.lay(row,sb); H.of_its_day({**row,"commit":early},sb); rh.on_controller(sb,slug)
    rows=[r for r in H.read(H.INDEX)["builds"] if r["slug"].split("-")[0]==slug.split("-")[0]]
    got,rev,fr=answers(d,work/"answers"); print({k:len(v) for k,v in got.items()},fr,"review",bool(rev))
    ec.write(work/"web.json",H.pages(d))
    for f in (d/"assets/seedream").glob(f"{slug}-s?.png"): shutil.copy(f,REAL/f.name)
    for p in list(d.iterdir()):
        if p.name not in KEEP: shutil.rmtree(p) if p.is_dir() else p.unlink()
    pc=sb/f"studio/posters/{slug}-cover/assets"
    for f in [*(pc/"seedream").glob("option-?.png"),*(pc/"seedance").glob("loop.mp4")]: shutil.copy(f,REAL/f.name)
    shutil.rmtree(sb/f"studio/posters/{slug}-cover",ignore_errors=True)
    if start=="plan":
        for n in ("facts.json","facts.md","notes.md"):
            r=H.git("show",f"{early}:studio/carousels/{slug}/{n}"); r.returncode or (d/n).write_text(r.stdout)
    ec.offline_web(sb);ec.own_faces(sb);sys.path.insert(0,str(sb/"engine"))
    relay=ec.Relay(work/"answers");plans=list(got.get("plan") or ["{}"]);opus=list(got.get("creative") or [])
    studio=rh.Studio(sb,slug,rh.creative_answer(sb,slug,borrow=H.lend_cover(sb,slug)),rh.review_answer(slug,True,phrases=rh.seen_before(sb,slug)))
    good,others=studio.review,studio.reply
    if mode=="saved" and rev: studio.review=(rev["results"],rev.get("result") or "") if isinstance(rev,dict) and rev.get("results") else good
    def image(key,payload):
        from PIL import Image
        n=str(getattr(loc,"ask",{}));cover="4:5" in payload["prompt"];w,h=(int(x) for x in payload["size"].split("x"))
        m=re.search(r"-s(\d)\b",n) or re.search(r"'slide': '?(\d)",n)
        o=re.search(r"option-?([a-c])|'(?:option|name|id)': '([a-c])'",n)
        cov=o and (o[1] or o[2]) or "ac"[len([u for u in used if "option" in u])%2]
        f=REAL/(f"option-{cov}.png" if cover or not m else f"{slug}-s{m[1]}.png")
        used.append(f"{f.name}:{f.is_file()}")
        if not f.is_file(): return old(key,payload)
        im=Image.open(f).convert("RGB").resize((w,h));b=BytesIO();im.save(b,"PNG")
        return {"data":[{"b64_json":base64.b64encode(b.getvalue()).decode(),"size":payload["size"]}],"usage":{"generated_images":1,"output_tokens":1}}
    old=studio.image;studio.seedream.request_image=image
    if (REAL/"loop.mp4").is_file(): studio.loops=[REAL/"loop.mp4"]
    def reply(role,brief):
        if role.startswith("seed"): loc.ask=json.loads(brief)
        q={"coordinator-call":plans,"creative-call":opus}.get(role)
        if not q:return others(role,brief)
        studio.calls.append((role,len(brief)));return {"model":"stand-in","result":ec.take(q)}
    studio.reply=reply
    import produce
    env={**rh.clean_env(studio.sock),"RM_CASE":str(work),"RM_FLASH_RELAY":relay.url}
    (sb/f"studio/jobs/{slug}.json").unlink(missing_ok=True)
    subprocess.run([sys.executable,"engine/jobs.py","start",slug,"rehearsal","--pipeline","carousel"],cwd=sb,env=env,capture_output=True)
    todo=H.NAMES[H.NAMES.index(start):];stages=[s for s in produce.stages_for(slug) if s.name in todo];mended=[]
    while stages:
        st=stages.pop(0);a,b=len(relay.calls),len(studio.calls)
        cmd=[produce.fill(x,slug) for x in st.cmd];cmd[0]=sys.executable if cmd[0]=="python3" else cmd[0]
        se={**produce.stage_env(st,env),"PATH":f"{Path(sys.executable).parent}:{env.get('PATH','')}"}
        r=subprocess.run(cmd,cwd=sb,env=se,capture_output=True,text=True);ok=r.returncode==0;how="pass" if ok else "fail"
        if not ok and st.name=="review" and subprocess.run([sys.executable,"-c",rh.READER,slug],cwd=sb,env=se,capture_output=True).returncode==0: ok,how=True,"reader-only"
        rec={"stage":st.name,"used":used[:],"how":how,"deepseek":relay.calls[a:],"roles":studio.calls[b:]}
        if not ok: rec["lines"]=rh.lines_of(sb,slug,st.name,r.stdout+r.stderr)[-10:];rec["raw"]=(r.stdout+r.stderr)[-3000:]
        used.clear();log.append(rec);print(st.name,how,len(rec["deepseek"]),rec["roles"],rec["used"],rec.get("lines",""),flush=True)
        if ok: continue
        if st.name=="render" and not mended and (mended:=H.mend(sb,d,slug,se)): log.append({"stage":"free-repair","how":mended});stages.insert(0,st);continue
        if st.name=="review" and studio.review is not good: H.unlooked(d);studio.review=good;stages.insert(0,st);continue
        if st.name=="loop": continue
        break
    for f in ("carousel.json","facts.json","review.json"):
        if (d/f).is_file(): shutil.copy(d/f,Path(out).with_suffix("."+f))
finally:
    Path(out).write_text(json.dumps(log,ensure_ascii=False,indent=1))
    if studio: studio.close()
    if relay: relay.close()
    shutil.rmtree(work,ignore_errors=True);shutil.rmtree(REAL,ignore_errors=True)
    with H.alone(): rh.git("worktree","remove","--force",str(sb))
    shutil.rmtree(sb.parent,ignore_errors=True)
