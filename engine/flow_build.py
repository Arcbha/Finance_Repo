#!/usr/bin/env python3
"""engine/flow_build.py — the daily flow chart reel built by code (2026-12-23, Archit's audit: 149 DeepSeek calls and a 5.3M-token
Sol session for one chart that never moves).

  facts   subject + P&L from Screener (flow_facts.py), every figure confirmed against the company's own filing (flow_filing.py) · 0 calls
  words   the headline and the one-paragraph description · ONE DeepSeek call; a line that fails the checks → the code's own line
  chart   look A or B, bands, labels, takeaway, source line; the layout is measured and refitted until nothing collides · 0 calls
  desk    accuracy, clarity and safety on the finished frame · ONE Sonnet call, once more only after a wording fix
  render  MP4 + the engine's gates (flowviz.py), preview, topic ledger, notes, job record · 0 calls

The desk reads the still before the video is made: the chart is static, so a fix never costs a second render. Every stage leaves
its file (filing.json, flow.json, desk.json, audit.txt), and Retry goes on from the first one missing or out of date.

  python3 engine/flow_build.py run <flow-YYYY-MM-DD[-vN]>
      exit 0 done · 1 stopped, the cause on the last line · 2 not handled (switch off, or no company's figures held): the planner
      runs the reel as before · 75 the desk's provider is limited, the time is in $RUNNER_TEMP/controller-waiting
Switch: studio/model-routing.json economics.budget.phases "16_flow_build" (or phase_slugs for one reel).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import flow_facts  # noqa: E402
import flow_filing  # noqa: E402
import flowviz  # noqa: E402

PHASE = "16_flow_build"
SLUG = re.compile(r"flow-(\d{4}-\d{2}-\d{2})(-v\d+)?")
TRIES = 12                    # companies tried before the reel goes back to the planner
SMALL = 1.0                   # a band under ₹1 of ₹100 joins its neighbour: too thin to read
RIGHT, BRAND_GAP = 694, 10    # px: labels end here; free space around the logo
HYPE = re.compile(r"\b(?:buy|sell|hold|invest|target|multibagger|guaranteed?|must|should|soar\w*|skyrocket\w*|crash\w*|shocking|insane)\b|!", re.I)
FRACTIONS = {"half": (48, 52), "third": (32, 35), "quarter": (24, 26), "fifth": (19, 21), "tenth": (9.5, 10.5)}
SYSTEM = """You write the headline of one flow chart for ordinary Indian readers (The Rupee Magazine).
Return ONE JSON object, no prose: {"title": ["line 1", "line 2"], "about": "…"}.
title: the finding named below, as one plain sentence over 2 lines (3 at most), each line within the length given. Name the
company the way people say it. Carry the finding's own ₹ figure exactly as given, once, and no other figure except ₹100.
Present tense, simple words a 12-year-old follows, no advice, no hype, no question, no full stop. A finding about profit
names it: "operating profit" or "profit".
about: 2 or 3 plain sentences that explain the flow, using only the figures given, exactly as given. Every sentence states a
figure. Never explain a cause, and never say who feels it or what it means: the figures do not show that."""


class Stop(Exception):
    """the reel stops here; the message is the cause"""


class Wait(Exception):
    def __init__(self, why, until):
        super().__init__(why)
        self.until = until


def folder(slug):
    return ROOT / "studio/flowviz" / slug


def rj(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return {}


def wj(p, data):
    Path(p).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def record(slug, step, status, calls=(), problems=(), error=""):
    import step_result as sr
    sr.record(slug, sr.StepResult(step, status, calls=list(calls), problems=list(problems), error=error))


def jobs(*args):
    subprocess.run([sys.executable, str(ROOT / "engine/jobs.py"), *args], cwd=ROOT, capture_output=True, text=True)


# ---------------------------------------------------------------- facts
def facts(slug, note=""):
    """→ {name, pack, filing}: the first company whose figures its own filing confirms; None when none holds"""
    d = folder(slug)
    saved = rj(d / "filing.json")
    if saved.get("filing"):
        return saved
    today = date.fromisoformat(SLUG.fullmatch(slug).group(1))
    tried, spare = [], None
    turn = b_turn(slug)
    # in choose()'s order, companies whose filing link is saved first
    known = flow_filing.known()
    for c in sorted(flow_facts.choose(today, note), key=lambda c: c["symbol"] not in known)[:TRIES]:
        try:
            pack = flow_facts.pack(c["symbol"])
            got, why = flow_filing.second_source(pack) if pack else (None, "Screener's figures do not add up")
        except Exception as e:  # noqa: BLE001 — one company's page or filing failing moves to the next
            got, why = None, f"{type(e).__name__} {str(e)[:80]}"
        if got and shown(bands(pack, got, "A")) < 4:
            got, why = None, "fewer than four confirmed bands"
        if got and one_off(got["quarters"][pack["latest"]]) and not fits_b({"pack": pack, "filing": got}):
            got, why = None, "a one-off moved the profit, and look B, which stops before it, does not fit this company"
        if got:
            out = {"by": "flow-build", "name": c["name"], "symbol": c["symbol"], "pack": pack, "filing": got}
            if not turn or fits_b(out):
                return keep(slug, {**out, "tried": tried})
            spare, why = spare or out, "look A would run a third day and look B does not fit this company"
        tried.append(f"{c['symbol']}: {why}")
        print(f"flow facts · {tried[-1]}")
    return keep(slug, {**spare, "tried": [t for t in tried if not t.startswith(spare["symbol"] + ":")]}) if spare else None     # a third A day beats a reel from the planner


def shown(b):
    """the bands that tell the story: every cost and the profit, or the loss, which is drawn on the way in"""
    return len(b["out"]) + ("loss" in b["in"])


def keep(slug, out):
    d = folder(slug)
    d.mkdir(parents=True, exist_ok=True)
    wj(d / "facts-pack.json", {"slug": slug, "subject": out["name"], **out["pack"]})
    wj(d / "filing.json", out)
    return out


def b_turn(slug):
    """the last two reels were both look A, so a third is due another look (FLOWVIZ §2: never one look three days running)"""
    posts = [p for p in rj(ROOT / "studio/flowviz/topics.json").get("posts", []) if p["slug"] != slug]
    return [p.get("look") for p in posts[-2:]] == ["A", "A"]


def one_off(q):
    """a one-off the filing shows apart is 5 % of the profit before tax or more: "profit fell" would then mislead. IRCTC's ₹116 crore
    provision took ₹8.7 of the ₹10 its profit lost, and the chart netted it against other income as ₹2.7"""
    return abs(q.get("exceptional") or 0) >= 0.05 * abs(q["pbt"])


def fits_b(f):
    """look B needs four bands, each wide enough to read"""
    q = f["filing"]["quarters"][f["pack"]["latest"]]
    out = split(q, "B")["out"]
    return len(out) == 4 and min(out.values()) > 0.03 * q["revenue"]


# ---------------------------------------------------------------- figures → bands
def short(name):
    """the name people use: "Eternal (Zomato, Blinkit)" → Eternal, "Titan Company" → Titan"""
    return re.sub(r"\s+(?:Company|Industries|Products|Limited|Ltd)$", "", re.sub(r"\s*\(.*?\)", "", name)).strip()


BRAND = {"Eternal": "Zomato"}          # companies few people know by their own name


def titled(name):
    """the company in the chart's subtitle, with the brand people know it by"""
    s = short(name)
    return f"{s} ({BRAND[s]})" if s in BRAND else s


