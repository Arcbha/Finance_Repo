#!/usr/bin/env python3
"""engine/compile.py — shotlist.json + timings.json + captions.json + prices.json → build/timeline.json

    python engine/compile.py <slug|reel dir> [--final]

Reel folder (studio/reels/<slug>/): shotlist.json · timings.json (VO clock) · captions.json · prices.json · assets/
--final refuses estimated timings: every anchor is a spoken word, so a final render needs the real take.

Anchors (all on the cut timeline, after voiceCut):
  "word:<w>[#n][±s]"   start of the n-th <w> (default 1st) at/after the search floor
  "end:<w>[#n][±s]"    end of that word
  "words:a,b,c[±s]"    a list, matched in order
  "t:<s>" or a number  absolute time
The shot's "in" anchor searches from the previous shot's in-word; its other anchors search from its own in-word.
Props: any string "prices:<SYMBOL>" becomes {symbol, first, last, firstDate, lastDate, pct, currency}, computed from
prices.json and only if both sources (nse/home exchange + yahoo) agree within 0.1% on both window endpoints.
"figures:<KEY>" becomes prices.json figures[KEY] + computed change (%) and pts, only with two sources listed.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "engine"


class CompileError(Exception):
    pass


def E_arr(v):
    return [] if v is None else v if isinstance(v, list) else [v]


def norm(w):
    return re.sub(r"^[^\w]+|[^\w]+$", "", w.lower().replace("’", "'"))


def reel_dir(arg):
    p = Path(arg)
    if not p.exists():
        p = ROOT / "studio/reels" / arg
    if not (p / "shotlist.json").exists():
        raise CompileError(f"{p}/shotlist.json not found")
    return p.resolve()


class Clock:
    """Maps the raw take onto the cut timeline (voiceCut = [[rawStart, rawEnd], …] kept segments)."""

    def __init__(self, timings, cut):
        self.segs, off = [], 0.0
        for a, b in (cut or [[0, 1e9]]):
            self.segs.append((a, b, off - a))
            off += b - a
        self.words = []
        for w in timings["words"]:
            m = self.map(w["start"])
            if m is not None:
                self.words.append({"w": norm(w["text"]), "start": round(m, 3), "end": round(min(w["end"] + self._shift(w["start"]), self._seg_end(w["start"])), 3)})
        self.voice_end = max(x["end"] for x in self.words) if self.words else 0

    def _seg(self, t):
        return next((s for s in self.segs if s[0] <= t < s[1]), None)

    def _shift(self, t):
        return self._seg(t)[2]

    def _seg_end(self, t):
        s = self._seg(t)
        return s[1] + s[2]

    def map(self, t):
        s = self._seg(t)
        return None if s is None else t + s[2]

    def find(self, word, floor, n=1, field="start"):
        hits = [x for x in self.words if x["w"] == norm(word) and x["start"] >= floor - 1e-6]
        if len(hits) < n:
            raise CompileError(f"word '{word}'{'#' + str(n) if n > 1 else ''} not spoken after {floor:.2f}s on the cut timeline")
        return hits[n - 1][field], hits[n - 1]["start"]


ANCHOR = re.compile(r"^(word|end|words|t):(.+?)(?:#(\d+))?([+-]\d+(?:\.\d+)?)?$")


def resolve(spec, clock, floor):
    """→ (time or [times], word-start used as the next floor)"""
    if isinstance(spec, (int, float)):
        return float(spec), float(spec)
    if isinstance(spec, list):
        out, f = [], floor
        for s in spec:
            v, f = resolve(s, clock, f)
            out.append(v)
        return out, out and f
    m = ANCHOR.match(spec.strip())
    if not m:
        raise CompileError(f"bad anchor '{spec}'")
    kind, body, nth, off = m.group(1), m.group(2), int(m.group(3) or 1), float(m.group(4) or 0)
    if kind == "t":
        v = float(body) + off
        return round(v, 3), v
    if kind == "words":
        out, f = [], floor
        for w in body.split(","):
            v, f = clock.find(w, f)
            out.append(round(v + off, 3))
            f += 1e-3
        return out, out[0] - off
    v, start = clock.find(body, floor, nth, "end" if kind == "end" else "start")
    return round(v + off, 3), start


def load_prices(reel):
    p = reel / "prices.json"
    if not p.exists():
        return {}
    j = json.loads(p.read_text())
    checks = {(c["symbol"], c["date"]): c for c in j.get("checks", [])}
    out = {}
    for sym, s in j.get("series", {}).items():
        pts = s["points"]
        for pt in (pts[0], pts[-1]):
            c = checks.get((sym, pt["date"]))
            if not c:
                raise CompileError(f"prices: {sym} {pt['date']} has no two-source check")
            a, b = float(c["nse"]), float(c["yahoo"])
            if abs(a - b) / b > 0.001 or abs(pt["close"] - b) / b > 0.001:
                raise CompileError(f"prices: {sym} {pt['date']} sources disagree (nse {a}, yahoo {b}, plotted {pt['close']}) — the number doesn't ship")
        first, last = pts[0]["close"], pts[-1]["close"]
        out[sym] = {"symbol": s.get("display", sym), "first": first, "last": last, "firstDate": pts[0]["date"], "lastDate": pts[-1]["date"],
                    "pct": round((last / first - 1) * 100, 4), "currency": s.get("currency", j.get("currency", "INR")),
                    # every plotted close, so a chart shot draws prices.json instead of typing numbers (explainer charts, T47)
                    "points": [{"date": q["date"], "close": q["close"]} for q in pts]}
    return out


def load_figures(reel):
    """Non-price figures (revenue, profit, margin…): prices.json "figures": {KEY: {value, prev?, unit, currency?, basis?, sources[≥2]}}"""
    p = reel / "prices.json"
    figs = json.loads(p.read_text()).get("figures", {}) if p.exists() else {}
    out = {}
    for k, f in figs.items():
        if len(set(f.get("sources", []))) < 2:
            raise CompileError(f"figures:{k} needs two independent sources (has {len(set(f.get('sources', [])))}) — the number doesn't ship")
        r = dict(f)
        if f.get("prev") not in (None, 0):
            r["change"] = round((f["value"] / f["prev"] - 1) * 100, 4)
            r["pts"] = round(f["value"] - f["prev"], 4)
        out[k] = r
    return out


def fill_prices(v, prices):
    if isinstance(v, str) and v.startswith("figures:"):
        if v[8:] not in prices.get("__figures__", {}):
            raise CompileError(f"{v}: no such entry in prices.json figures")
        return prices["__figures__"][v[8:]]
    if isinstance(v, str) and v.startswith("prices:"):
        sym = v[7:]
        if sym not in prices:
            raise CompileError(f"{v}: no such series in prices.json")
        return prices[sym]
    if isinstance(v, list):
        return [fill_prices(x, prices) for x in v]
    if isinstance(v, dict):
        return {k: fill_prices(x, prices) for k, x in v.items()}
    return v


def image_size(path):
    from PIL import Image
    with Image.open(path) as im:
        return im.size


MOVES = {"punch": {"amt": 0.12, "dur": 0.9, "max": 0.35}, "whip": {"amt": 0.6, "dur": 0, "max": 1.2},
         "pull": {"amt": 0.18, "dur": 1.2, "max": 0.4}, "push": {"amt": 0.08, "dur": 2.0, "max": 0.2},
         "inset": {"amt": 0.24, "dur": 1.6, "max": 0.4}}
CAP_STYLES = ("serif", "karaoke", "wipe", "run", "chips")


def local_names(reel, kind):
    """Names a reel registers in its own studio/reels/<slug>/shots/*.js: E.object('x'…), E.capStyle('x'…), E.background('x'…)."""
    fn = {"object": "E.object", "caption": "E.capStyle", "background": "E.background"}[kind]
    out = []
    for f in sorted((reel / "shots").glob("*.js")) if (reel / "shots").exists() else []:
        out += re.findall(re.escape(fn) + r"\(\s*['\"]([\w-]+)['\"]", f.read_text())
    return out
def chunk_reveal(toks, max_words=3, min_gap=0.5):
    """Subtitle cadence (T12, editor 2026-10-22: word-by-word reveal "gives a nausea"): words land in sense groups,
    not one by one. A group starts at an emphasised word (the cue's one beat, on its own spoken time) and otherwise
    breaks at punctuation or after max_words; a lone word joins the group before it; groups closer than min_gap merge.
    Every word in a group takes the group's first time."""
    groups, cur = [], []
    for tk in toks:
        if tk["k"] and cur and not cur[-1]["k"]:
            groups.append(cur); cur = []
        if cur and tk["at"] - cur[0]["at"] > 0.9:           # a group never waits > 0.9 s of speech to reveal (long names)
            groups.append(cur); cur = []
        cur.append(tk)
        if re.search(r"[,.;:!?\u2014]$", tk["t"]) or (len(cur) >= max_words and not tk["k"]):
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    merged = []
    for g in groups:
        lone = len(g) == 1 and not g[0]["k"]
        if merged and not g[0]["k"] and ((lone and g[0]["at"] - merged[-1][0]["at"] < 1.0) or g[0]["at"] - merged[-1][0]["at"] < min_gap):
            merged[-1] += g
        else:
            merged.append(g)
    split = []                             # a group that runs > 1.4 s of speech breaks once, mid-way (a held line goes dead)
    for g in merged:
        span = g[-1]["at"] - g[0]["at"]
        j = next((i for i, tk in enumerate(g) if i and tk["at"] >= g[0]["at"] + span / 2), None) if span > 1.4 and len(g) >= 3 else None
        split += [g[:j], g[j:]] if j else [g]
    for g in split:
        for tk in g:
            tk["at"] = g[0]["at"]


def even_rhythm(kept, lo=3, hi=5):
    """Subtitle rhythm (T33, editor 2026-10-31: "sometimes 4 words come together, sometimes one"): shotlist
    captions.rhythm "even" re-cuts the whole subtitle stream into lines of lo–hi words (break at punctuation once a line
    has lo words, always at hi; a short tail joins the line before or splits it evenly), then reveals each line in groups
    of 2–3 words (4 → 2+2, 5 → 3+2); an emphasised word never stands alone. Groups land on their first word's spoken time."""
    words = [dict(w) for c in kept for w in c["words"]]
    if not words:
        return kept
    punct = lambda w: re.search(r"[,.;:!?\u2014]$", w["t"])
    clauses, cur = [], []
    for w in words:                                        # clauses first: a line never straddles a sentence break
        cur.append(w)
        if punct(w):
            clauses.append(cur); cur = []
    if cur:
        clauses.append(cur)
    # never end a line (or a reveal group) on a function word: "and India taxes the / gain…" reads machine-cut (critic
    # on us-stocks-3-risks); a boundary moves by one word to the nearest sense break
    FUNC = {"the", "a", "an", "to", "of", "in", "on", "at", "for", "with", "by", "from", "and", "but", "or", "so", "if",
            "may", "might", "can", "will", "would", "could", "should", "is", "are", "was", "were", "be", "been", "has", "have",
            "had", "do", "does", "your", "my", "our", "their", "its", "his", "her", "this", "that", "these", "those", "as",
            "than", "like", "when", "while", "into", "onto", "about", "per", "not", "no", "just", "every", "each"}
    fw = lambda w: re.sub(r"[^\w']", "", w["t"].lower()) in FUNC and not punct(w)
    pieces = []
    for cl in clauses:                                     # a long clause splits into even parts of ≤ hi words
        k = -(-len(cl) // hi)
        q, r = divmod(len(cl), k)
        cuts, i = [], 0
        for j in range(k - 1):
            i += q + (1 if j < r else 0)
            best = next((c for c in (i, i + 1, i - 1, i + 2, i - 2)
                         if (cuts[-1] if cuts else 0) + 2 <= c <= len(cl) - 2 and c - (cuts[-1] if cuts else 0) <= hi
                         and not fw(cl[c - 1])), i)
            cuts.append(best); i = best
        prev = 0
        for c in cuts + [len(cl)]:
            pieces.append(cl[prev:c]); prev = c
    lines = []
    for pc in pieces:                                      # short pieces join a neighbour while the line stays ≤ hi
        if lines and (len(pc) < lo or len(lines[-1]) < lo) and len(lines[-1]) + len(pc) <= hi:
            lines[-1] = lines[-1] + pc
        else:
            lines.append(pc)
    out = []
    for i, ln in enumerate(lines):
        n = len(ln)
        cut = next((j + 1 for j, w in enumerate(ln[:-1]) if punct(w) and 2 <= j + 1 <= 3 and 2 <= n - j - 1 <= 3), None)
        if not cut and n in (4, 5):                        # reveal groups also avoid ending on a function word
            cut = next((c for c in ((3, 2) if n == 5 else (2,)) + ((2, 3) if n == 5 else ()) if not fw(ln[c - 1])), None)
        sizes = [n] if n <= 3 else [cut, n - cut] if cut else [2, 2] if n == 4 else [3, 2] if n == 5 else [3] * (n // 3) + ([n % 3] if n % 3 else [])
        k = 0
        for sz in sizes:
            g = ln[k:k + sz]; k += sz
            for w in g:
                w["at"] = g[0]["at"]
        ln[-1]["sp"] = False
        mark = lambda w: f"*{'' if w['k'] == 'a' else w['k']}{w['t']}*" if w["k"] else w["t"]
        out.append({"in": kept[0]["in"] if i == 0 else round(ln[0]["at"], 3), "text": " ".join(mark(w) for w in ln), "words": ln})
    for a, b in zip(out, out[1:]):
        a["out"] = b["in"]
    out[-1]["out"] = kept[-1]["out"]
    return out


EMPH = re.compile(r"\*([\^_]?)([^*]+)\*")


def cue_words(c, clock):
    """Display tokens of a caption cue → [{t, at, k, sp}]: each token lands on a spoken word inside the cue
    (exact match first, otherwise proportionally — an alias like ₹30,213 Cr spans several spoken words). k = emphasis flag."""
    toks, end = [], -1
    for m in re.finditer(r"\*[\^_]?[^*]+\*|[^*\s]+", c["text"]):
        e = EMPH.fullmatch(m.group(0))
        if toks and m.start() == end and not e:      # punctuation glued to an emphasis ("*₹30,213 Cr*.")
            toks[-1]["t"] += m.group(0)
            end = m.end()
            continue
        end = m.end()
        parts = (e.group(2) if e else m.group(0)).split()
        flag = (e.group(1) or "a") if e else ""
        for p in parts:
            toks.append({"t": p, "k": flag, "sp": True})
    if toks:
        toks[-1]["sp"] = False
    spoken = [w for w in clock.words if c["in"] - 0.05 <= w["start"] < c["out"] - 0.02]
    n, ns, j = len(toks), len(spoken), 0
    for i, tk in enumerate(toks):
        hit = next((k for k in range(j, ns) if spoken[k]["w"] == norm(tk["t"])), None)
        if hit is None:
            hit = min(ns - 1, max(j, round(i * ns / n))) if ns else None
        tk["at"] = spoken[hit]["start"] if hit is not None else round(c["in"] + i * 0.18, 3)
        j = hit + 1 if hit is not None else j
    for a, b in zip(toks, toks[1:]):          # never backwards
        b["at"] = max(b["at"], a["at"])
    return toks


LOCAL = re.compile(r"^//\s*@shot\s+(\{.*\})\s*$", re.M)


def local_shot(reel, typ):
    """A shot written for this reel: studio/reels/<slug>/shots/<Type>.js with a `// @shot {"props": [...], "anchors": [...]}` header."""
    if not re.fullmatch(r"[A-Z][A-Za-z0-9]{2,40}", typ or ""):
        return None
    f = reel / "shots" / f"{typ}.js"
    if not f.exists():
        return None
    src = f.read_text()
    m = LOCAL.search(src)
    if not m:
        raise CompileError(f"{f.relative_to(ROOT)}: missing the `// @shot {{\"props\": [...], \"anchors\": [...]}}` header")
    spec = json.loads(m.group(1))
    if f"E.shot('{typ}'" not in src and f'E.shot("{typ}"' not in src:
        raise CompileError(f"{f.relative_to(ROOT)}: must register E.shot('{typ}', ctx => …)")
    for bad in ("Math.random", "Date.now", "performance.now", "requestAnimationFrame", "setTimeout", "setInterval", "@keyframes", "transition:", "animation:", "fetch(", "XMLHttpRequest"):
        if bad in src:
            raise CompileError(f"{f.relative_to(ROOT)}: '{bad}' is not allowed — every frame must be a pure function of t")
    # engine libraries (engine/runtime/libs.js): GSAP only through paused timelines (E.gsapTL + E.seek), Lottie only at a frame
    m = re.search(r"\bgsap\.(to|from|fromTo|delayedCall|ticker)\b|\.play\(|autoplay\s*:\s*true|new\s+THREE\.Clock|THREE\.Clock\(|getDelta\(", src)
    if m:
        raise CompileError(f"{f.relative_to(ROOT)}: '{m.group(0)}' runs on the wall clock — use E.gsapTL()+E.seek(tl, t), E.lottie(...).at(s), and move three.js objects from t")
    return {"props": spec.get("props", []), "anchors": spec.get("anchors", ["in"]), "local": True}


LIBS = ("three", "gsap", "lottie")   # engine/runtime/vendor — opt-in per reel with shotlist.libs
BROLL = {"stack": (2, 5), "collage": (2, 4), "cameo": (1, 1), "full": (1, 4)}


def compile_broll(reel, items, clock):
    out = []
    for j, b in enumerate(items):
        kind = b.get("kind")
        if kind not in BROLL:
            raise CompileError(f"broll {j}: kind '{kind}' — use {', '.join(BROLL)}")
        imgs = b.get("images", [])
        lo, hi = BROLL[kind]
        if not (lo <= len(imgs) <= hi):
            raise CompileError(f"broll {j} {kind}: {lo}–{hi} images, got {len(imgs)}")
        for im in imgs:
            if not (reel / im).exists():
                raise CompileError(f"broll {j}: {im} not found — fetch it with engine/assets.py (real photos only, never a placeholder)")
        at, _ = resolve(b["at"], clock, 0.0)
        at = at if isinstance(at, list) else [at]
        if kind != "cameo" and len(at) not in (1, len(imgs)):
            raise CompileError(f"broll {j} {kind}: give one anchor, or one per image ({len(imgs)})")
        if len(at) == 1 and len(imgs) > 1:
            at = [round(at[0] + k * 0.22, 3) for k in range(len(imgs))]
        end, _ = resolve(b["out"], clock, 0.0) if "out" in b else (at[-1] + 1.2, 0)
        if end - at[0] > 4.5:
            raise CompileError(f"broll {j}: {end - at[0]:.1f}s on screen — a cutaway is ≤ 4.5s; the A-roll carries the story")
        item = {"kind": kind, "at": at, "out": round(end, 3), "images": imgs, "tone": b.get("tone", "duo")}
        for k in ("name", "role", "side", "y", "names", "focus", "soft"):
            if k in b:
                item[k] = b[k]
        for k in ("inEase", "outEase"):                  # full-frame fades on a learned curve (studio/TRANSITIONS.md)
            if k in b:
                if kind != "full" or not (isinstance(b[k], list) and len(b[k]) == 4 and all(isinstance(v, (int, float)) for v in b[k]) and 0 <= b[k][0] <= 1 and 0 <= b[k][2] <= 1):
                    raise CompileError(f"broll {j}: {k} is for kind full, as [x1, y1, x2, y2] with x1, x2 in 0–1")
                item[k] = b[k]
        for k in ("inDur", "outDur"):
            if k in b:
                if kind != "full" or not 0.1 <= float(b[k]) <= 0.45:
                    raise CompileError(f"broll {j}: {k} is for kind full, 0.1–0.45 s")
                item[k] = float(b[k])
        if kind == "cameo" and not b.get("name"):
            raise CompileError(f"broll {j} cameo: name the person (name + role tag)")
        out.append(item)
    return out


def compile_reel(arg, final=False):
    reel = reel_dir(arg)
    sl = json.loads((reel / "shotlist.json").read_text())
    timings = json.loads((reel / "timings.json").read_text())
    if final and timings.get("source") == "estimate":
        raise CompileError("timings.json is an ESTIMATE — final renders need the real VO take (every anchor is a spoken word)")
    man = json.loads((ENGINE / "shots.json").read_text())
    clock = Clock(timings, sl.get("voiceCut"))
    prices = load_prices(reel)
    prices["__figures__"] = load_figures(reel)
    shots, floor = [], 0.0
    for i, s in enumerate(sl["shots"]):
        typ = s.get("type")
        spec = man["shots"].get(typ) or local_shot(reel, typ)
        if not spec:
            raise CompileError(f"shot {i}: unknown type '{typ}'. Known: {', '.join(man['shots'])}, or write studio/reels/<slug>/shots/{typ}.js (engine/MOTION-KIT.md).")
        props = fill_prices(s.get("props", {}), prices)
        for k in spec["props"]:
            if k not in props:
                raise CompileError(f"shot {i} {typ}: missing prop '{k}'")
        if "objectProp" in spec and (spec["objectProp"] in props or spec["objectProp"] in spec["props"]) and props.get(spec["objectProp"]) not in man["objects"] + local_names(reel, "object"):
            raise CompileError(f"shot {i} {typ}: object '{props.get(spec['objectProp'])}' not in the object library {man['objects']} — use PhotoHero + a request")
        anc = s.get("anchors", {})
        for k in spec["anchors"]:
            if k not in anc:
                raise CompileError(f"shot {i} {typ}: missing anchor '{k}'")
        at = {}
        at["in"], own = resolve(anc["in"], clock, floor)
        for k, v in anc.items():
            if k != "in":
                at[k], _ = resolve(v, clock, own)
        floor = own
        if typ == "HeadlineProof":
            props["imageW"], props["imageH"] = image_size(reel / props["image"])
            if sl.get("camera") == "v2":       # a dark article crop needs a light highlight (multiply on black is invisible)
                from PIL import Image as _Im, ImageStat as _St
                props["dark"] = _St.Stat(_Im.open(reel / props["image"]).convert("L")).mean[0] < 110
        if typ == "PhotoHero":
            img = reel / props["image"]
            if not img.exists():
                raise CompileError(f"shot {i} PhotoHero: {props['image']} not found — run engine/assets.py")
            props["imageW"], props["imageH"] = image_size(img)
            cut = img.with_name(img.name.replace("-launch.png", "-cutout.png"))
            if img.name.endswith("-launch.png") and cut.exists():   # sheen clipped to the subject inside the padded launch image
                cw, ch = image_size(cut)
                pad = (props["imageW"] - cw) // 2
                props["mask"], props["maskBox"] = str(cut.relative_to(reel)), [pad, pad, cw, ch]
            src = reel / "assets/sources.json"
            if src.exists() and "tone" not in props:
                orig = next((a for a in json.loads(src.read_text())["assets"] if a["file"] in (img.name, img.name.replace(".png", ".svg"))), {})
                if orig.get("tone"):
                    props["tone"] = orig["tone"]
            if "frame" not in props:
                props["frame"] = "logo" if img.name.startswith("logo-") else "cutout" if img.name.endswith("-launch.png") else "card"
        if typ == "SplitFigure":
            if not (2 <= int(props["chips"]) <= 6):
                raise CompileError(f"shot {i} SplitFigure: chips must be 2–6, got {props['chips']}")
            if props.get("exact") and abs(props["part"]["value"] * props["chips"] - props["total"]["value"]) > 0.01 * abs(props["total"]["value"]):
                raise CompileError(f"shot {i} SplitFigure: {props['chips']} × {props['part']['value']} ≠ {props['total']['value']} (exact: true)")
        if typ == "FieldFigure":
            vs = at["values"] if isinstance(at["values"], list) else [at["values"]]
            if not (1 <= len(props["steps"]) <= 3 and len(vs) == len(props["steps"])):
                raise CompileError(f"shot {i} FieldFigure: 1–3 steps, one values anchor per step")
        if typ == "NumberStack" and not (len(props["rows"]) == len(at["values"] if isinstance(at["values"], list) else [at["values"]]) == len(at["valuesEnd"] if isinstance(at["valuesEnd"], list) else [at["valuesEnd"]])):
            raise CompileError(f"shot {i} NumberStack: rows, values and valuesEnd need one entry each per row ({len(props['rows'])} rows)")
        if typ == "NumberStack" and not (2 <= len(props["rows"]) <= 3):
            raise CompileError(f"shot {i} NumberStack: 2–3 rows, got {len(props['rows'])}")
        shots.append({"type": typ, "in": s.get("in"), "props": props, "at": at})
    for a, b in zip(shots, shots[1:]):
        if b["at"]["in"] < a["at"]["in"]:
            raise CompileError(f"{b['type']} starts at {b['at']['in']}s, before {a['type']} ({a['at']['in']}s)")

    end = next((s for s in shots if s["type"] == "EndBrand"), None)
    duration = sl.get("duration") or (end["at"]["in"] + 1.7 if end else clock.voice_end + 1.2)
    if duration > clock.voice_end + 1.8 + 1e-6:
        raise CompileError(f"length {duration}s exceeds voice end {clock.voice_end}s + 1.8s")

    # captions: cues whose start survives the cut; each runs to the next kept cue (the last to the end card + 0.4s)
    caps = json.loads((reel / "captions.json").read_text()) if (reel / "captions.json").exists() else []
    kept = [{"in": round(clock.map(c["in"]), 3), "text": c["text"]} for c in caps if clock.map(c["in"]) is not None]
    for a, b in zip(kept, kept[1:]):
        a["out"] = b["in"]
    if kept:
        kept[-1]["out"] = round(end["at"]["in"] + 0.4 if end else clock.voice_end + 0.3, 3)

    if sl.get("background") and sl["background"] not in local_names(reel, "background") + ["none"]:
        raise CompileError(f"background '{sl['background']}' — register it with E.background('{sl['background']}', …) in a reel shots/*.js file")
    # theme (engine/themes.json) — every colour the shots draw comes from it
    themes = json.loads((ENGINE / "themes.json").read_text())
    tname = sl.get("theme", "launch")
    if tname not in themes or tname.startswith("_"):
        raise CompileError(f"theme '{tname}' unknown. Known: {', '.join(k for k in themes if not k.startswith('_'))}")
    theme = {"name": tname, **themes[tname]}

    # subtitle play: every cue gets its display words timed to the spoken words inside it
    cap = sl.get("captions", {}) if isinstance(sl.get("captions"), dict) else {}
    style = cap.get("style", "plain")
    if style not in ("plain", "play"):
        raise CompileError(f"captions.style '{style}' — use plain or play")
    camv2 = sl.get("camera") == "v2"
    for c in kept:
        c["words"] = cue_words(c, clock)
    # T33 (Firm after us-stocks-3-risks v2): even rhythm is the default under camera v2; "rhythm": "chunk" opts out
    rhythm = cap.get("rhythm") or ("even" if camv2 else None)
    for c in kept:
        if (camv2 or cap.get("reveal") == "chunk") and rhythm != "even":
            chunk_reveal(c["words"])
    if rhythm == "even":
        kept = even_rhythm(kept)
    # cue styles: captions.cues {"<cue index>": style} wins, else captions.rotation cycles, else serif
    rot = cap.get("rotation") or ["serif"]
    for k, c in enumerate(kept):
        c["style"] = (cap.get("cues") or {}).get(str(k)) or rot[k % len(rot)]
        if c["style"] not in CAP_STYLES + tuple(local_names(reel, "caption")):
            raise CompileError(f"caption {k}: style '{c['style']}' — use {', '.join(CAP_STYLES)}")

    # ghost words: one huge word behind the scenes while its cue runs (max 3 per reel — they are accents, not wallpaper)
    ghosts = []
    for g in cap.get("ghosts", []):
        g = {"word": g} if isinstance(g, str) else dict(g)
        c = next((c for c in kept if any(norm(w["t"]) == norm(g["word"]) for w in c["words"])), None)
        if not c:
            raise CompileError(f"ghost word '{g['word']}' is not in any caption")
        w = next(w for w in c["words"] if norm(w["t"]) == norm(g["word"]))
        ghosts.append({"word": g.get("text", g["word"]).strip(".,!?").upper() if g.get("upper") else g.get("text", g["word"]).strip(".,!?"),
                       "in": w["at"], "out": c["out"], "band": bool(g.get("band")), **({"y": g["y"]} if "y" in g else {})})
    if len(ghosts) > 3:
        raise CompileError(f"{len(ghosts)} ghost words — max 3")

    # stage camera moves (punch / whip / pull / push) anchored on spoken words
    moves = []
    for j, m in enumerate(sl.get("moves", [])):
        if m.get("kind") not in MOVES:
            raise CompileError(f"move {j}: kind '{m.get('kind')}' — use {', '.join(MOVES)}")
        at, _ = resolve(m["at"], clock, 0.0)
        d = MOVES[m["kind"]]
        mv = {"kind": m["kind"], "at": at, "amt": float(m.get("amt", d["amt"])), "dur": float(m.get("dur", d["dur"]))}
        if not (0.02 <= mv["amt"] <= d["max"]):
            raise CompileError(f"move {j} {m['kind']}: amt {mv['amt']} outside 0.02–{d['max']}")
        for k in ("x", "y", "rot"):
            if k in m:
                mv[k] = m[k]
        moves.append(mv)
    if len(moves) > 8:
        raise CompileError(f"{len(moves)} camera moves — max 8 (a move on every line is noise)")
    cuts = sorted(x["at"]["in"] for x in shots)
    if camv2:
        # camera grammar v2 (studio/CAMERA.md): an accent is an event — ≤ 4 per reel, ≥ 5 s apart; a push or punch
        # never eases back out inside its shot: it holds and resets under the next shot change (the cut hides it)
        acc = sorted(m["at"] for m in moves if m["kind"] in ("punch", "pull", "whip"))
        if len(acc) > 4:
            raise CompileError(f"camera v2: {len(acc)} accent moves (punch/pull/whip) — max 4")
        close = [(a, b) for a, b in zip(acc, acc[1:]) if b - a < 5.0]
        if close:
            raise CompileError(f"camera v2: accents at {close[0][0]:.2f}s and {close[0][1]:.2f}s are < 5 s apart")
        for m in moves:
            if m["kind"] in ("punch", "push"):
                m["rel"] = next((c for c in cuts if c > m["at"] + 0.3), duration)
            if m["kind"] == "pull":      # a reveal: the shot arrives tight under its cut, holds, then pulls out — one way
                # the pull belongs to the shot it opens when a cut is near (varmora: a pull 0.26 s before the cut was
                # held tight across the whole previous shot and pushed it out of the safe zone)
                near = [c for c in cuts if -0.3 <= c - m["at"] <= 0.6]
                m["from"] = near[0] if near else max([c for c in cuts if c <= m["at"] - 0.3] or [0.0])
                m["at"] = max(m["at"], m["from"] + 0.3)
            if m["kind"] == "whip" and not any(abs(m["at"] - c) <= 0.45 for c in cuts):
                raise CompileError(f"camera v2: whip at {m['at']:.2f}s is not on a shot change (±0.45 s) — a whip is a transition")
    # captions.camera "phrase": the stage re-frames on every new caption cue (the reference's phrase cut) — a held zoom
    # level that alternates tight / wide and leans toward the side the cue sits on; never inside a move's own span
    if cap.get("camera") == "phrase" and camv2:
        # v2 ratchet: within a shot every new phrase creeps one level further IN (slow eased dolly step, no side lean);
        # the level resets to 0 only under a shot change. One direction per shot — never in-out-in-out.
        levels = sorted(set(cap.get("levels", [0.0, 0.015, 0.03, 0.045])))   # a ratchet only ever creeps in
        busy = [(m["at"] - 0.3, m.get("rel", m["at"] + max(m["dur"], 0.5)) + 0.3) for m in moves]
        last, k_in_shot, shot_of = -9, 0, None
        for c in kept:
            sh = max([x for x in cuts if x <= c["in"] + 0.05] or [0])
            if sh != shot_of:
                if shot_of is not None:
                    moves.append({"kind": "step", "at": sh, "amt": 0, "lvl": 0, "dur": 0, "ease": 0.45})
                shot_of, k_in_shot = sh, 0
                continue
            if c["in"] - last < 1.2 or any(a <= c["in"] <= b for a, b in busy):
                continue
            k_in_shot += 1
            lv = levels[min(k_in_shot, len(levels) - 1)]
            moves.append({"kind": "step", "at": c["in"], "amt": lv, "lvl": lv, "dur": 0, "ease": 0.7, "x": 478, "y": 900})
            last = c["in"]
        moves.sort(key=lambda m: m["at"])
    elif cap.get("camera") == "phrase":
        levels, busy = cap.get("levels", [0.0, 0.1, 0.03, 0.13]), [(m["at"] - 0.3, m["at"] + max(m["dur"], 0.5) + 0.3) for m in moves]
        last = -9
        for k, c in enumerate(kept):
            if c["in"] - last < 0.9 or any(a <= c["in"] <= b for a, b in busy):
                continue
            moves.append({"kind": "step", "at": c["in"], "amt": levels[k % len(levels)], "lvl": levels[k % len(levels)], "dur": 0,
                          "x": 478 + (24 if k % 2 else -24), "y": 900})
            last = c["in"]

    libs, preload = sl.get("libs", []), sl.get("preload", {})
    bad = [x for x in libs if x not in LIBS]
    if bad:
        raise CompileError(f"shotlist.libs: unknown {bad} — engine libraries are {', '.join(LIBS)} (engine/MOTION-KIT.md § Libraries)")
    for k, p in preload.items():
        if not re.fullmatch(r"[\w-]+", k) or not (reel / p).is_file():
            raise CompileError(f"shotlist.preload {k!r}: {p} not found under the reel folder (paths are relative to studio/reels/<slug>/)")
    tl = {"slug": sl.get("slug", reel.name), "duration": round(duration, 3), "voiceEnd": clock.voice_end, "timingsSource": timings.get("source"),
          "brand": json.loads((ENGINE / "brand.json").read_text()), "theme": theme, "captionStyle": style, "figureKeys": bool(cap.get("figureKeys")), "ghosts": ghosts, "moves": moves,
          "broll": compile_broll(reel, sl.get("broll", []), clock),
          "localShots": sorted({s["type"] for s in shots if s["type"] not in man["shots"]}),
          "localFiles": sorted(f.stem for f in (reel / "shots").glob("*.js")) if (reel / "shots").exists() else [],
          "libs": libs, "preload": preload,
          "background": sl.get("background"), "novelty": sl.get("novelty", []), "signature": sl.get("signature"), "camera": "v2" if camv2 else None, "shots": shots, "captions": kept}
    (reel / "build").mkdir(exist_ok=True)
    (reel / "build/timeline.json").write_text(json.dumps(tl, indent=1, ensure_ascii=False) + "\n")
    return reel, tl


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        print(__doc__)
        sys.exit(2)
    try:
        reel, tl = compile_reel(a[0], "--final" in sys.argv)
    except CompileError as e:
        print(f"✗ {e}", file=sys.stderr)
        sys.exit(1)
    print(f"✓ {reel.relative_to(ROOT)}/build/timeline.json · {len(tl['shots'])} shots · {tl['duration']}s · voice ends {tl['voiceEnd']}s · {len(tl['captions'])} captions")


if __name__ == "__main__":
    main()
