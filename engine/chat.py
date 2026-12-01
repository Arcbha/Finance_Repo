#!/usr/bin/env python3
"""engine/chat.py — the RM Inbox chat with Claude (editor 2026-12-01: "I want chat box with claude inside the app and it should
send the chat to the 2 accounts basis smart selection … I can ask to make edits on a post in studio, some changes in the app,
some pop culture reference I want to save … if something is difficult or requires more reasoning use a better model").

The page is static, so a message is a file and a GitHub Action answers it (like build-now):

    studio/chat/<thread>/m-<IST stamp>-<rand>.json   {id, thread, text, images:[…], mode, added, status, reply, model, tier,
                                                      account, why, escalated:[…], actions:[…], error, finished}
    studio/chat/<thread>/m-….<n>.jpg                 pictures attached to that message (the agent can look at them)
    studio/chat/<thread>/thread.json                 {id, updated, messages:[…]} — compiled by this script; what the page reads

status: pending → running → done | failed | limited (every account at its limit — the page offers Retry, a new message).
The page only ever CREATES message files; this script is the only writer of everything else, so nothing races.

    python3 engine/chat.py prepare            CI: oldest pending message → GITHUB_OUTPUT (id, thread); marks it running
    python3 engine/chat.py run <id>           CI: route → Claude (engine/claude_run.sh: smart account order, CLAUDE_MODEL) → reply
    python3 engine/chat.py route "<text>" [auto|fast|deep]    → tier + why (what `run` would start on)
    python3 engine/chat.py ship-app <id>      CI: the agent's edits to the rm-inbox checkout → syntax check → push (needs RM_INBOX_TOKEN)
    python3 engine/chat.py more               CI: "yes" if another message waits
    python3 engine/chat.py send <thread> "<text>" [--mode auto]   (a chat or test creates a pending message)

Models (editor 2026-12-01: a better model for what is difficult). Tiers, cheapest first:
    quick  claude-haiku-5-5   greetings, one-line questions
    fast   claude-sonnet-5-5  ordinary asks: a short question, save a pop-culture cue, a one-slide text fix
    deep   claude-opus-5-5    a code change to the app, a multi-slide / whole-post redo, analysis, several asks in one
    max    claude-fable-5-2   the app change that is also long or multi-part, or anything the deep tier hands up
`mode` from the page: auto (this router) · fast (never above sonnet) · deep (start at opus). Whatever the router picks, the
agent itself can hand the message up: its first line `ESCALATE: <why>` (before any edit) re-runs it on the next tier (≤ 2 steps).
A model an account can't use steps one tier down, then to the CLI default.
"""
import json, os, random, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
CHAT = ROOT / "studio/chat"
IST = ZoneInfo("Asia/Kolkata")
TIERS = ["quick", "fast", "deep", "max"]
MODELS = {"quick": "claude-haiku-5-5", "fast": "claude-sonnet-5-5", "deep": "claude-opus-5-5", "max": "claude-fable-5-2"}
TIER_WORD = {"quick": "Haiku", "fast": "Sonnet", "deep": "Opus", "max": "Fable"}
RM_INBOX = ROOT / "rm-inbox"        # the app's repo, checked out by chat.yml when the RM_INBOX_TOKEN secret exists
KEEP = 40                           # messages kept in thread.json
HISTORY = 12                        # earlier messages the agent sees