def items(q):
    """one quarter's confirmed lines, ₹ crore; they add up to the money that came in, by construction"""
    goods = q.get("materials")
    running = q["total_expenses"] - q["staff"] - q["finance"] - q["depreciation"] - (goods or 0)
    # everything between revenue − expenses and profit before tax: other income, a share in associates, one-offs
    other = q["pbt"] - (q["revenue"] - q["total_expenses"])
    return {"goods": goods, "running": running, "staff": q["staff"], "wear": q["depreciation"], "interest": q["finance"],
            "tax": q["pbt"] - q["net_profit"], "profit": q["net_profit"], "other": other,
            "operating": q["revenue"] - (q["total_expenses"] - q["finance"] - q["depreciation"])}


NAMES = {"goods": "Materials & goods", "running": "Other running costs", "staff": "Staff", "wear": "Depreciation & interest", "interest": "Interest",
         "tax": "Tax", "profit": "Profit", "operating": "Operating profit", "oneoff": "One-offs & other items",
         "loss": "Loss", "taxcredit": "Tax credit", "other": "Other income", "sales": "Sales"}


def band_name(k, b):
    """the name a band carries everywhere; one that took in a line too thin to draw says so (E-377)"""
    if k == "sales" and "other income" in b["folded"]:
        return "Sales & other income"
    thin = set(b["folded"]) - {"other income"}
    if k == "wear" and "interest" in b["out"]:
        return "Depreciation"
    if k == "interest" and thin:
        return "Interest & other"
    if k == "wear" and thin:
        return "Depreciation, interest, etc."
    return NAMES[k]


def split(q, look):
    """{in, out, base}: ₹ crore. A: everything that came in → costs, tax, profit. B: sales → running costs, operating profit"""
    it = items(q)
    if look == "B":
        out = {k: it[k] for k in ("goods", "running", "staff", "operating") if it[k]}
        return {"in": {"sales": q["revenue"]}, "out": out, "base": q["revenue"]}
    ins, out = {"sales": q["revenue"]}, {k: it[k] for k in ("goods", "running", "staff", "wear", "interest") if it[k]}
    (ins if it["other"] >= 0 else out)["other" if it["other"] >= 0 else "oneoff"] = abs(it["other"])
    base = sum(ins.values())                       # what came in; a loss is drawn as an inflow beside it
    if it["tax"] >= 0:
        out["tax"] = it["tax"]
    else:
        ins["taxcredit"] = -it["tax"]
    if it["profit"] >= 0:
        out["profit"] = it["profit"]
    else:
        ins["loss"] = -it["profit"]
    return {"in": ins, "out": out, "base": base}


def printed(ins, outs):
    """both sides as printed, and the decimals used: one when each side still adds up to the same total, else two"""
    total = sum(ins.values())
    for places in (1, 2):
        got = [{k: round(v, places) for k, v in side.items()} for side in (ins, outs)]
        if all(abs(sum(r.values()) - round(total, places)) < 10 ** -places / 2 for r in got):
            break
    else:                                          # a paisa of rounding goes to the largest band, where it cannot be seen
        for r in got:
            last = max(r, key=r.get)
            r[last] = round(r[last] + round(total, 2) - sum(r.values()), 2)
    return got[0], got[1], places


