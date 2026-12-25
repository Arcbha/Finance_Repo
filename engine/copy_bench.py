#!/usr/bin/env python3
"""engine/copy_bench.py — DeepSeek slide copy (Phase 2, engine/slide_build.py) against the shipped copy of past editions
(editor 2026-12-18: "benchmark DeepSeek copy against Sonnet" · review: "historical testing using stored assets, with a maximum
$1 DeepSeek testing budget. Report the results before activating production switches").

  python3 engine/copy_bench.py run [--budget 1.00] [slug …]      (GitHub: .github/workflows/copy-bench.yml holds the key)
For every edition: a scratch copy (studio/carousels/bench-<slug>, never committed) with slides 2..N-1 emptied of their words,
picture plan and layout; slide_build.plan writes them through its own relay (the $0.20 post ceiling holds per edition); the
whole bench stops before an edition that could pass the budget (estimate at table price × budget factor,
not a guarantee). A run balance delta is provisional until daily reconciliation. Shipped slides and DeepSeek slides are judged by
the same engine checks (slide_build.problems against the same fact rows) and printed side by side for the editor.
→ studio/budget/bench/<date>-copy.md + .json
"""
import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import edition_budget  # noqa: E402
import post_budget  # noqa: E402
import slide_build  # noqa: E402

DEFAULT = ["premarket-2026-12-17", "premarket-2026-12-18", "postmarket-2026-12-16", "postmarket-2026-12-17",
           "midday-2026-12-16", "midday-2026-12-17", "evening-2026-12-16", "evening-2026-12-17"]
