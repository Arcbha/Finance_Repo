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
                    "pct": round((last / first - 1) * 100, 4), "currency": s.get("currency", j.get("currency", "INR"))}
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
        spec = man["shots"].get(typ)
        if not spec:
            raise CompileError(f"shot {i}: unknown type '{typ}'. Known: {', '.join(man['shots'])}. A new shot type is a Claude Code job — use PhotoHero and write a request to studio/requests.md.")
        props = fill_prices(s.get("props", {}), prices)
        for k in spec["props"]:
            if k not in props:
                raise CompileError(f"shot {i} {typ}: missing prop '{k}'")
        if "objectProp" in spec and (spec["objectProp"] in props or spec["objectProp"] in spec["props"]) and props.get(spec["objectProp"]) not in man["objects"]:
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

    tl = {"slug": sl.get("slug", reel.name), "duration": round(duration, 3), "voiceEnd": clock.voice_end, "timingsSource": timings.get("source"),
          "brand": json.loads((ENGINE / "brand.json").read_text()), "shots": shots, "captions": kept}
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
