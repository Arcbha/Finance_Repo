"""Actual saved PhonePe files: the passing review of 12:45 IST under the clip of 15:13 IST. No paid call: the reply is a stand-in.
usage: replay_phonepe.py <repo>; run on main and with the patch. Restores every file it touches."""
import json, os, subprocess as sp, sys
R = sys.argv[1]; S = "evening-2026-12-24-v2"; D = f"studio/carousels/{S}"
os.chdir(R); sys.path.insert(0, f"{R}/engine")
show = lambda f: sp.run(["git", "show", f"9e5484a7:{f}"], capture_output=True, check=True).stdout
try:
    for f in (f"{D}/cold-read.json", f"{D}/.post-state.json", f"{D}/.repair-round.json", f"studio/posters/{S}-cover/poster.json"):
        open(f, "wb").write(show(f))
    import cold_read, post_state, recheck, small_review
    d = post_state.ROOT / D
    if hasattr(post_state, "cover_id"):                          # what the patched engine would have saved with that review; cover-spec.json is the same file in both builds
        r = json.loads((d / "cold-read.json").read_text())
        r["cover"] = post_state.cover_id(d, post_state.read(d / "carousel.json"))
        (d / "cold-read.json").write_text(json.dumps(r))
    job = post_state.decide(S)
    print("decision:", job["action"], "·", job["why"], "· clip only:", job.get("clip"))
    sent = []
    import paid_calls
    def ask(dd, step, prov, brief, send, files):
        sent.append((brief, files)); raise RuntimeError("stopped before the call")
    paid_calls.ask = ask
    try: recheck.ask(S, job)
    except RuntimeError: pass
    b = json.loads(sent[0][0]) if sent[0][0].startswith("{") else {"messages": [{"text": sent[0][0], "images": [{"path": str(p)} for p in sent[0][1]]}]}
    print("messages:", len(b["messages"]), "· pictures:", [im["path"].split("/")[-1] for m in b["messages"] for im in m["images"]])
    text = " ".join(m["text"] for m in b["messages"])
    print("asks about the clip:", '"motion"' in text, "· opens the words:", "confusions" in text, "· told that the words passed:", "saw and passed" in text or "words and the picture are the" in text)
    print("estimated tokens:", small_review.estimate(b["messages"], answers=(100,) if job.get("clip") else (700, 1300)))
    if len(b["messages"]) == 1: print("\n" + b["messages"][0]["text"])
finally:
    sp.run(["git", "checkout", "-q", "HEAD", "--", D, f"studio/posters/{S}-cover"], check=True)