WORDS = ("kicker", "heading", "dek", "rows", "items", "bullets", "copy", "picture", "art", "motif", "layout", "builtBy")
OUT = ROOT / "studio/budget/bench"


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def prepare(slug, hybrid=False):
    """a scratch copy whose open slides have no words; returns (bench slug, shipped spec)"""
    src, b = ROOT / "studio/carousels" / slug, f"bench-{slug}"
    dst = ROOT / "studio/carousels" / b
    shutil.rmtree(dst, ignore_errors=True)
    dst.mkdir(parents=True)
    for f in ("carousel.json", "notes.md", "cover-strategy.md", "facts.json"):
        if (src / f).exists():
            shutil.copy(src / f, dst / f)
    shipped = json.loads((src / "carousel.json").read_text())
    spec = json.loads(json.dumps(shipped))
    spec["slug"], spec["replaces"] = b, slug
    for n in slide_build.open_slides(spec, overwrite=True):
        s = spec["slides"][n - 1]
        if s.get("block") in ("numbered", "bullets") and n in (6, 7) and str(spec.get("kind", slug)).startswith("postmarket"):
            s["blockFixed"] = True                          # post-market 6 and 7 are permanent formats
        if hybrid:
            s["shippedWords"] = slide_build.visible_words(s)
        s["role"] = s.get("kicker") or s.get("slot")          # the planner's skeleton names each slide's role
        for k in WORDS:
            s.pop(k, None)
        if hybrid:
            locked = {k: shipped["slides"][n - 1][k] for k in ("heading", "dek") if shipped["slides"][n - 1].get(k)}
            s.update(locked)
            s["lockedCopy"] = locked
        if not s.get("blockFixed"):
            s.pop("block", None)
    (dst / "carousel.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    return b, shipped


def judge(spec, nums, pack, allowed):
    sl = spec["slides"]
    out = {}
    for n in nums:
        s = sl[n - 1]
        p = slide_build.problems(n, s, sl[n - 2] if n > 1 else None, sl[n] if n < len(sl) else None, pack, allowed)
        out[n] = {"problems": p, "words": slide_build.visible_words(s), "limit": slide_build.slide_word_limit(s), "heading": s.get("heading", ""),
                  "dek": s.get("dek", ""), "layout": s.get("layout"), "block": s.get("block")}
    return out


def morning(date, tmp):
    """Run in a scratch edition. Export verification counts only, never article bodies."""
    import fact_pack
    b = f"bench-morning-{date}"
    import second_source
    extra, quotes = second_source.discover(date)
    fact_pack.sources(b, fact_pack.candidate_urls(b, 5) + extra)
    texts = fact_pack.source_texts(b)
    counts = {"additional_links": len(extra), "market_quotes": quotes, "fetched": len(texts), "independent": len(fact_pack.independent_sources(texts))}
    if counts["independent"] >= 2:
        rows = with_relay(b, tmp / f"{b}.json", lambda: fact_pack.draft(b, quotes=quotes))
        counts.update({k: sum(r["status"] == k for r in rows) for k in ("OK", "HOLD", "DROPPED")})
        counts["evidence"] = [{"id": r.get("id"), "reason": r["reason"], "verified_in": r["verified_in"],
                               "cited": r["cited"], "figure_count": len(r["figures"])} for r in rows]
        counts["usage"] = json.loads((tmp / f"{b}.json").read_text())
    print(counts)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{date}-morning.json").write_text(json.dumps(counts, indent=2) + "\n")


WORDS_BRIEF = """You are a FRESH READER of an Instagram carousel by The Rupee Magazine, an Indian markets page, on {day}.
You have never seen this story and you are new to investing. These are the only words on its slides, in order. The pictures are not made
yet, so never mention pictures. A line with | is a table row. Slide 3 carries a follow line by house rule.

{slides}

Reply with ONLY this JSON object:
{{"what": "what happened, in one sentence", "confusions": [{{"slide": 3, "line": "the exact words", "why": "what you could not follow: an unnamed
'this', a term never explained by what it did, a metaphor you had to decode, a jump the previous line did not set up, a missing who, when or
compared with what, a claim nothing on the slides supports"}}],
"repeats": [{{"slides": [2, 7], "line": "the words", "why": "told twice, nothing new the second time"}}], "score": 1-5}}
score: 5 = a newcomer follows every slide at first read; 4 = follows, one small bump; 3 or less = had to guess somewhere.
Be strict and literal: if you had to guess what a line meant, it is a confusion. A line that is clear is not listed."""


def words_read(trial, tmp):
    """Archit's advisory trial (25 Dec 2026): the first reader's questions asked of the words alone, before artwork. Reads the fixture's
    stories, changes no post, prints every answer as one JSON line; failed calls count. It stops before a call that could pass the budget"""
    import flash_agent
    budget, spent = min(0.05, float(trial["budget"])), 0.0
    worst = 0.004
    for run in range(int(trial["runs"])):
        for slug, s in trial["stories"].items():
            for think in (False, True):
                if spent + worst > budget:
                    print(f"STOP: ${spent:.4f} spent, the next call could pass ${budget}")
                    return
                slides = "\n".join(f"SLIDE {i}\n" + "\n".join(x) for i, x in enumerate(s["slides"], 1))
                ask = [{"role": "user", "content": WORDS_BRIEF.format(day=s["day"], slides=slides)}]
                usage, t0, row = tmp / f"words-{run}-{slug}-{think}.json", time.time(), {"story": slug, "run": run, "think": think}
                try:
                    r = with_relay("bench-words", usage, lambda: flash_agent.call(ask, "You answer with one JSON object.", 8000, draft_only=True, think=think))
                    row["answer"] = "".join(b.get("text") or "" for b in r.get("content") or [])
                except Exception as exc:  # noqa: BLE001 — a failed call is a result of the trial too
                    row["error"] = f"{type(exc).__name__}: {exc}"[:300]
                u = json.loads(usage.read_text()) if usage.exists() else {}
                cost = edition_budget.cost(u) * post_budget.factor() if u.get("requests") else worst       # no record: counted at the worst seen
                spent, worst = spent + cost, max(worst, cost)
                print("WORDS " + json.dumps({**row, "seconds": round(time.time() - t0, 1), "usage": u, "usd": round(cost, 5), "total": round(spent, 5)}, ensure_ascii=False))


def with_relay(b, usage, task):
    port = free_port()
    env = {**os.environ, "SLUG": b}
    relay = subprocess.Popen([sys.executable, str(ROOT / "engine/deepseek_proxy.py"), str(port), str(usage)], env=env, cwd=ROOT)
    import flash_agent
    os.environ["RM_FLASH_RELAY"] = flash_agent.RELAY = f"http://127.0.0.1:{port}"   # RELAY is read once at import
    for _ in range(60):                       # the relay is up when its port answers (the 2nd edition once raced it)
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.5).close()
            break
        except OSError:
            time.sleep(0.25)
    try:
        return task()
    finally:
        relay.terminate()
        relay.wait(timeout=10)


def one(slug, port_usage, hybrid=False):
    b, shipped = prepare(slug, hybrid)
    usage = Path(port_usage) / f"{b}.json"
    t0 = time.time()
    code = with_relay(b, usage, lambda: slide_build.plan(b, overwrite=hybrid))
    spec = json.loads((ROOT / "studio/carousels" / b / "carousel.json").read_text())
    nums = slide_build.open_slides(shipped, overwrite=True)
    pack, allowed = slide_build.facts(b), slide_build.layouts()
    u = json.loads(usage.read_text()) if usage.exists() else {}
    rows = [json.loads(x) for x in (ROOT / "studio/carousels" / b / "stages.jsonl").read_text().splitlines() if x.strip()]
    row = rows[-1] if rows else {}
    tok = {"input": row.get("input", 0), "output": row.get("output", 0)}
    est = u.get("est_usd") if u.get("est_usd") is not None else \
        (tok["input"] * 0.20 + tok["output"] * 0.30) / 1e6 * post_budget.factor()
    return {"slug": slug, "exit": code, "seconds": round(time.time() - t0, 1), "calls": row.get("calls", 0), "tokens": tok,
            "est_usd": round(est, 4), "relay": {k: u.get(k) for k in ("refused", "requests") if k in u},
            "shipped": judge(shipped, nums, pack, allowed), "deepseek": judge(spec, nums, pack, allowed)}