APP_RE = re.compile(r"\b(in the app|the app\b|app'?s|rm inbox|tab\b|tabs\b|button|screen|page\b|css|layout|font|icon|logo|header|menu|toggle|switch|dark mode|bug|crash|feature|add a (new )?(tab|button|section|field|filter)|change the (colou?r|name|look)|ui\b|ux\b)", re.I)
POST_RE = re.compile(r"\b(post|carousel|poster|reel|slide|cover|caption|headline|studio|preview)\b", re.I)
WHOLE_RE = re.compile(r"\b(redo|redesign|rebuild|re-?make|rewrite|start over|from scratch|every slide|all slides|whole post|entire post|new concept|different concept)\b", re.I)
THINK_RE = re.compile(r"\b(why|how come|compare|trade-?off|strategy|plan|analy[sz]e|diagnose|root cause|figure out|investigate|audit|review|improve|better way|optimi[sz]e|decide|recommend)\b", re.I)
POP_RE = re.compile(r"\b(pop[- ]?culture|koffee|meme|viral|trending|save (this|it)|remember this|cue)\b", re.I)
GREET_RE = re.compile(r"^\s*(hi|hello|hey|yo|thanks|thank you|ok|okay|cool|nice|great)\b[\s!.?]*$", re.I)


def now():
    return datetime.now(IST).isoformat(timespec="seconds")


def wj(p, d):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


def rj(p, default=None):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return default


def path_of(thread, mid):
    if not re.fullmatch(r"[\w-]{1,60}", thread) or not re.fullmatch(r"m-[\w-]{1,60}", mid):
        sys.exit("bad thread or message id")
    return CHAT / thread / f"{mid}.json"


def find(mid):
    hits = [p for p in CHAT.glob(f"*/{mid}.json")] if re.fullmatch(r"m-[\w-]{1,60}", mid) else []
    if not hits:
        sys.exit(f"no chat message {mid}")
    return hits[0]


# ---------- routing ----------
def route(text, mode="auto", n_images=0):
    """→ (tier, why). Cheap and explainable: the page shows the model and why, and the agent can still hand it up."""
    text = text or ""
    if mode == "deep":
        return "deep", "you asked for the deeper model"
    app, post, whole, think, pop = (bool(r.search(text)) for r in (APP_RE, POST_RE, WHOLE_RE, THINK_RE, POP_RE))
    asks = len(re.findall(r"(?:^|\n)\s*(?:\d+[.)]|[-•*])\s+|\b(?:also|and then|plus|another thing|second(?:ly)?|finally)\b", text, re.I))
    words = len(text.split())
    if GREET_RE.match(text):
        tier, why = "quick", "a short greeting"
    elif app and (words > 120 or asks >= 2):
        tier, why = "max", "a change to the app with several parts — the most careful model"
    elif app:
        tier, why = "deep", "a change to the app's code"
    elif post and whole:
        tier, why = "deep", "a rework of a whole post"
    elif post and (asks >= 2 or words > 90):
        tier, why = "deep", "several edits to a post"
    elif think and words > 15:
        tier, why = "deep", "needs reasoning, not a lookup"
    elif pop and words <= 120:
        tier, why = "fast", "saving a pop-culture cue"
    elif words <= 8 and not post and not app:
        tier, why = "quick", "a short question"
    else:
        tier, why = "fast", "an everyday request"
    if mode == "fast" and TIERS.index(tier) > 1:
        tier, why = "fast", "you chose the fast model"
    return tier, why


# ---------- thread file ----------
def compile_thread(thread):
    d = CHAT / thread
    msgs = []
    for p in sorted(d.glob("m-*.json")):
        m = rj(p)
        if m:
            msgs.append({k: v for k, v in m.items() if k not in ("log",)})
    msgs = msgs[-KEEP:]
    wj(d / "thread.json", {"id": thread, "updated": now(), "messages": msgs})


def save(p, m):
    wj(p, m)
    compile_thread(m["thread"])


# ---------- commands ----------
def send(thread, text, mode="auto", images=()):
    mid = f"m-{datetime.now(IST):%Y%m%d-%H%M%S}-{random.randrange(16**3):03x}"
    m = {"id": mid, "thread": thread, "text": text, "images": list(images), "mode": mode, "added": now(), "status": "pending", "by": "chat"}
    save(path_of(thread, mid), m)
    print(mid)
    return mid


