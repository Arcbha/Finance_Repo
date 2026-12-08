#!/usr/bin/env python3
"""engine/rules_check.py — do the written rules still agree with each other and with the code? (audit 2026-11-28)

The editor: "when we run things sometimes rules are not followed or missed, and only when we ask questions it starts
working". The audit found the cause: rules had drifted apart. CLAUDE.md, AGENTS.md, STATE.md and command descriptions still
said 07:45 / 17:45 and "RM scheduler → /run-due" after the posts moved to 07:00 / 15:20 and the RM kick clock; AGENTS.md said
"9-slide formats" while the commands said 8; covers were "≤ 10 words" in three files and ≤ 9 in the gate; three commands told
the agent to enable an auto-resume scheduled task that no longer exists. An agent that reads the stale line follows it.

This script checks the facts that can be checked mechanically. It never edits anything.

    python3 engine/rules_check.py            every check, ✓ / ✗ / ◦ (◦ = a warning, never a fail)
    python3 engine/rules_check.py --quiet    only ✗ and ◦ lines (the SessionStart hook); exit 1 when a check fails

Add a check here whenever a rule gets a number, a time or a name that is written in more than one place.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
rows, fails = [], 0


def check(name, ok, detail=""):
    global fails
    fails += 0 if ok else 1
    rows.append(("✓" if ok else "✗") + f" {name}" + (f" · {detail}" if detail else ""))


def warn(name, ok, detail=""):
    rows.append(("✓" if ok else "◦") + f" {name}" + (f" · {detail}" if detail else ""))


def read(p):
    try:
        return (ROOT / p).read_text(encoding="utf-8")
    except Exception:
        return ""


# The documents an agent reads as instructions (history files — journal, error-log, exemplars — are left alone).
LIVE = (["CLAUDE.md", "AGENTS.md", "studio/STATE.md", "studio/schedule/README.md", "studio/schedule/DEEPDIVE.md",
         "studio/jobs/README.md", "engine/CAROUSEL.md", "studio/COVER-PLAYBOOK.md", "studio/SCRIPT-RULEBOOK.md"]
        + sorted(str(p.relative_to(ROOT)) for p in (ROOT / ".claude/commands").glob("*.md"))
        + sorted(str(p.relative_to(ROOT)) for p in (ROOT / ".claude/agents").glob("*.md"))
        + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "engine/prompts").glob("*.md")))
# a line that only mentions the old thing to say it is gone is fine
HISTORY = re.compile(r"never existed|no longer|retired|\bold\b|there is \**no\**|not on the account|E-059|doesn't exist|removed|was built|"
                     r"rather than|instead of|before the rule|superseded", re.I)


# ---------------------------------------------------------------- 1 · post times vs the two clocks
def expand(field, lo, hi):
    out = set()
    for part in field.split(","):
        step = 1
        if "/" in part:
            part, step = part.split("/"); step = int(step)
        if part == "*":
            a, b = lo, hi
        elif "-" in part:
            a, b = map(int, part.split("-"))
        else:
            a = b = int(part)
        out |= set(range(a, b + 1, step))
    return out


def firings(cron, offset_min):
    """IST minutes of the day at which a 5-field cron fires on a weekday (offset: UTC → IST = +330)"""
    f = cron.split()
    if len(f) != 5 or f[1] == "*":            # an hourly catch-up is not an exact timer
        return set()
    if f[4] != "*" and not (expand(f[4], 0, 6) & {1, 2, 3, 4, 5}):
        return set()
    return {(h * 60 + m + offset_min) % 1440 for h in expand(f[1], 0, 23) for m in expand(f[0], 0, 59)}


def hm(t):
    h, m = map(int, t.split(":")); return h * 60 + m


def fmt(m):
    return f"{m // 60:02d}:{m % 60:02d}"


rec = json.loads(read("studio/schedule/recurring.json") or "{}")
runs = [r for r in rec.get("runs", []) if r.get("enabled", True)]
gh = set()
for c in re.findall(r"cron:\s*'([^']+)'", read(".github/workflows/schedule.yml")):
    gh |= firings(c, 330)
kick = set()
sched = json.loads(read("studio/schedule/scheduler.json") or "{}")
for k in sched.get("kick", []):
    c = k.get("cron", "")
    tz_ist = c.startswith("CRON_TZ=Asia/Kolkata")
    kick |= firings(re.sub(r"^CRON_TZ=\S+\s+", "", c), 0 if tz_ist else 330)
for r in runs:
    t = hm(r["at"])
    g = sorted(x for x in gh if 0 <= x - t <= 15)
    k = sorted(x for x in kick if 0 <= x - t <= 10)
    check(f"Clock · {r['id']} {r['at']} IST · GitHub schedule.yml", bool(g),
          f"fires {fmt(g[0])}" if g else "no exact schedule.yml timer 0–15 min after it (only the hourly :47 catch-up)")
    check(f"Clock · {r['id']} {r['at']} IST · RM kick task", bool(k),
          f"fires {fmt(k[0])}" if k else "no RM kick cron in scheduler.json 0–10 min after it")
for r in runs:   # every recurring kind has a command to run
    cmd = {"menu": "deepdive-menu", "midday": "deepdive", "evening": "deepdive"}.get(r["kind"], r["kind"])
    check(f"Command for run {r['id']}", (ROOT / f".claude/commands/{cmd}.md").exists(), f".claude/commands/{cmd}.md")

# times written next to a post name in the live docs must be today's times (or a clock offset, or a market time)
times = {r["at"] for r in rec.get("runs", [])}   # a switched-off run keeps its documented time (the editor turns posts off in RM Inbox on purpose, 2026-12-07)
ok_times = times | {fmt(x) for x in gh | kick} | {"09:15", "9:15", "15:30", "9:00", "09:00", "16:30", "8:00", "08:00", "11:30", "19:30"}
POST = re.compile(r"pre-?market|post-?market|midday|evening|deep.?dive|menu", re.I)
stale = []
for p in LIVE:
    for n, line in enumerate(read(p).splitlines(), 1):
        if not POST.search(line) or HISTORY.search(line):
            continue
        for t in re.findall(r"(?<![\d:.])(\d{1,2}:\d{2})(?![\d:])(?=\s*(?:IST|·|/|→|\)|,|\s|$))", line):
            if t not in ok_times and t.zfill(5) not in ok_times and POST.search(line) and "IST" in line:
                stale.append(f"{p}:{n} {t}")
check("Post times in the docs match recurring.json", not stale,
      ("; ".join(stale[:8]) + (" …" if len(stale) > 8 else "")) if stale else "every time next to a post name is a current run or clock time")

# ---------------------------------------------------------------- 2 · names that were retired
def unquote(line):   # the editor's own words stay as they were said ("… ET, Mint and Google News …" in a quote is history)
    return re.sub(r'"[^"]*"|“[^”]*”', "", line)


RETIRED = [
    (r"RM scheduler", "the RM scheduler task never existed (E-059) — the clocks are schedule.yml + RM kick"),
    (r"RM auto-resume|enable the auto-resume|auto-resume scheduled task", "no auto-resume scheduled task exists (studio/jobs/autoresume.json)"),
    (r"\b9-slide\b|nine-slide", "pre/post-market and deep dives are 8 slides"),
    (r"Mint and Google News|Mint \+ Google News|ET, Mint and Google News", "sources are ET + Mint section feeds (no general Google News, 2026-11-26)"),
    (r":07/:37", "build-now's retry cron is :11/:41"),
    (r"never repeat each other|never-a-repeat|never a repeat of", "DEEPDIVE §3: deep dives USUALLY don't repeat pre/post — the day's big story is the exception (editor 2026-11-27)"),
]
for pat, why in RETIRED:
    hits = [f"{p}:{n}" for p in LIVE for n, line in enumerate(read(p).splitlines(), 1)
            if not line.lstrip().startswith(">") and re.search(pat, unquote(line)) and not HISTORY.search(line)]
    check(f"Retired: /{pat}/", not hits, (", ".join(hits[:6]) + (" …" if len(hits) > 6 else "") + f" — {why}") if hits else "")

# ---------------------------------------------------------------- 3 · slide formats and word limits vs the engine gates
try:
    import carousel as C
    LIM, FS = C.LIMITS, getattr(C, "FORMAT_SLIDES", None)
except Exception as e:      # carousel.py imports heavy modules lazily; a failure here is itself worth knowing
    LIM, FS = {}, None
    check("engine/carousel.py imports", False, str(e)[:120])
if FS:
    for p in [".claude/commands/premarket.md", ".claude/commands/postmarket.md", "studio/schedule/DEEPDIVE.md", "AGENTS.md",
              ".claude/agents/desk-editor.md"]:
        ns = {int(x) for x in re.findall(r"\b(\d+)[- ]slides?\b", read(p))}
        bad = sorted(n for n in ns if n != FS and n >= 5)
        check(f"Format slide count · {p}", not bad, f"says {bad} — gate 'Format slides' wants {FS}" if bad else f"{FS}")
if LIM:
    cw = LIM["cover_words"]
    for p in ["studio/COVER-PLAYBOOK.md", ".claude/commands/carousel.md", ".claude/agents/poster-artist.md", "engine/CAROUSEL.md",
              "studio/SCRIPT-RULEBOOK.md"]:
        bad = sorted({int(x) for x in re.findall(r"(?:claim|title|Hook)[^|\n]{0,40}?≤ ?(\d+) words", read(p))} - {cw})
        check(f"Cover claim limit · {p}", not bad, f"says ≤ {bad} words — gate 'Cover headline' is ≤ {cw}" if bad else f"≤ {cw}")
    cm = read("engine/CAROUSEL.md")
    check("Words per slide · CAROUSEL.md", f"≤ {LIM['slide_words']}" in cm and f"≤ {LIM['explain_words']}" in cm,
          f"engine: ≤ {LIM['slide_words']} a slide, ≤ {LIM['explain_words']} on explainer slides")

# ---------------------------------------------------------------- 4 · agents, hook, memory caps
nomodel = [p.name for p in sorted((ROOT / ".claude/agents").glob("*.md")) if not re.search(r"^model:\s*\S+", p.read_text(), re.M)]
check("Every agent names its model", not nomodel, ", ".join(nomodel) or "")
st = json.loads(read(".claude/settings.json") or "{}")
hook = [h for g in st.get("hooks", {}).get("SessionStart", []) for h in g.get("hooks", [])]
tmo = max([h.get("timeout", 0) for h in hook if "jobs.py brief" in h.get("command", "")] or [0])
fetch_s = int(re.search(r'RM_JOB_FETCH_S", "(\d+)"', read("engine/jobs.py")).group(1)) if 'RM_JOB_FETCH_S' in read("engine/jobs.py") else 999
check("SessionStart hook has time for jobs.py brief", tmo >= fetch_s + 20, f"hook timeout {tmo} s · fetch time-box {fetch_s} s")
pl = len(read("studio/PLAYBOOK.md").splitlines())
check("PLAYBOOK has no line cap in the rules", not [l for f in ("studio/PLAYBOOK.md", ".claude/agents/learner.md", ".claude/commands/consolidate.md") for l in read(f).splitlines()
          if re.search(r"≤ ?150 lines|keep (?:the file |this )?≤ ?150|must be ≤ ?150", l) and "POSTERS" not in l],
      f"{pl} lines, no cap (editor 2026-11-28: \"Playbook can be more\")")
sl = len(read("studio/STATE.md").splitlines())
check("STATE ≤ 80 lines", sl <= 80, f"{sl} lines")

# ---------------------------------------------------------------- 5 · scheduled tasks the docs rely on
ar = json.loads(read("studio/jobs/autoresume.json") or "{}")
check("autoresume.json says what is true", ar.get("status") == "retired" or bool(ar.get("trigger_id")), ar.get("status", "?"))
check("RM clock session recorded", bool(sched.get("clock_session", {}).get("session_id")) and len(sched.get("kick", [])) >= 1,
      f"{len(sched.get('kick', []))} kick task(s) → {sched.get('clock_session', {}).get('session_id', '?')}")
bn = re.findall(r"cron:\s*'([^']+)'", read(".github/workflows/build-now.yml"))
mins = sorted({m for c in bn for m in expand(c.split()[0], 0, 59)}) if bn else []
want = "/".join(f":{(m + 30) % 60:02d}" for m in mins) if mins else ""   # IST = UTC + 5:30 → minutes shift by 30
want_sorted = "/".join(sorted(want.split("/"))) if want else ""
docs_retry = [p for p in ["CLAUDE.md", "AGENTS.md", "studio/jobs/README.md", "studio/schedule/README.md"] if re.search(r":\d\d/:\d\d", read(p))
              and want_sorted not in read(p)]
check("build-now retry minutes in the docs", not docs_retry, (", ".join(docs_retry) + f" — cron fires {want_sorted} IST") if docs_retry else want_sorted)

# ---------------------------------------------------------------- 5b · chat runs restart by themselves (editor 2026-11-28)
check("Chat auto-restart · kick.sh runs jobs.py autoqueue", "jobs.py autoqueue" in read("engine/kick.sh"))
import glob as _g
_bare = [f for f in _g.glob(".github/workflows/*.yml") if "gh workflow run" in read(f)]
check("Dispatch · every workflow start retries via engine/dispatch.sh (E-088)", not _bare, ", ".join(_bare))
check("Dispatch · chat.yml starts build-now for a fix it queued (E-088)", "dispatch.sh build-now.yml" in read(".github/workflows/chat.yml"))
check("Chat auto-restart · schedule.yml runs jobs.py autoqueue", "jobs.py autoqueue" in read(".github/workflows/schedule.yml"))
check("Chat auto-restart · build-now knows kind continue", "\"continue\"" in read("engine/build_now.py") and "kind == 'continue'" in read(".github/workflows/build-now.yml")
      and "kind `continue`" in read("engine/prompts/build-now.md"))
every = [k for k in sched.get("kick", []) if re.search(r"\s\*(/[1-3])?\s+\*\s+\*\s+\*\s*$", k.get("cron", ""))]
check("Chat auto-restart · a kick every ≤ 3 h, every day", bool(every), ", ".join(k["name"] for k in every) or "no RM kick task fires all day, every day (scheduler.json)")

# ---------------------------------------------------------------- 6 · the account plan and the holiday list
NAMES = {"main": "Google", "B": "Outlook", "A": "A"}
dd = read("studio/schedule/DEEPDIVE.md")
plan = {"premarket": "Pre-market", "postmarket": "Post-market", "midday": "Midday deep dive", "evening": "Evening deep dive"}
for r in runs:
    if r["id"] in plan and r.get("account"):
        m = re.search(r"\*\*" + re.escape(plan[r["id"]]) + r"\*\*[^\n]*\|\s*(\w+)\s*\|\s*$", dd, re.M)
        check(f"Account · {r['id']}", bool(m) and m.group(1) == NAMES.get(r["account"]),
              f"recurring.json {r['account']} ({NAMES.get(r['account'])}) · DEEPDIVE.md {m.group(1) if m else '?'}")
# palette sourcing audit (editor 2026-11-29: "audit … after 3 days sourcing of palettes is working fine and … no one source
# palettes are more or less"): engine/palette_seeds.py audit writes studio/palettes/audit.json every 3 days from the RM kick
check("Palette audit · kick.sh runs palette_seeds.py audit", "palette_seeds.py audit" in read("engine/kick.sh"))
try:
    _pa = json.loads(read("studio/palettes/audit.json") or "{}")
    from datetime import date as _d
    _age = (_d.today() - _d.fromisoformat(_pa["date"])).days if _pa.get("date") else None
except Exception:
    _pa, _age = {}, None
check("Palette audit · run in the last 7 days", _age is not None and _age <= 7,
      f"last {_pa.get('date', 'never')}" + ("" if _age is not None and _age <= 7 else " — run python3 engine/palette_seeds.py audit --force"))
check("Palette audit · last result clean", bool(_pa.get("ok")),
      ("; ".join(r for r in _pa.get("rows", []) if r.startswith("✗")) or "no audit yet") if not _pa.get("ok") else
      " · ".join(f"{k} {v}" for k, v in (_pa.get("mix") or {}).items()))
import subprocess as _sp
_pv = _sp.run([sys.executable, str(ROOT / "engine/privacy_check.py"), "--quiet"], capture_output=True, text=True)
check("Privacy · no secrets, personal emails or Instagram links in tracked files (public repo)", _pv.returncode == 0,
      _pv.stdout.strip())
from datetime import date
hol = json.loads(read("studio/schedule/market-holidays.json") or "{}")
today = date.today()
warn("NSE holidays for next year", str(today.year + 1) in hol or today.month < 12,
     f"add {today.year + 1} from NSE's circular to studio/schedule/market-holidays.json (recurring posts would run on holidays)")

quiet = "--quiet" in sys.argv
out = [r for r in rows if not (quiet and r.startswith("✓"))]
if out:
    if quiet:
        print("Rules check (engine/rules_check.py) — " + ("rules that drifted apart (✗): fix them before other work; ◦ = note only:"
                                                          if fails else "notes only (◦), nothing drifted:"))
    print("\n".join(("  " if quiet else "") + r for r in out))
if not quiet:
    print(f"\n{'PASS' if not fails else f'FAIL — {fails} check(s)'}")
sys.exit(1 if fails else 0)
