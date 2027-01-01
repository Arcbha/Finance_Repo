#!/usr/bin/env python3
"""engine/edition_case.py — a saved story with a fixed date, built offline from its market data to `done` (Archit 2026-12-23: test
midday, evening and post-market posts at any hour, not when the market opens).

engine/rehearse.py starts at the slide copy of a post that exists. A case starts where a brand-new post does: the market data, the
menu or the feeds, the articles, the one facts call, Sol's plan and the slide words, then every later stage on rehearse.py's own
scratch copy and stand-ins. Nothing is bought, pushed or published, and no page is fetched.

  python3 engine/edition_case.py run <slug|all> [--until <stage>] [--keep <dir>] [--json <file>]
  python3 engine/edition_case.py save <slug>        write web.json from the articles the studio already read (news/inbox/<name>)

studio/fixtures/<slug>/
  case.json      about (what the case is for) · articles (names in news/inbox) or post (a built post whose articles and paid answers
                 are kept) · closes {index: {before, open, close}} (post-market) · symbols {company: NSE symbol}
                 where no article prints it · like (the slug whose switches it runs with)
  menu.json      a deep dive's menu
  candidates.json, files/   a pre-market case: the morning's shortlist, and what the post folder already holds (the GIFT Nifty reading)
  web.json       every page the first stages read: articles, feeds, index charts; any other page is refused, as a blocked site is
  answers/       model answers for this story: facts.json, plan.json, words.json, creative.json; a second and third answer of the same
                 stage are plan-2.json, plan-3.json. Written by hand, or the ones a paid build got. The engine's own checks judge
                 them like a paid answer, so a new rule that they break shows here first.

Exit 0 = every case reached the end; 1 = the list of what stopped it.
"""
import argparse
import functools
import html
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime
from email.utils import format_datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "studio/fixtures"
HOOK = "import edition_case as _case\n{name} = _case.saved_web({name!r}, {name})\n\n\n"