def out(**kv):
    f = os.environ.get("GITHUB_OUTPUT")
    for k, v in kv.items():
        line = f"{k}={v}\n"
        if f:
            with open(f, "a") as h:
                h.write(line)
        print(line, end="")


def waiting():
    """pending messages oldest first; a 'running' one whose runner died (> 40 min) comes back once"""
    rows = []
    t = datetime.now(IST)
    for p in sorted(CHAT.glob("*/m-*.json")):
        m = rj(p)
        if not m:
            continue
        st = m.get("status", "pending")
        if st == "pending":
            rows.append((m.get("added", ""), p, m))
        elif st == "running" and m.get("started") and (t - datetime.fromisoformat(m["started"])).total_seconds() > 2400 and m.get("attempts", 1) < 2:
            rows.append((m.get("added", ""), p, m))
    rows.sort(key=lambda r: r[0])
    return rows


def prepare():
    rows = waiting()
    if not rows:
        out(id="", thread="")
        return
    _, p, m = rows[0]
    m.update(status="running", started=now(), attempts=m.get("attempts", 0) + 1)
    save(p, m)
    out(id=m["id"], thread=m["thread"])


def history(thread, upto):
    rows = []
    for p in sorted((CHAT / thread).glob("m-*.json")):
        m = rj(p)
        if not m or m["id"] >= upto or m.get("status") not in ("done", "limited", "failed"):
            continue
        rows.append(f"Editor: {m['text'][:600]}\nYou: {(m.get('reply') or '(no reply)')[:700]}")
    return "\n\n".join(rows[-HISTORY:]) or "(first message of this chat)"


def prompt_for(m):
    t = (ROOT / "engine/prompts/chat.md").read_text()
    imgs = [f"studio/chat/{m['thread']}/{i}" for i in m.get("images", [])]
    app = RM_INBOX.is_dir()
    rep = {"MID": m["id"], "THREAD": m["thread"], "HISTORY": history(m["thread"], m["id"]), "MESSAGE": m["text"],
           "IMAGES": ("\n".join(f"- {i}" for i in imgs) if imgs else "none"),
           "APP": "The app's repo is checked out at `rm-inbox/` — edit it there (see Changes to the app)." if app else
                  "The app's repo is NOT available in this run (no RM_INBOX_TOKEN): for an app change run `python3 engine/chat.py app-request " + m["id"] + ' "<what the editor wants, specifically>"` and say it is queued for the next chat session.'}
    for k, v in rep.items():
        t = t.replace("{{" + k + "}}", v)
    return t


NOISE = ("studio/chat/", "studio/schedule/accounts.json", "studio/usage.json", "studio/usage-runs.jsonl", "studio/live.json")


def snapshot():
    """{path: mtime_ns} of every changed or untracked file now — a run reports only what it changed itself"""
    r = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=ROOT, capture_output=True, text=True)
    snap = {}
    for l in r.stdout.splitlines():
        f = l[3:].strip().strip('"')
        if l.strip() and not f.startswith(NOISE):
            try:
                snap[f] = (ROOT / f).stat().st_mtime_ns
            except OSError:
                snap[f] = 0
    return snap


def changed_files(before):
    after = snapshot()
    return [f for f, t in after.items() if before.get(f) != t]


def actions_from(files, thread, mid):
    acts = []
    for f in files:
        if f.startswith("studio/schedule/build/") and f.endswith(".json"):
            j = rj(ROOT / f, {})
            acts.append({"kind": j.get("kind", "request"), "slug": j.get("slug", ""), "file": f})
        elif re.match(r"studio/popculture/[^/]+/cue\.json$", f):
            j = rj(ROOT / f, {})
            acts.append({"kind": "pop", "id": j.get("id", ""), "name": j.get("name", "")})
        elif f == "studio/chat/app-requests.json":
            acts.append({"kind": "app-queued"})
        elif f.startswith("rm-inbox/"):
            if not any(a["kind"] == "app" for a in acts):
                acts.append({"kind": "app"})
        elif f.startswith("studio/") and not f.startswith("studio/chat/"):
            if not any(a["kind"] == "studio" for a in acts):
                acts.append({"kind": "studio", "file": f})
    return acts


