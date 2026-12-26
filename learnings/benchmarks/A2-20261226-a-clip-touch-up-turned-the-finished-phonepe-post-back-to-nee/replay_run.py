"""The whole review step on PhonePe's actual files with a stand-in reply for the clip (pass, then fail). No paid call.
Shows the exit code, what stays open and the audit gate. usage: replay_run.py <repo>"""
import json, os, subprocess as sp, sys
R = sys.argv[1]; S = "evening-2026-12-24-v2"; D = f"studio/carousels/{S}"
os.chdir(R); sys.path.insert(0, f"{R}/engine")
os.environ.update(REQ="replay", RM_STUDIO_ROLE_SOCKET="fake")
show = lambda f: sp.run(["git", "show", f"9e5484a7:{f}"], capture_output=True, check=True).stdout
import cold_read, post_state, recheck, studio_role, step_result, paid_calls, repair_round
step_result.record = lambda *a: None
for said in ("pass: both hands tilt the phone and the liquid leans with it", "fail: the sleeve leaves a dark rim round the date label"):
    try:
        for f in (f"{D}/cold-read.json", f"{D}/.post-state.json", f"{D}/.repair-round.json", f"{D}/desk.md", f"studio/posters/{S}-cover/poster.json"):
            open(f, "wb").write(show(f))
        d = post_state.ROOT / D
        r = json.loads((d / "cold-read.json").read_text()); r["cover"] = post_state.cover_id(d, post_state.read(d / "carousel.json"))
        (d / "cold-read.json").write_text(json.dumps(r)); os.utime(d / "audit.txt")
        n = []
        studio_role.call_role_server = lambda role, brief: (n.append(1), {"model": "sonnet", "results": [json.dumps({"motion": {"review": said}})]})[1]
        code = cold_read.main(["", "run", S])
        rec = json.loads((d / "cold-read.json").read_text())
        found = repair_round.review_findings(d, json.loads((d / "carousel.json").read_text()))
        print(f"→ exit {code} · calls {len(n)} · reader {rec['score']}/5 · open: {[(f['slide'], f['owner'], f['what']) for f in found or []]} · problems: {cold_read.problems(d)}\n")
    finally:
        sp.run(["git", "checkout", "-q", "HEAD", "--", "studio"], check=True)