def read(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return {}


def write(p, data):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def names():
    return sorted(p.parent.name for p in CASES.glob("*/case.json"))


# ---------------------------------------------------------------- the web, saved once

def saved_web(kind, real):
    """article.read or morning.fetch, answered from the case named in RM_CASE; the real one when no case is running"""
    case = os.environ.get("RM_CASE")
    if not case:
        return real
    pages = read(Path(case) / "web.json").get(kind) or {}

    @functools.wraps(real)
    def answer(url, *a, **k):
        if url not in pages:
            raise OSError("HTTP 403 (not in the saved case)")
        got = pages[url]
        return (got, "plain") if kind == "read" else got.encode()
    return answer


def chart(symbol, day, c):
    """Yahoo's daily chart for the session and the one before it"""
    import market_gate
    at = lambda d, h, m: int(datetime(d.year, d.month, d.day, h, m, tzinfo=market_gate.IST).timestamp())  # noqa: E731
    prev = market_gate.previous_market_day(day)
    return json.dumps({"chart": {"result": [{
        "meta": {"symbol": symbol, "regularMarketTime": at(day, 15, 30), "regularMarketPrice": c["close"]},
        "timestamp": [at(prev, 9, 15), at(day, 9, 15)],
        "indicators": {"quote": [{"open": [c["before"], c["open"]], "close": [c["before"], c["close"]]}]}}]}})


def replies(answers, kind):
    """a stage's answers in the order they were given; the last one stays the answer when it is asked again"""
    got = [f for f in (answers / f"{kind}{n}.json" for n in ("", "-2", "-3", "-4")) if f.is_file()]
    return [f.read_text() for f in got] or ["{}"]


def keep_post(slug, post):
    """a built post's articles, shortlist and paid answers (engine/paid_calls.py) → this case"""
    import creative_director
    import morning
    case, d = CASES / slug, ROOT / "studio/carousels" / post
    shutil.copy(ROOT / "news/morning" / morning.slug_day(post) / "candidates.json", case / "candidates.json")
    for f in ("gift-nifty.json", "market-evidence.json"):
        if (d / f).is_file():
            (case / "files").mkdir(exist_ok=True)
            shutil.copy(d / f, case / "files" / f)
    calls = read(d / ".paid-calls.json")
    rows = sorted(((v.get("at") or "", k, v["reply"]) for k, v in calls.get("calls", calls).items() if v.get("status") == "answered"))
    count = {}
    for _, key, reply in rows:
        kind = {"facts": "facts", "plan": "plan", "slides": "words", "creative": "creative"}.get(key.rsplit("-", 1)[0].split("-")[0])
        if not kind:
            continue
        if kind == "facts":
            reply = reply["content"][0]["text"]
        elif kind == "words":
            reply = {"slides": reply[0]}
        elif kind == "creative":
            reply = creative_director.extract(reply)
        n = count[kind] = count.get(kind, 0) + 1
        f = case / "answers" / f"{kind}{'' if n == 1 else f'-{n}'}.json"
        write(f, json.loads(reply) if isinstance(reply, str) and reply.lstrip().startswith("{") else reply)
    pages = {}
    for r in read(d / "sources.json"):
        f = d / "sources" / f"{r['id']}.md"
        if r.get("ok") and f.is_file():
            head, _, body = f.read_text().partition("\n\n")
            pages[r["url"]] = {k: r.get(k) for k in ("headline", "published", "domain", "words")} | {"paragraphs": body.strip().split("\n\n")}
    write(case / "web.json", {"read": pages, "fetch": {}})
    print(f"{slug}: {len(pages)} article(s), answers {count}")


def save(slug):
    import urllib.parse
    import edition_flow as ef
    import market_gate
    import morning
    case = CASES / slug
    spec, day = read(case / "case.json"), ef.parse(slug)[1]
    if spec.get("post"):
        return keep_post(slug, spec["post"])
    pages, items = {}, []
    for name in spec["articles"]:
        d = read(ROOT / "news/inbox" / name / "article.json")
        body = (ROOT / "news/inbox" / name / "article.md").read_text().split("\n\n")[1:]
        pages[d["url"]] = {**{k: d.get(k) for k in ("headline", "published", "domain", "words")}, "paragraphs": [p.strip() for p in body if p.strip()]}
        items.append(f"<item><title>{html.escape(d['headline'])}</title><link>{html.escape(d['url'])}</link>"
                     f"<pubDate>{format_datetime(datetime.fromisoformat(d['published']))}</pubDate>"
                     f"<description>{html.escape(d.get('summary') or '')}</description></item>")
    raw = {}
    for name, c in (spec.get("closes") or {}).items():
        def fetch(url, c=c):
            raw[url] = chart(urllib.parse.unquote(re.search(r"chart/([^?]+)", url)[1]), day, c)
            return raw[url]
        ef.session(name, day, fetch)
        if name in market_gate.SYMBOLS:
            market_gate.read_close(name, day, fetch)
    if spec.get("closes"):
        raw[read(morning.CFG)["feeds"][0]["url"]] = "<rss><channel>" + "\n".join(items) + "</channel></rss>"     # one feed answers, the rest refuse
    for name, symbol in (spec.get("symbols") or {}).items():      # Yahoo's answer to edition_flow.ticker_for; no article prints it
        def fetch(url, name=name, symbol=symbol):
            raw[url] = json.dumps({"quotes": [{"symbol": f"{symbol}.NS", "longname": name}]})
            return raw[url]
        ef.ticker_for(name, fetch)
    write(case / "web.json", {"read": pages, "fetch": raw})
    print(f"{slug}: {len(pages)} article(s), {len(raw)} data page(s)")


# ---------------------------------------------------------------- the build

def take(queue):
    return queue.pop(0) if len(queue) > 1 else queue[0]


class Relay:
    """DeepSeek's relay, answered with the case's facts and slide words; also counts the calls"""

    def __init__(self, answers):
        self.calls = []
        outer = self
        queue = {k: replies(answers, k) for k in ("facts", "words")}

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                ask = json.loads(self.rfile.read(int(self.headers["content-length"])))
                text = json.dumps(ask["messages"][-1]["content"], ensure_ascii=False)
                outer.calls.append(("deepseek", len(text) + len(ask.get("system") or "")))
                body = json.dumps({"content": [{"type": "text", "text": take(queue["facts" if "=== S" in text else "words"])}],
                                   "usage": {"input_tokens": 1, "output_tokens": 1}}).encode()
                self.send_response(200)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def offline_web(sb):
    """article.py and morning.py of the scratch copy read the case instead of the web"""
    for f, name in (("article.py", "read"), ("morning.py", "fetch")):
        p = sb / "engine" / f
        t = p.read_text()
        mark = '\nif __name__ == "__main__":'
        if t.count(mark) != 1:
            raise SystemExit(f"engine/{f}: no place for the saved web")
        p.write_text(t.replace(mark, "\n" + HOOK.format(name=name) + mark.lstrip("\n")))


def brand_new(sb, slug, case):
    """nothing of the post exists yet; only the menu does"""
    import edition_flow as ef
    for old in (f"studio/carousels/{slug}", f"studio/posters/{slug}-cover", f"news/inbox/{slug}", f"studio/jobs/{slug}.json"):
        p = sb / old
        shutil.rmtree(p) if p.is_dir() else p.unlink(missing_ok=True)
    if (case / "menu.json").is_file():
        dst = sb / ef.menu_path(slug).relative_to(ef.ROOT)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(case / "menu.json", dst)
    if (case / "files").is_dir():
        shutil.copytree(case / "files", sb / "studio/carousels" / slug)


def switches(sb, slug, like):
    """the case runs with the switches of the post it stands for: wherever studio/model-routing.json names that slug, name this one"""
    def add(node):
        if isinstance(node, dict):
            for v in node.values():
                add(v)
        elif isinstance(node, list) and like in node and slug not in node:
            node.append(slug)
    routing = read(sb / "studio/model-routing.json")
    add(routing)
    write(sb / "studio/model-routing.json", routing)


def own_faces(sb):
    """a saved photo per person: with one stand-in face for everybody, a post with two leaders shows the same picture twice"""
    import rehearse as rh
    top = (rh.lent() or ROOT) / "studio/carousels"                  # a replay's are fixed: this list grew with every post too (E-722)
    photos = sorted(p.resolve().as_uri() for d in ("assets/leaders", "assets/seedream") for p in top.glob(f"*/{d}/*.png"))
    f = sb / "engine/leaders.py"
    text = re.sub(r"fetch=lambda \*a: .*?\):\n", "fetch=lambda *a: saved_face(*a)):\n", f.read_text(), count=1)
    f.write_text(text.replace('if __name__ == "__main__":', f"""FACES, SEEN = {photos!r}, []


def saved_face(person, *_):
    if person not in SEEN:
        SEEN.append(person)
    return FACES[SEEN.index(person) * 7 % len(FACES)], "https://example.invalid/stand-in-photo"


if __name__ == "__main__":""", 1))


def run(slug, until=None, keep=None):
    """one case from `market` to `done` → the report"""
    import rehearse as rh
    case = CASES / slug
    os.environ.update(REQ="case", GITHUB_RUN_ID="1", GITHUB_RUN_ATTEMPT="1")
    sb = rh.scratch(slug, keep)
    studio = relay = None
    report = {"slug": slug, "stages": []}
    try:
        brand_new(sb, slug, case)
        rh.on_controller(sb, slug)
        spec = read(case / "case.json")
        if spec.get("like"):
            switches(sb, slug, spec["like"])
        offline_web(sb)
        own_faces(sb)
        sys.path.insert(0, str(sb / "engine"))
        relay = Relay(case / "answers")
        plans, answer = replies(case / "answers", "plan"), read(case / "answers/creative.json")
        studio = rh.Studio(sb, slug, answer, rh.review_answer(slug, True))
        others = studio.reply

        def reply(role, brief):
            if role != "coordinator-call":
                return others(role, brief)
            studio.calls.append((role, len(brief)))
            return {"model": "stand-in", "result": take(plans)}
        studio.reply = reply
        import produce
        env = {**rh.clean_env(studio.sock), "RM_CASE": str(case), "RM_FLASH_RELAY": relay.url}
        subprocess.run([sys.executable, "engine/jobs.py", "start", slug, "rehearsal", "--pipeline", "carousel"], cwd=sb, env=env, capture_output=True)
        for st in produce.stages_for(slug):
            if st.name == "readiness":                       # asks the providers whether they are up: nothing of this story
                continue
            if st.name == "selection" and (case / "candidates.json").is_file():     # the feeds have moved on: the shortlist of that morning
                shutil.copy(case / "candidates.json", sb / "news/morning" / produce.fill("{date}", slug) / "candidates.json")
                continue
            t0, a, b = time.time(), len(studio.calls), len(relay.calls)
            cmd = [produce.fill(x, slug) for x in st.cmd]
            cmd[0] = sys.executable if cmd[0] == "python3" else cmd[0]
            step_env = {**produce.stage_env(st, env), "PATH": f"{Path(sys.executable).parent}:{env.get('PATH', '')}"}
            if st.name == "pick":
                rc, said = rh.live_pick(sb, slug, cmd, step_env, answer["cover_spec"]["chosen"])
            else:
                r = subprocess.run(cmd, cwd=sb, env=step_env, capture_output=True, text=True)
                rc, said = r.returncode, rh.lines_of(sb, slug, st.name, r.stdout + r.stderr) if r.returncode else []
            asked = studio.calls[a:] + relay.calls[b:]
            roles = [x[0] for x in asked]
            row = {"stage": st.name, "ok": rc == 0, "rc": rc, "seconds": round(time.time() - t0),
                   "asked": {x: roles.count(x) for x in dict.fromkeys(roles)}, "chars": sum(n for _, n in asked)}
            spent = rh.over_budget(st.name, row["asked"])
            if rc or spent:
                row.update(ok=False, stopped_by=said + spent)
            report["stages"].append(row)
            print(f"{'✓' if row['ok'] else '✗'} {st.name} · {row['seconds']} s" + "".join(f" · {n}× {x}" for x, n in row["asked"].items()), flush=True)
            for ln in row.get("stopped_by") or []:
                print("    " + ln.strip()[:420], flush=True)
            if st.name == until:
                break
            if rc:
                if st.name in ("market", "selection", "facts", "plan", "slides", "copy") or not answer:
                    break                                    # nothing after it has anything to work on
                rh.work_round(sb, slug, st.name, answer)
        report["ok"] = all(s["ok"] for s in report["stages"])
        report["model_calls"] = sum(n for s in report["stages"] for x, n in s["asked"].items() if x not in rh.PICTURES)
        return report
    finally:
        if studio:
            studio.close()
        if relay:
            relay.close()
        if keep:
            print(f"scratch copy: {sb}")
        else:
            rh.git("worktree", "remove", "--force", str(sb))
            shutil.rmtree(sb.parent, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("run", "save"))
    ap.add_argument("slug")
    ap.add_argument("--until")
    ap.add_argument("--keep")
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.slug not in names() and not (a.slug == "all" and a.cmd == "run"):
        raise SystemExit(f"no case {a.slug}; saved: {', '.join(names()) or 'none'}")
    if a.cmd == "save":
        return save(a.slug)
    if a.slug == "all":                                       # a process each: every run imports its own scratch copy's engine
        bad = [s for s in names() if subprocess.run([sys.executable, __file__, "run", s, *(["--until", a.until] if a.until else [])]).returncode]
        print(f"{len(names()) - len(bad)} of {len(names())} cases reached the end" + (f"; stopped: {', '.join(bad)}" if bad else ""))
        sys.exit(1 if bad else 0)
    rep = run(a.slug, a.until, a.keep)
    if a.json:
        write(a.json, rep)
    bad = [s["stage"] for s in rep["stages"] if not s["ok"]]
    print(f"{'PASS' if rep['ok'] else 'FAIL'} · {a.slug} · {len(rep['stages'])} stages · stopped at: {', '.join(bad) or 'none'} · "
          f"{rep['model_calls']} model call(s) answered by stand-ins · 0 paid")
    sys.exit(0 if rep["ok"] else 1)


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "engine"))
    main()