def bands(pack, filing, look):
    """what the chart draws, per ₹100, with last year's figure for each band when the filing's year-ago column held"""
    latest = pack["latest"]
    cur = split(filing["quarters"][latest], look)
    per = lambda s: {side: {k: 100 * v / s["base"] for k, v in s[side].items()} for side in ("in", "out")}  # noqa: E731
    now = per(cur)
    folded = []
    if 0 < now["in"].get("other", 0) < SMALL:      # "Sales & other income": one inflow
        now["in"]["sales"] += now["in"].pop("other")
        folded.append("other income")
    if min(now["out"].get("wear", 0), now["out"].get("interest", 0)) < SMALL and look == "A":      # one band unless both can be drawn (E-430)
        now["out"]["wear"] = now["out"].get("wear", 0) + now["out"].pop("interest", 0)
    last = "interest" if "interest" in now["out"] else "wear"
    for k in ("tax", "oneoff"):
        if 0 <= now["out"].get(k, SMALL) < SMALL:
            now["out"][last] = now["out"].get(last, 0) + now["out"].pop(k)
            folded.append(NAMES[k].lower())
    ago = next((k for k in filing["quarters"] if k != latest), None)
    then = split(filing["quarters"][ago], look) if ago else {"in": {}, "out": {}, "base": 1}
    if ago and cur["base"] == cur["in"]["sales"]:  # this quarter's ₹100 is sales alone, so last year's is too
        then["base"] = then["in"]["sales"]
    was = per(then)
    if ("goods" in cur["out"]) != ("goods" in then["out"]):      # goods read in one year only: the other running costs hold them in the other
        for k in ("goods", "running"):
            was["out"].pop(k, None)
    if ago and one_off(filing["quarters"][ago]):   # last year's profit held a one-off: only its costs and operating profit compare
        was = {side: {k: v for k, v in s.items() if k in ("goods", "running", "staff", "operating")} for side, s in was.items()}
    inn, out, places = printed(now["in"], now["out"])
    crore = {k: round(v * cur["base"] / 100) for side in ("in", "out") for k, v in now[side].items()}
    return {"look": look, "in": inn, "out": out, "crore": crore, "places": places, "base": cur["base"], "folded": folded, "ago": ago,
            "was": {k: round(v, places) for side in ("in", "out") for k, v in was[side].items() if k not in ("sales", "wear", "interest")}}


def money(v, b):
    """₹58, ₹8.4; every figure of a two-decimal chart prints two (₹8.40)"""
    return f"₹{v:.0f}" if v == int(v) else f"₹{v:.{b['places']}f}"


def finding(b):
    """the point of the story, chosen by code: a loss; the figure that moved most in a year; else the largest cost"""
    val = {**b["in"], **b["out"]}
    kept = "operating" if b["look"] == "B" else "profit"
    if "loss" in val:
        return "loss"
    if kept in val and kept in b["was"] and abs(val[kept] - b["was"][kept]) >= 1:
        return kept
    moved = {k: abs(v - b["was"][k]) for k, v in b["out"].items() if k in b["was"] and k in ("goods", "running", "staff")}
    big = max(moved, key=moved.get, default=None)
    if big and moved[big] >= 2:
        return big
    return "goods" if val.get("goods", 0) >= 30 else kept if kept in val else max(b["out"], key=b["out"].get)


def choose_look(slug, b_ok):
    """A and B take turns; never one look three days running (FLOWVIZ §2). B needs an operating profit to show"""
    posts = [p for p in rj(ROOT / "studio/flowviz/topics.json").get("posts", []) if p["slug"] != slug]
    last = posts[-1]["look"] if posts else "B"
    return "B" if b_ok and last == "A" else "A"


# ---------------------------------------------------------------- words
SAY = {"goods": ("spends", "on materials and goods"), "running": ("spends", "on other running costs"), "staff": ("spends", "on staff"),
       "wear": ("spends", "on depreciation and interest"), "interest": ("spends", "on interest"),
       "tax": ("pays", "in tax"), "oneoff": ("spends", "on one-offs"),
       "profit": ("keeps", "as profit"), "operating": ("keeps", "as operating profit")}


def base_words(b):
    return "₹100 of sales" if b["look"] == "B" else "₹100 that comes in"


def own_title(name, point, b, width):
    """the code's own headline: always true, never fancy"""
    v = money({**b["in"], **b["out"]}[point], b)
    verb, where = SAY.get(point, ("", ""))
    if point in ("wear", "interest") and band_name(point, b) != NAMES[point]:
        where = "on " + band_name(point, b).lower()
    text = f"{name} loses {v} for every ₹100 that comes in" if point == "loss" else f"{name} {verb} {v} of every ₹100 {where}"
    return wrap(text, width)


def wrap(text, width):
    lines = [""]
    for w in text.split():
        if lines[-1] and len(lines[-1]) + 1 + len(w) > width:
            lines.append("")
        lines[-1] = (lines[-1] + " " + w).strip()
    return lines


def fit(lines, width):
    """the same words, broken by code when a line is too long: a model does not count characters"""
    return wrap(" ".join(lines), width) if any(len(x) > width for x in lines) else lines


