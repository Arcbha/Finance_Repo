#!/usr/bin/env python3
"""engine/tokens.py — token ledger: how many tokens each reel, agent and model consumed.

    python3 engine/tokens.py                 scan this machine's Claude Code transcripts → studio/tokens/ledger.json
                                             (merged, keyed by agent run, so sessions accumulate) → studio/TOKENS.md
    python3 engine/tokens.py --dir <path>    scan another transcripts folder (~/.claude/projects/<project>)

Every agent run (director, builder, critic, …) is one row: reel slug (from its prompt), area, agent type, model,
input / cache-write / cache-read / output tokens. The main chat (the orchestrator) is split across reels by time:
a turn that falls inside exactly one reel's agent window is charged to that reel, anything else to "(system)".
"weighted" = input + 1.25×cache-write + 0.1×cache-read + 5×output — the usual price ratios, so rows compare by cost
whatever the model; multiply by the model's input price for money. Run it at the end of every reel (/reel, /handoff).
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "studio/tokens/ledger.json"
REPORT = ROOT / "studio/TOKENS.md"
W = {"in": 1.0, "cw": 1.25, "cr": 0.1, "out": 5.0}
# $ per million tokens: input, cache write (5-min, 1.25× input), cache read, output — update when prices change
PRICE = {"claude-opus-5-5": (4, 5, 0.20, 20), "claude-sonnet-5-5": (2, 2.5, 0.20, 10), "claude-haiku-5-5": (0.10, 0.125, 0.01, 0.50)}


def slugs():
    return sorted((p.name for p in (ROOT / "studio/reels").iterdir() if p.is_dir() and not p.name.startswith("_")),
                  key=len, reverse=True)


def area_of(text):
    t = re.sub(r"no (vo|voice|sfx)\b(\s*(,|/|and|or)\s*(no )?(vo|voice|sfx)\b)?|without (vo|sfx)", "", text.lower())
    t = re.sub(r"--estimate|estimated timings|vo -- \S+ --studio --estimate", "", t)
    if re.search(r"\bsfx\b|sound effect", t): return "sfx"
    if re.search(r"\bvoice pass\b|voicecut|\bphase b \(voice\)|real take|/reel \S+ voice", t): return "vo"
    if "phase a" in t and "phase b" not in t: return "script"
    return "visuals"


def read(path):
    """→ (first prompt, [(msg_id, ts, model, usage)]) — streamed messages repeat an id; keep the last usage per id."""
    prompt, msgs = "", {}
    for line in path.open():
        try: d = json.loads(line)
        except ValueError: continue
        m = d.get("message") or {}
        if not prompt and d.get("type") == "user" and isinstance(m.get("content"), str):
            prompt = m["content"]
        if d.get("type") == "assistant" and m.get("usage"):
            msgs[m.get("id") or d.get("uuid")] = (d.get("timestamp", ""), m.get("model", "?"), m["usage"])
    return prompt, [(k, *v) for k, v in msgs.items()]


def tally(msgs):
    s = {"in": 0, "cw": 0, "cr": 0, "out": 0, "turns": len(msgs)}
    for _, _, _, u in msgs:
        s["in"] += u.get("input_tokens", 0); s["cw"] += u.get("cache_creation_input_tokens", 0)
        s["cr"] += u.get("cache_read_input_tokens", 0); s["out"] += u.get("output_tokens", 0)
    return s


def scan(project):
    known, rows = slugs(), {}
    for session in project.glob("*.jsonl"):
        sid, sub = session.stem, project / session.stem / "subagents"
        windows = defaultdict(list)                      # slug → [(start, end)] of its agent runs
        for f in sorted(sub.glob("agent-*.jsonl")) if sub.exists() else []:
            meta = f.with_suffix(".meta.json")
            meta = json.loads(meta.read_text()) if meta.exists() else {}
            prompt, msgs = read(f)
            if not msgs: continue
            text = (meta.get("description", "") + " " + prompt)
            # prompts cite earlier reels as references, so the reel is the slug named first (longest wins a tie)
            hits = [(text.find(s), -len(s), s) for s in known if s in text]
            slug = min(hits)[2] if hits else "(system)"
            ts = sorted(m[1] for m in msgs)
            models = sorted({m[2] for m in msgs if not m[2].startswith("<")})
            rows[f"{sid}/{f.stem}"] = {"session": sid, "agent": meta.get("agentType", "?"), "slug": slug,
                                       "area": area_of(text) if slug != "(system)" else "system",
                                       "task": meta.get("description", "")[:60], "model": "+".join(models) or "?",
                                       "start": ts[0], "end": ts[-1], **tally(msgs)}
            if slug != "(system)": windows[slug].append((ts[0], ts[-1]))
        _, main = read(session)                          # orchestrator: charge each turn to the reel it served
        by = defaultdict(list)
        for m in main:
            hit = {s for s, ws in windows.items() if any(a <= m[1] <= b for a, b in ws)}
            by[hit.pop() if len(hit) == 1 else "(system)"].append(m)
        for slug, msgs in by.items():
            ts = sorted(m[1] for m in msgs)
            rows[f"{sid}/main/{slug}"] = {"session": sid, "agent": "orchestrator", "slug": slug,
                                          "area": "visuals" if slug != "(system)" else "system", "task": "main chat",
                                          "model": "+".join(sorted({m[2] for m in msgs if not m[2].startswith("<")})),
                                          "start": ts[0], "end": ts[-1], **tally(msgs)}
    return rows


def weighted(r): return sum(r[k] * W[k] for k in W)
def usd(r):
    p = PRICE.get(r["model"].split("+")[0])
    return sum(r[k] * x for k, x in zip(("in", "cw", "cr", "out"), p)) / 1e6 if p else 0.0
def k(n): return f"{n / 1e6:.2f}M" if n >= 1e6 else f"{n / 1e3:.0f}k"


def report(rows):
    rs = sorted(rows.values(), key=lambda r: r["start"])
    def group(key):
        g = defaultdict(lambda: {"in": 0, "cw": 0, "cr": 0, "out": 0, "turns": 0, "runs": 0, "usd": 0.0, "start": "~"})
        for r in rs:
            x = g[key(r)]
            for f in ("in", "cw", "cr", "out", "turns"): x[f] += r[f]
            x["runs"] += 1; x["usd"] += usd(r); x["start"] = min(x["start"], r["start"])
        return g
    head = "| {} | runs | turns | input | cache write | cache read | output | weighted | ≈ $ |\n|---|---|---|---|---|---|---|---|---|"
    line = lambda name, x: f"| {name} | {x['runs']} | {x['turns']} | {k(x['in'])} | {k(x['cw'])} | {k(x['cr'])} | {k(x['out'])} | **{k(weighted(x))}** | ${x['usd']:.2f} |"
    out = ["# Token ledger", "",
           "Generated by `python3 engine/tokens.py` from Claude Code transcripts (merged into `studio/tokens/ledger.json`).",
           "Weighted = input + 1.25×cache write + 0.1×cache read + 5×output (price ratios). ≈ $ uses each model's list price",
           "(PRICE in engine/tokens.py; Opus 5.5 $4/$20, Sonnet 5.5 $2/$10, cache reads $0.20 per M) — compare models by $.",
           "Main-chat turns are charged to a reel only while that reel's agents were running; the rest is `(system)` —",
           "engine, audit and rule work that every later reel reuses.", "", "## Per reel", "",
           head.format("reel")]
    per = group(lambda r: r["slug"])
    out += [line(s, x) for s, x in sorted(per.items(), key=lambda i: i[1]["start"])]
    out += ["", "## Per reel × agent", "", head.format("reel · agent · model")]
    out += [line(f"{s} · {a} · {m}", x) for (s, a, m), x in
            sorted(group(lambda r: (r["slug"], r["agent"], r["model"])).items(), key=lambda i: (i[1]["start"], i[0]))]
    out += ["", "## Per area (visuals / script / vo / sfx)", "", head.format("area")]
    out += [line(a, x) for a, x in sorted(group(lambda r: r["area"]).items())]
    out += ["", "## Per model", "", head.format("model")]
    out += [line(m, x) for m, x in sorted(group(lambda r: r["model"]).items())]
    REPORT.write_text("\n".join(out) + "\n")


def main():
    args = sys.argv[1:]
    if "--dir" in args: dirs = [Path(args[args.index("--dir") + 1]).expanduser()]
    else: dirs = [p for p in (Path.home() / ".claude/projects").glob("*") if p.is_dir()]
    rows = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    for d in dirs: rows.update(scan(d))
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(rows, indent=1, sort_keys=True))
    report(rows)
    reels = {r["slug"] for r in rows.values()}
    print(f"✓ {REPORT.relative_to(ROOT)} · {len(rows)} runs · {len(reels)} reels · "
          f"{k(sum(weighted(r) for r in rows.values()))} weighted")


if __name__ == "__main__":
    main()