def read_run(stdout):
    acct = (Path("/tmp/claude_account").read_text().strip() if Path("/tmp/claude_account").exists() else "")
    order = next((l for l in stdout.splitlines() if l.startswith("── account order:")), "")
    why = ""
    if acct and order:
        m = re.search(rf"(?:^|; )\d+\. {re.escape(acct)}: ([^;]*)", order)
        why = m.group(1).strip() if m else ""
    reply = Path("/tmp/claude_attempt.txt").read_text(errors="ignore").strip() if Path("/tmp/claude_attempt.txt").exists() else ""
    return acct, why, reply


MODEL_ERR = re.compile(r"model|not[_ ]found|does not exist|not available|access", re.I)


def run(mid):
    p = find(mid)
    m = rj(p)
    tier, why = route(m["text"], m.get("mode", "auto"), len(m.get("images", [])))
    start_tier = tier
    escalated = []
    tried_default = False
    reply, acct, a_why, rc = "", "", "", 1
    model = MODELS[tier]
    before = snapshot()
    for _ in range(5):
        prompt = Path("/tmp/chat_prompt.md")
        prompt.write_text(prompt_for(m))
        env = dict(os.environ, CLAUDE_RUN_NOWAIT="1", CLAUDE_RUN_BUDGET_S=os.environ.get("CLAUDE_RUN_BUDGET_S", "1200"))
        env.pop("CLAUDE_MODEL", None)
        if model:
            env["CLAUDE_MODEL"] = model
        env["CLAUDE_COST"] = "/tmp/claude_cost_chat.json"
        tools = ["Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch", "Skill", "TodoWrite",
                 "Bash(python3:*)", "Bash(python:*)", "Bash(node:*)", "Bash(ls:*)", "Bash(cat:*)", "Bash(head:*)", "Bash(tail:*)",
                 "Bash(wc:*)", "Bash(mkdir:*)", "Bash(cp:*)", "Bash(mv:*)", "Bash(find:*)", "Bash(grep:*)", "Bash(git status:*)", "Bash(git diff:*)"]
        r = subprocess.run(["bash", "engine/claude_run.sh", "/tmp/chat_prompt.md", "/tmp/chat_log.txt", *tools], cwd=ROOT, env=env,
                           capture_output=True, text=True)
        sys.stdout.write(r.stdout)
        sys.stderr.write(r.stderr[-2000:])
        rc = r.returncode
        acct, a_why, reply = read_run(r.stdout)
        first = (reply.splitlines() or [""])[0]
        if rc == 0 and first.upper().startswith("ESCALATE") and tier != "max" and len(escalated) < 2:
            escalated.append({"from": tier, "why": first.split(":", 1)[-1].strip()[:200]})
            tier = TIERS[TIERS.index(tier) + 1]
            model = MODELS[tier]
            print(f"── escalating to {tier} ({model}): {escalated[-1]['why']}")
            continue
        if rc == 1 and MODEL_ERR.search(reply[-400:] + r.stdout[-400:]) and model:
            if TIERS.index(tier) > 0 and not tried_default:
                tier = TIERS[TIERS.index(tier) - 1]
                model = MODELS[tier]
                print(f"── model not usable on this account — trying {tier} ({model})")
                continue
            if not tried_default:
                tried_default, model = True, ""
                print("── trying the CLI's default model")
                continue
        break
    files = changed_files(before)
    acts = actions_from(files, m["thread"], mid)
    m = rj(p)
    m.update(finished=now(), account=acct, why=a_why, tier=tier, model=model or "default", model_word=TIER_WORD[tier] if model else "default",
             routed=start_tier, route_why=why, escalated=escalated, actions=acts)
    if rc == 0:
        m.update(status="done", reply=reply.strip()[:8000])
    elif rc == 75:
        retry = subprocess.run(["python3", "engine/accounts.py", "retry_at"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        m.update(status="limited", retry_at=retry, reply="Both Claude accounts are at their usage limit right now. Tap Retry after the time shown.")
    else:
        m.update(status="failed", error=reply[-300:] or "the run failed", reply="Something went wrong on my side — tap Retry.")
    save(p, m)
    # a message from the editor never lets the run fail the workflow: the status is in the file
    return 0


def ship_app(mid):
    """the agent's edits to rm-inbox/ → syntax check → commit + push to main (Pages serves main). A broken check goes to a branch."""
    if not RM_INBOX.is_dir():
        print("no rm-inbox checkout")
        return
    g = lambda *a, **k: subprocess.run(["git", *a], cwd=RM_INBOX, capture_output=True, text=True, **k)
    if not g("status", "--porcelain").stdout.strip():
        print("no app changes")
        return
    p = find(mid)
    m = rj(p)
    bad = []
    r = subprocess.run(["node", "--check", "app.js"], cwd=RM_INBOX, capture_output=True, text=True)
    if r.returncode:
        bad.append("app.js: " + r.stderr.strip().splitlines()[-1][:200] if r.stderr.strip() else "app.js does not parse")
    html = (RM_INBOX / "index.html").read_text()
    if "<html" not in html or "</html>" not in html or html.count("<script") != html.count("</script>"):
        bad.append("index.html looks broken")
    for f in (RM_INBOX / "manifest.webmanifest",):
        if rj(f) is None:
            bad.append(f"{f.name} is not valid JSON")
    msg = f"chat: {m['text'].strip().splitlines()[0][:70]}\n\nRequested in the RM Inbox chat ({mid})."
    g("config", "user.name", "rm-studio[bot]")
    g("config", "user.email", "rm-studio-bot@users.noreply.github.com")
    g("add", "-A")
    g("commit", "-q", "-m", msg)
    br = "main" if not bad else f"chat-{mid}"
    push = g("push", "-q", "origin", f"HEAD:refs/heads/{br}")
    m = rj(p)
    acts = [a for a in m.get("actions", []) if a["kind"] != "app"]
    if push.returncode:
        acts.append({"kind": "app", "ok": False, "note": "the push to the app repo was refused: " + push.stderr.strip()[-160:]})
    elif bad:
        acts.append({"kind": "app", "ok": False, "branch": br, "note": "not shipped, saved on branch " + br + ": " + "; ".join(bad)})
    else:
        acts.append({"kind": "app", "ok": True, "note": "live on the app in about a minute — close and reopen it"})
    m["actions"] = acts
    save(p, m)
    print(acts[-1])


def app_request(mid, text):
    f = CHAT / "app-requests.json"
    d = rj(f, [])
    d.append({"message": mid, "request": text[:2000], "added": now(), "status": "open"})
    wj(f, d)
    print("queued in studio/chat/app-requests.json")


def main():
    a = sys.argv[1:]
    if a[:1] == ["prepare"]:
        prepare()
    elif a[:1] == ["run"] and len(a) == 2:
        sys.exit(run(a[1]))
    elif a[:1] == ["route"] and len(a) >= 2:
        t, w = route(a[1], a[2] if len(a) > 2 else "auto")
        print(json.dumps({"tier": t, "model": MODELS[t], "why": w}))
    elif a[:1] == ["ship-app"] and len(a) == 2:
        ship_app(a[1])
    elif a[:1] == ["app-request"] and len(a) == 3:
        app_request(a[1], a[2])
    elif a[:1] == ["more"]:
        print("yes" if waiting() else "no")
    elif a[:1] == ["send"] and len(a) >= 3:
        send(a[1], a[2], a[a.index("--mode") + 1] if "--mode" in a else "auto")
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