def plain_title(names, point, b, width):
    """the code's own headline under the first name that keeps it to three lines (Tata Consultancy Services, else TCS)"""
    tries = [own_title(n, point, b, width) for n in names]
    return next((t for t in tries if len(t) <= 3), tries[0])


def takeaway(point, b):
    """the number that matters beside its year-ago figure (FLOWVIZ grammar); direction is computed, never written by a model"""
    v = {**b["in"], **b["out"]}[point]
    name = band_name(point, b)
    if point == "loss":
        was = b["was"].get(point)
        return f"Loss: {money(v, b)} for every ₹100 in, " + (
            f"or ₹{b['crore'][point]:,} crore" if was is None else "the same as a year ago" if v == was else
            f"{'up' if v > was else 'down'} from {money(was, b)} a year ago")
    if point not in b["was"]:
        return f"{name}: {money(v, b)} of every ₹100, or ₹{b['crore'][point]:,} crore"
    was = b["was"][point]
    return f"{name}: {money(v, b)} of every ₹100, " + (
        "the same as a year ago" if v == was else f"{'up' if v > was else 'down'} from {money(was, b)} a year ago")


def figures_in(text):
    return [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", text)]


def title_problems(lines, name, match, point, b, width):
    text = " ".join(lines)
    v = {**b["in"], **b["out"]}[point]
    out = []
    if not 2 <= len(lines) <= 3 or any(len(x) > width for x in lines):
        out.append(f"2 or 3 lines of at most {width} characters")
    if not any(re.search(r"\b" + re.escape(w) + r"\b", text, re.I) for w in [name, *match]):
        out.append("the company is not named")
    figs = [x for x in figures_in(text) if x != 100]
    if figs != [v]:
        out.append(f"the figure must be {money(v, b)}, once, and no other")
    for word, (lo, hi) in FRACTIONS.items():
        if re.search(rf"\b{word}\b", text, re.I) and not lo <= v <= hi:
            out.append(f'"{word}" is not {v}')
    what = {"operating": "operating profit", "profit": "profit"}.get(point)
    if what and what not in text.lower():          # "IRCTC keeps ₹30.6 of every ₹100": it keeps ₹19.8 (E-549)
        out.append(f'what is kept must be named: "{what}"')
    if HYPE.search(text) or "<" in text or "*" in text or "_" in text:
        out.append("advice, hype or markup")
    return out


def about_problems(text, b):
    known = [100.0, *b["in"].values(), *b["out"].values(), *b["was"].values(), *map(float, b["crore"].values())]
    out = [f"{x:g} is not a figure of this chart" for x in figures_in(re.sub(r"\b20\d{2}\b", "", text)) if x not in known]
    bare = [x for x in re.split(r"(?<=[.!?])\s+", text) if x and not re.search(r"\d", x)]
    return out + (["advice, hype or markup"] if HYPE.search(text) or "<" in text else []) + \
        [f"no figure backs: {x[:60]}" for x in bare] + \
        ([] if 40 <= len(text) <= 420 else ["40 to 420 characters"])


def own_about(name, b, quarter):
    parts = ", ".join(f"{money(v, b)} {band_name(k, b).lower()}" for k, v in b["out"].items())
    return f"How every {base_words(b)} at {name} was used in the {quarter} quarter: {parts}."


def ask_words(msg):
    import flash_agent
    r = flash_agent.call([{"role": "user", "content": msg}], SYSTEM, max_tokens=900, draft_only=True, think=False)
    return ["".join(x.get("text", "") for x in r.get("content") or [] if x.get("type") == "text"), r.get("usage") or {}]


def words(slug, f, b, point, ask=ask_words):
    """→ {title: [lines], about}. One call; whatever fails its check is the code's own line instead"""
    import json_mend
    import paid_calls
    import step_result as sr
    name = short(f["name"])
    width = 25 if b["look"] == "B" else 32
    match = next((c["match"] for c in rj(ROOT / "studio/flowviz/recall.json").get("companies", []) if c["symbol"] == f["symbol"]), [])
    v = {**b["in"], **b["out"]}[point]
    msg = (f"Company: {f['name']} (people say: {', '.join([name, *match])}). Quarter: {f['pack']['latest']}, {f['pack']['basis']}.\n"
           f"Every figure is per {base_words(b)}.\n" +
           "\n".join(f"- {band_name(k, b)}: {money(x, b)}" + (f" (a year ago {money(b['was'][k], b)})" if k in b["was"] else "")
                     for k, x in {**b["in"], **b["out"]}.items()) +
           f"\nThe finding: {band_name(point, b)}, {money(v, b)}. Plain version: \"{' '.join(own_title(name, point, b, 99))}\".\n"
           f"Line length: at most {width} characters.")
    calls, problems, data = [], [], {}
    try:
        (text, usage), key, reused = paid_calls.ask(folder(slug), "words", "deepseek", [SYSTEM, msg], lambda: ask(msg))
        data = json_mend.mend(text) or {}
        if not reused:
            calls = [sr.call("deepseek", "flow-words", model="deepseek-flash", requests=1,
                             tokens=sum(int(usage.get(k) or 0) for k in ("input_tokens", "output_tokens", "cache_read_input_tokens",
                                                                         "cache_creation_input_tokens")) or None)]
        paid_calls.settle(folder(slug), [key], True)
    except Exception as e:  # noqa: BLE001 — the code's own lines are always there
        problems.append(f"words call: {type(e).__name__} {str(e)[:120]}")
    title = [str(x).strip() for x in data.get("title") or [] if str(x).strip()] if isinstance(data.get("title"), list) else []
    title = fit(title, width)
    bad = title_problems(title, name, match, point, b, width)
    about = " ".join(str(data.get("about") or "").split())
    bad_about = about_problems(about, b)
    out = {"title": plain_title([name, *match], point, b, width) if bad else title,
           "about": own_about(name, b, f["pack"]["latest"]) if bad_about else about}
    record(slug, "words", "done", calls, problems + [f"title: {x}" for x in bad] + [f"about: {x}" for x in bad_about])
    return out


# ---------------------------------------------------------------- chart
def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;")


def run(t, s, **k):
    return [{"t": esc(t), "s": s, **k}]


def source_line(f):
    q = f["pack"]["latest"]
    # the subtitle already says which basis, so the line has room for the duty
    basis, net = ("", ", after excise duty") if f["filing"]["quarters"][q].get("excise") else (f" {f['pack']['basis']}", "")
    return f"Source: {short(f['name'])}{basis} results, {q} quarter · Screener.in · per ₹100, rounded{net}"


def spec_a(slug, f, b, point, w, scale):
    colour = {"loss": "yellow", "taxcredit": "yellow", "tax": "yellow", "profit": "green"}
    tone = lambda k: "red" if k == point and k not in ("loss", "profit") else colour.get(k, "blue")  # noqa: E731
    s = json.loads((flowviz.BASE / flowviz.LOOKS["A"]["template"]).read_text())
    nodes = []
    for k, v in b["in"].items():
        name = band_name(k, b)
        big = v * scale >= 62
        label = [run(money(v, b), "valueL"), run(name, "nameL"), run(f"₹{b['crore'][k]:,} crore", "note")] if big else \
            [run(money(v, b), "value") + run(name, "name")]
        nodes.append({"id": k, "col": "L", "value": v, "color": colour.get(k, "green"), "label": label})
    total = round(sum(b["in"].values()), 2)
    nodes.append({"id": "hub", "col": "M", "value": total, "hub": True, "labelSide": "above", "labelGap": 7,
                  "label": [run(money(total, b), "hub"), run("came in" if total == 100 else "spent for every ₹100 in", "hubNote")]})
    for k, v in b["out"].items():
        if k == point or v * scale >= 62:
            hot = {"c": tone(k), "cp": "text"} if tone(k) == "red" else {}
            label = [run(money(v, b), "valueXL", **hot, **({} if k == point else {"o": {"s": 25}})), run(band_name(k, b), "nameXL"),
                     run(f"₹{b['crore'][k]:,} crore", "note")]
        else:
            label = [run(money(v, b), "value") + run(band_name(k, b), "name")]
        nodes.append({"id": k, "col": "R", "value": v, "color": tone(k), "label": label, **({"gapBefore": 17} if k == "profit" else {})})
    links = [{"from": k, "to": "hub", "value": v} for k, v in b["in"].items()] + \
            [{"from": "hub", "to": k, "value": v} for k, v in b["out"].items()]
    s.update(scale=scale, nodes=nodes, links=links,
             title={"text": "\n".join(map(esc, w["title"])), "x": 44, "y": 204 if len(w["title"]) == 2 else 161},
             subtitle={"text": esc(f"Where every ₹100 went · {titled(f['name'])}, {f['pack']['basis']}, {f['pack']['latest']} quarter"),
                       "x": 44, "y": 293},
             footer={"takeaway": takeaway(point, b), "source": esc(source_line(f)), "x": 44, "y": 1028})
    return s


def spec_b(slug, f, b, point, w, scale, start=46, end=664):
    s = json.loads((flowviz.BASE / flowviz.LOOKS["B"]["template"]).read_text())
    rest = iter(("blue", "yellow", "blue2", "lgrey"))
    tone = {k: "red" if k == point else "green" if k == "operating" else next(rest) for k in b["out"]}
    top = {"id": "sales", "col": "T", "value": 100, "color": "dark",
           "label": [run("₹100", "top"), run(f"of sales, {f['pack']['latest']} quarter", "topNote")]}
    hub = {"id": "hub", "col": "M", "value": 100, "hub": True, "segmented": "in"}
    ends = []
    for k, v in b["out"].items():
        ends.append({"id": k, "col": "B", "value": v, "color": tone[k],
                     "label": [run(money(v, b), "bot"), *[run(x, "botName") for x in wrap(band_name(k, b), 20)],
                               run(f"₹{b['crore'][k]:,} cr", "botNote")]})
    three = len(w["title"]) == 3
    head = [esc(x) for x in w["title"]]
    figure = money({**b["in"], **b["out"]}[point], b)
    head = [x.replace(figure, f"**__{figure}__**", 1) if figure in x else x for x in head]
    cols = {c["id"]: c for c in s["columns"]}
    cols["T"].update(pos=432, start=170)
    cols["M"].update(pos=532, start=170)
    cols["B"].update(pos=850, start=start, end=end, labelGapX=4)
    s.update(scale=scale, nodes=[top, hub, *ends], columns=list(cols.values()),
             links=[{"from": "sales", "to": "hub", "value": 100}] + [{"from": "hub", "to": k, "value": v} for k, v in b["out"].items()],
             title={"text": "\n".join(head), "x": 44, "y": 150 if three else 190, "o": {"s": 48, "lh": 0.98}, "hlFrom": 58, "hlTo": 92},
             subtitle={"text": esc(f"{titled(f['name'])}, {f['pack']['basis']}, {f['pack']['latest']} quarter") +
                       "\nOperating profit = before depreciation, interest and tax", "x": 44, "y": 306 if three else 300},
             footer={"takeaway": takeaway(point, b), "source": esc(source_line(f)), "x": 44, "y": 1032, "sourceDy": 33})
    return s


def fit_problems(layout, spec):
    """tighter than the engine's layout gate: labels inside the right margin, nothing on the logo, no text on a neighbouring line"""
    boxes = [x for x in layout["boxes"] if x["w"] > 0 and x["h"] > 0]
    b = spec["brand"]
    cx, cy, r = b["x"] + 50, b["y"] + b.get("r", 13), 30 + BRAND_GAP
    logo = lambda x: x["y"] > 960 and x["x"] + x["w"] > cx + 24 - r and abs(x["x"] + x["w"] / 2 - cx) < 24  # noqa: E731
    out = []
    for x in boxes:
        if logo(x):
            continue                                # the logo's own letters
        if x["x"] + x["w"] > RIGHT or x["x"] < 26:
            out.append(("wide", f"{x['text']!r} leaves the margin"))
        dx = max(x["x"] - cx, 0, cx - (x["x"] + x["w"]))
        dy = max(x["y"] - cy, 0, cy - (x["y"] + x["h"]))
        if (dx * dx + dy * dy) ** 0.5 < r:
            out.append(("logo", f"{x['text']!r} touches the logo"))
    nodes = {n["id"]: n for n in layout["info"]["nodes"]}
    if spec["orientation"] == "h":
        top, end = min(n["a0"] for n in nodes.values()), max(n["a1"] for n in nodes.values())
        head = max(x["y"] + x["h"] for x in boxes if x["y"] < 315 and not x.get("node"))
        labels = [x["y"] for x in boxes if x.get("node")]
        if min([top, *labels]) < head + 6 or end > spec["footer"]["y"] - 14 or max(labels) > spec["footer"]["y"] - 30:
            out.append(("tall", "the chart meets the headline or the takeaway"))
    for i, x in enumerate(boxes):
        for y in boxes[i + 1:]:
            if x["el"] == y["el"]:
                continue
            if min(x["x"] + x["w"], y["x"] + y["w"]) - max(x["x"], y["x"]) > -4 and \
                    min(x["y"] + x["h"], y["y"] + y["h"]) - max(x["y"], y["y"]) > -1:
                out.append(("overlap", f"{x['text']!r} × {y['text']!r}"))
    return out


def chart(slug, f, b, point, w):
    """flow.json + color.json + the still, refitted by measurement"""
    d = folder(slug)
    look = b["look"]
    total = sum(b["in"].values())
    scale = 540 / total if look == "A" else 2.59
    title_size = 40.3 if look == "A" else 48.0
    footer, inset = {}, {}
    problems = []
    for _ in range(9):
        s = spec_a(slug, f, b, point, w, round(scale, 3)) if look == "A" else spec_b(slug, f, b, point, w, scale, **inset)
        s.pop("calibration", None)
        s["title"]["o"] = {**s["title"].get("o", {}), "s": round(title_size, 1)}
        s["footer"].update(footer)
        s.update(id=slug, look=look, about=w["about"], topic={"subject": f["name"], "side": "company"},
                 brand={"x": 580, "y": 1034, "r": 16, "letter": "R", "lines": ["The Rupee", "Magazine"]}, by="flow-build", sources=sources(f))
        wj(d / "flow.json", s)
        flowviz.write_color(d, look)
        if not flowviz.check(d, quiet=True):
            flowviz.check(d)
            raise Stop("chart failed: the figures and the bands disagree (flowviz.py check)")
        flowviz.capture(d, d / "stills", "stills", "60")
        layout = json.loads((d / "stills/layout.json").read_text())
        problems = fit_problems(layout, s)
        if not problems and flowviz.layout_gate(d, layout):
            record(slug, "layout", "done")
            return s
        kinds = {k for k, _ in problems} or {"overlap"}
        if any(k == "wide" and any(line[:8] in t for line in w["title"]) for k, t in problems):
            title_size *= 0.94
        if "logo" in kinds:                         # two lines beside the logo instead of one across it
            footer = {"takeaway": "\n".join(wrap(takeaway(point, b), 40)), "y": 1010, "sourceDy": 54}
        if look == "A" and kinds & {"tall", "overlap"}:
            scale *= 0.95
        if look == "B" and "wide" in kinds:         # the outer labels are wider than their bars: bring the bars in
            inset = {"start": inset.get("start", 46) + 8, "end": inset.get("end", 664) - 14}
    raise Stop("chart failed: no layout fits: " + "; ".join(t for _, t in problems[:3]))


def sources(f):
    """house rule: two independent sources, each with the figures it prints"""
    fil, latest = f["filing"], f["pack"]["latest"]
    line = lambda q: ", ".join(f"{k.replace('_', ' ')} {v:,.2f}" for k, v in fil["quarters"][q].items() if v is not None)  # noqa: E731
    return [{"name": f"{f['name']} · {f['pack']['basis']} financial results, {latest} quarter (company filing, page {fil['page']})",
             "url": fil["url"], "figures": "₹ crore. " + " | ".join(f"{q}: {line(q)}" for q in fil["quarters"])},
            {"name": f["pack"]["source"]["name"], "url": f["pack"]["source"]["url"],
             "figures": "₹ crore. " + " | ".join(
                 f"{q}: " + ", ".join(f"{k.replace('_', ' ')} {v:,.0f}" for k, v in {**x, **(x.get("expense_lines") or {})}.items()
                                      if isinstance(v, (int, float))) for q, x in f["pack"]["quarters"].items())}]


def notes(slug, f, b, point):
    """the arithmetic behind every printed figure"""
    rows = "\n".join(f"| {band_name(k, b)} | {b['crore'][k]:,} | {money(v, b)} | {money(b['was'][k], b) if k in b['was'] else '—'} |"
                     for k, v in {**b["in"], **b["out"]}.items())
    src = "\n".join(f"{n}. {x['name']}\n   {x['url']}\n   {x['figures']}" for n, x in enumerate(sources(f), 1))
    text = (f"# {slug} · {f['name']} · {f['pack']['latest']} quarter ({f['pack']['basis']})\n\nBuilt by engine/flow_build.py. Look {b['look']}; "
            f"the point of the story: {band_name(point, b).lower()}.\nEvery figure = ₹ crore ÷ {b['base']:,.2f} × 100. Other running costs = total "
            "expenses less the lines shown. Tax = profit before tax less profit for the period (all owners). Other income = profit before tax "
            "less (revenue − total expenses), so it holds a share in associates and one-offs too."
            + (" Sales and total expenses are after excise duty, which the filing prints inside both."
               if f["filing"]["quarters"][f["pack"]["latest"]].get("excise") else "")
            + (f" Too thin to draw alone, added to its neighbour: {', '.join(b['folded'])}." if b["folded"] else "") +
            f"\n\n| Line | ₹ crore | per ₹100 | {b['ago'] or 'year ago'} |\n|---|---|---|---|\n{rows}\n\n## Sources\n{src}\n"
            + ("\n## Companies that did not hold\n" + "\n".join(f"- {x}" for x in f["tried"]) + "\n" if f.get("tried") else ""))
    (folder(slug) / "notes.md").write_text(text)


# ---------------------------------------------------------------- desk
DESK = """You are the desk editor. The picture is one finished frame of a looping flow chart reel (only the dashes move).
Check it against the verified figures below, as a reader who never saw them:
1 accuracy: the headline, the labels and the bottom line say only what the figures say, with the right period and basis
2 clarity: a first-time investor understands what ₹100 is, what each band is and what the point is
3 safety: no advice, no prediction, no hype, no cause the figures do not show
4 legibility: every word can be read; nothing is cut off, crowded or on top of something else
The labels, the bottom line and the source line are made by code from the filing. The look (colours, type, spacing) is fixed.
Reply with ONLY one JSON object: {"verdict": "PASS" or "FIX", "figures_wrong": [], "problems": ["…"],
"title": ["line 1", "line 2"] only if the headline must change, "why": "one sentence"}.
A new headline keeps the same ₹ figure and names the company. PASS when nothing would mislead or confuse a reader; do not ask
for matters of taste."""


def desk_ask(slug, messages):
    import studio_role
    reply = studio_role.call_role_server("cold-reader", json.dumps({"messages": messages}, ensure_ascii=False))
    if reply.get("error"):
        if reply.get("retry_at"):
            raise Wait(f"desk waiting: {reply['error']}", reply["retry_at"])
        raise RuntimeError(reply["error"])
    return reply


def seen(slug):
    """what the desk judged: the spec and the frame's pixels"""
    d = folder(slug)
    return hashlib.sha256((d / "flow.json").read_bytes()).hexdigest()[:16]


def desk(slug, f, b, ask=desk_ask):
    """one Sonnet look at the frame → the verdict dict, saved beside the frame it judged"""
    import json_mend
    import paid_calls
    import step_result as sr
    from PIL import Image
    d = folder(slug)
    pic = d / "stills/desk.jpg"
    Image.open(d / "stills/frame-0060.png").convert("RGB").save(pic, quality=88)
    figs = "\n".join(f"- {band_name(k, b)}: {money(v, b)} of ₹100 (₹{b['crore'][k]:,} crore)" + (f", a year ago {money(b['was'][k], b)}" if k in b["was"] else "")
                     for k, v in {**b["in"], **b["out"]}.items())
    messages = [{"text": f"{DESK}\n\nVERIFIED FIGURES · {f['name']} · {f['pack']['latest']} quarter · {f['pack']['basis']} · confirmed in the "
                         f"company's filing and on Screener\n{figs}", "images": [{"label": "The frame", "path": str(pic.relative_to(ROOT))}]}]
    reply, key, reused = paid_calls.ask(d, "desk", "claude-sonnet", messages, lambda: ask(slug, messages), [pic])
    data = json_mend.mend((reply.get("results") or [""])[0]) or {}
    ok = data.get("verdict") == "PASS" and not data.get("figures_wrong")
    readable = data.get("verdict") in ("PASS", "FIX")
    paid_calls.settle(d, [key], readable)
    calls = [] if reused else [sr.call("claude", "cold-reader", model="sonnet", **sr.measured(reply.get("usage")))]
    said = [str(x) for x in [*(data.get("figures_wrong") or []), *(data.get("problems") or [])]]
    record(slug, "desk", "done" if ok else "failed", calls, said, "" if ok else str(data.get("why") or "unreadable reply"))
    if not readable:
        raise Stop("desk failed: the reply could not be read")
    out = {"ok": ok, "spec": seen(slug), "verdict": data.get("verdict"), "problems": said, "why": data.get("why"), "title": data.get("title")}
    wj(d / "desk.json", out)
    return out


# ---------------------------------------------------------------- the run
def figures(slug, f):
    look = rj(folder(slug) / "flow.json").get("look") if rj(folder(slug) / "flow.json").get("by") == "flow-build" else choose_look(slug, fits_b(f))
    if one_off(f["filing"]["quarters"][f["pack"]["latest"]]):
        look = "B"                                 # operating profit comes before the one-off
    b = bands(f["pack"], f["filing"], look)
    return b, finding(b)


def build(slug, note=""):
    d = folder(slug)
    f = facts(slug, note)
    if not f:
        return 2, "no company's figures were confirmed by its filing: the planner runs the reel"
    if not (ROOT / "studio/jobs" / f"{slug}.json").is_file():
        jobs("start", slug, f"/flowviz {slug[5:15]}", "--pipeline", "reel")
    record(slug, "facts", "done")
    jobs("stage", slug, "facts", "--agent", "engine", "--progress", "1/4")
    b, point = figures(slug, f)
    verdict = rj(d / "desk.json")
    passed = verdict.get("ok") and (d / "flow.json").is_file() and verdict.get("spec") == seen(slug)
    if not passed:
        w = words(slug, f, b, point)
        name = short(f["name"])
        for again in (False, True):
            chart(slug, f, b, point, w)
            notes(slug, f, b, point)
            jobs("stage", slug, "chart", "--agent", "engine", "--progress", "2/4")
            verdict = desk(slug, f, b)
            if verdict["ok"]:
                break
            new = [str(x).strip() for x in verdict.get("title") or []] if isinstance(verdict.get("title"), list) else []
            width = 25 if b["look"] == "B" else 32
            match = next((c["match"] for c in rj(ROOT / "studio/flowviz/recall.json").get("companies", []) if c["symbol"] == f["symbol"]), [])
            new = fit(new, width)
            if new and title_problems(new, name, match, point, b, width):
                new = plain_title([name, *match], point, b, width)      # the desk judges the code's own line instead
            if again or not new or new == w["title"]:
                raise Stop("desk failed: " + ("; ".join(verdict["problems"]) or str(verdict["why"])))
            w = {**w, "title": new}
    jobs("stage", slug, "desk", "--agent", "desk-editor", "--progress", "3/4")
    audit, mp4 = d / "audit.txt", d / "out" / f"{slug}.mp4"
    stamp = rj(d / "render.json").get("spec")
    if not (stamp == seen(slug) and mp4.is_file() and audit.is_file() and audit.read_text().startswith("PASS")):
        audit.unlink(missing_ok=True)
        flowviz.render(d)
        if not audit.read_text().startswith("PASS"):
            record(slug, "render", "failed", error=audit.read_text().strip())
            raise Stop("render failed: " + audit.read_text().strip())
        wj(d / "render.json", {"spec": seen(slug)})
        record(slug, "render", "done")
    if not SLUG.fullmatch(slug).group(2):           # a test version never rests a company
        flowviz.topics(slug)
    jobs("done", slug)
    return 0, f"{slug} · flowviz · look {b['look']} · {f['name']} · audit PASS"


def request_note():
    """what the request asks for: its note; a test's note is a label, so a test names its company in `company`"""
    rid = os.environ.get("REQ", "")
    req = rj(ROOT / "studio/schedule/build" / f"{rid}.json") if rid else {}
    note = str(req.get("note") or "")[:400]
    return str(req.get("company") or "") if note.upper().startswith("TEST BUILD") else note


def handles(slug):
    import post_budget
    return bool(SLUG.fullmatch(slug or "")) and post_budget.phase_on(PHASE, slug)


def main(argv):
    if len(argv) != 2 or argv[0] != "run":
        print(__doc__)
        return 2
    slug = argv[1]
    if not handles(slug):
        print("not handled")
        return 2
    note = request_note()
    try:
        code, line = build(slug, note)
    except Stop as e:
        code, line = 1, str(e)
    except Wait as e:
        (Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "controller-waiting").write_text(str(e.until))
        code, line = 75, str(e)
    except SystemExit as e:                         # flowviz.py's own gates exit with their reason
        code, line = 1, f"render failed: {e.code}"
    except Exception as e:  # noqa: BLE001
        code, line = 1, f"flow_build stopped: {type(e).__name__} {str(e)[:200]}"
    # an unpublished test stops here, so a miss never buys a planner session; a live reel that stops goes to the planner, as before
    if code in (1, 2):
        code = 1 if SLUG.fullmatch(slug).group(2) else 2
    print(line)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