def report(results, billed, budget):
    # A balance delta may belong to an earlier run. Only the daily ledger reconciles it.
    day = time.strftime("%Y-%m-%d")
    if results and results[0].get("hybrid"):
        day += "-bounded-hybrid"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{day}-copy.json").write_text(json.dumps({"budget": budget, "balance_delta_usd": billed, "billed_usd": None, "results": results}, indent=1,
                                                      ensure_ascii=False) + "\n")
    L = [f"# Copy benchmark · {day}", "",
         f"DeepSeek slide copy (engine/slide_build.py, one tool-free call + re-asks) against the shipped copy, judged by the same",
         f"engine checks. Budget ${budget:.2f}. Billing pending daily reconciliation. "
         f"Estimated ${sum(r['est_usd'] for r in results):.4f}.", "",
         "| edition | calls | tokens in/out | est $ | DeepSeek slides valid | shipped slides valid |", "|---|---|---|---|---|---|"]
    if results and results[0].get("hybrid"):
        L[0] += " (replayed shipped headlines and deks, DeepSeek body and visual plan)"
    for r in results:
        dv = sum(not v["problems"] for v in r["deepseek"].values())
        sv = sum(not v["problems"] for v in r["shipped"].values())
        L.append(f"| {r['slug']} | {r['calls']} | {r['tokens']['input']}/{r['tokens']['output']} | {r['est_usd']:.4f} | "
                 f"{dv}/{len(r['deepseek'])} | {sv}/{len(r['shipped'])} |")
    total = sum(len(r["deepseek"]) for r in results)
    L += ["", f"{total} slides across {len(results)} editions. Counts estimate composed text before rendering."]
    for r in results:
        L += ["", f"## {r['slug']}", "", "| slide | shipped heading · dek | DeepSeek heading · dek | DeepSeek checks |", "|---|---|---|---|"]
        for n in sorted(r["deepseek"], key=int):
            s, d = r["shipped"][n], r["deepseek"][n]
            cell = lambda v: f"**{v['heading']}** · {v['dek']} ({v['words']}w, {v['layout']}, {v['block']})".replace("|", "/")
            L.append(f"| {n} | {cell(s)} | {cell(d)} | {'✓' if not d['problems'] else '✗ ' + ' · '.join(d['problems'][:2]).replace('|', '/')} |")
    L += ["", "Judge: the editor (taste, voice) — the engine numbers say only what is checkable. Cold-reader runs on Claude and is",
          "left out to keep consumption off Claude/GPT (editor 2026-12-18)."]
    (OUT / f"{day}-copy.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:12 + len(results)]))


def balance():
    try:
        import provider_usage
        return float(provider_usage.deepseek_balance()["balance"]["total"])
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--budget", type=float, default=1.00)
    a = ap.parse_args()
    if not os.environ.get("DEEPSEEK_API_KEY"):
        sys.exit("no DEEPSEEK_API_KEY — run it in .github/workflows/copy-bench.yml")
    slugs = a.slugs or DEFAULT
    tmp = Path(os.environ.get("RUNNER_TEMP", "/tmp"))
    request = ROOT / "studio/budget/bench-request.json"
    opts = json.loads(request.read_text()) if request.exists() and os.environ.get("GITHUB_EVENT_NAME") == "push" else {}
    if opts.get("words_read") is True:
        before = balance()
        words_read(json.loads((ROOT / "engine/fixtures/words-read-trial.json").read_text()), tmp)
        print(f"balance before {before} · after {balance()}")
        return
    hybrid = opts.get("hybrid") is True
    if hybrid:
        print("Hybrid replay using saved headings and deks. No new Claude call.")
    before = balance()
    spent, worst, results = 0.0, 0.05, []
    for slug in slugs:
        if not (ROOT / "studio/carousels" / slug / "carousel.json").exists():
            print(f"skip {slug}: no carousel.json")
            continue
        if spent + worst * 1.5 > a.budget:
            print(f"STOP before {slug}: ${spent:.4f} spent, the next could pass the ${a.budget:.2f} budget")
            break
        try:
            r = one(slug, tmp, hybrid)
            r["hybrid"] = hybrid
        except Exception as exc:              # one edition failing never loses the others' results
            print(f"{slug}: FAILED — {type(exc).__name__}: {exc}")
            continue
        results.append(r)
        spent += r["est_usd"]
        worst = max(worst, r["est_usd"])
        print(f"{slug}: {r['calls']} call(s), ~${r['est_usd']:.4f} · total ~${spent:.4f}")
    after = balance()
    billed = round(before - after, 4) if before is not None and after is not None else None
    report(results, billed, a.budget)
    if opts:
        date = opts.get("morning")
        if date and time.strftime("%Y-%m-%d", time.strptime(date, "%Y-%m-%d")) == date:
            morning(date, tmp)
    for slug in slugs:
        shutil.rmtree(ROOT / "studio/carousels" / f"bench-{slug}", ignore_errors=True)


if __name__ == "__main__":
    main()
