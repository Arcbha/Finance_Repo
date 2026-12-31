#!/usr/bin/env python3
"""engine/compose.py <slug> [--slides 2-8] [--no-render] [--audit] — the engine builds every slide page from carousel.json.

Why (2026-12-17, editor: "fix this once and for all … earlier it was .20 usd"): on 2026-12-16 every worker wrote its own ~200-line
build/make_pages.py for the post (the two of that day were ~90 % the same code) and then hand-fixed it gate by gate: five fix
stages took 1,606 calls and $2.53 of the day's Flash. This file is that page builder, once, in the engine, built so the
mechanical gates pass by construction:
  · header band 0–124 px is the wordmark's alone: every picture and word starts at 124 px (gate "Header band", "Header contrast")
  · words always sit on a solid ground of the slide's palette, never on the picture (gates "Text on clear ground", "Picture sandwich")
  · inks are picked from the colorist's color.json only, the highest-contrast approved ink for the ground (iron gate; "Text contrast")
  · grammar.css sizes and gaps for every block (gates "Spacing", "Type ladder", "Body block", "Headline + dek")
  · no letter-spacing, no uppercase transform (gate "Type case"); the slide-3 follow line in the bottom quarter, tag size, in the
    approved accent that reads ≥ 3:1 on its ground (gates "Follow accent", "Follow visible", "Follow on slide 3")
  · the end card carries the editor's logo from engine/brand.json (gate "Brand logo")
Workers now write carousel.json fields (heading, dek, block items, picture, layout, follow lines) and the Seedream art; this
writes build/slides.html (sections #s<n>, as engine/spacing.py reads) and build/slide-<n>.png, and points each slide's `src` at it.

A slide the engine should not compose (a bespoke WILD slide): put its own section in build/custom-<n>.html (one
<section class="g page" id="s<n>" …>…</section>) — it is used verbatim — or set "compose": false on the slide.
Layouts rotate (engine/carousel.py LAYOUTS); each maps to one of eight distinct compositions below, so neighbours still differ.
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W, H, BAND, FOOT = 1080, 1350, 124, 94

# layout → composition (picture zone / text zone). Eight distinct arrangements so a rotating `layout` still reads different.
COMPOSITION = {
    "stack-bottom": "top", "split-horizontal": "top", "quote-portrait": "top", "cards-grid": "top", "frame-in-frame": "top",
    "timeline-rail": "top", "annotated-object": "top", "map-callouts": "top",
    "stack-top-left": "bottom", "diagonal": "bottom",
    "split-vertical": "right", "magazine-columns": "right",
    "inset-zoom": "left",
    "full-bleed-caption": "full", "corner-stack": "full",
    "statement": "statement",
    "numeral-bleed": "numeral",
    "centered-poster": "poster",
}
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def contrast(a, b):
    def lum(c):
        r = [v / 255 for v in rgb(c)]
        r = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in r]
        return 0.2126 * r[0] + 0.7152 * r[1] + 0.0722 * r[2]
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def approved(color):
    """every hex the colorist wrote into color.json (the iron gate's list) + pure black / white (neutrals are free)"""
    out = []
    def walk(x):
        if isinstance(x, str):
            out.extend(m.upper() for m in HEX.findall(x))
        elif isinstance(x, dict):
            for k, v in x.items():
                if k not in ("avoid", "seeds", "signals"):
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(color)
    return list(dict.fromkeys(out + ["#000000", "#FFFFFF"]))


def first(*xs):
    for x in xs:
        if isinstance(x, list):
            x = x[0] if x else None
        if isinstance(x, str) and HEX.fullmatch(x.strip()):
            return x.strip().upper()
    return None


def delta_e(a, b):
    """ΔE76 in CIE L*a*b* (D65), the measure the audit's "Follow accent" uses"""
    def lab(c):
        v = [x / 255 for x in rgb(c)]
        v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
        X, Y, Z = ((.4124 * v[0] + .3576 * v[1] + .1805 * v[2]) / .95047, .2126 * v[0] + .7152 * v[1] + .0722 * v[2],
                   (.0193 * v[0] + .1192 * v[1] + .9505 * v[2]) / 1.08883)
        f = lambda t: t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116     # noqa: E731
        return 116 * f(Y) - 16, 500 * (f(X) - f(Y)), 200 * (f(Y) - f(Z))
    return sum((p - q) ** 2 for p, q in zip(lab(a), lab(b))) ** .5


def ink_for(ground, prefer, pool, need):
    """the preferred approved ink if it reads at `need`:1 on the ground, else the approved ink that reads best"""
    for c in prefer:
        if c and contrast(c, ground) >= need:
            return c
    return max(pool, key=lambda c: contrast(c, ground))


def tokens(color, s, n):
    """the slide's colours, all from color.json (iron gate): ground, ink, soft ink, accent, follow accent, hairline"""
    pool = approved(color)
    plan = ((color.get("slides") or {}).get(str(n)) or {})
    if isinstance(plan.get("palette"), dict):   # the colorist's slides plan as {"palette": {ground, accent}} (test 7 of
        plan = {**plan, **plan["palette"]}      # premarket-2026-12-22: "Colour plan followed" — the plan's accent was never read)
    pal = s.get("palette") or {}
    ground = first(pal.get("ground"), plan.get("ground"), color.get("base"), color.get("ground")) or "#FFFFFF"
    ink = ink_for(ground, [first(plan.get("type")), first(color.get("type"))], pool, 4.5)
    soft = ink_for(ground, [first(plan.get("type_soft")), first(color.get("type_soft")) if not plan.get("type") else None, ink], pool, 4.5)
    accent_pref = [first(pal.get("accent")), first(plan.get("accent")), first(color.get("accent_text")), first(color.get("accent")),
                   first(color.get("counter"))]
    accent = ink_for(ground, accent_pref, pool, 3.0)           # large figures, bullets: ≥ 3:1
    # the follow footer: a coloured accent that reads (≥ 4.5:1) AND looks like another colour than the slide's text — the audit's
    # "Follow accent" wants ΔE76 ≥ 25 from the body text, whose median includes accent-coloured row values (test 6 of
    # premarket-2026-12-22: the follow line took the rows' green, ΔE 19)
    fpref = [c for c in accent_pref + [first(color.get("counter_hi")), first(color.get("accent_hi"))] if c]
    fpool = [c for c in pool if c not in ("#000000", "#FFFFFF")] or pool
    apart = [c for c in dict.fromkeys(fpref + fpool) if contrast(c, ground) >= 4.5 and min(delta_e(c, ink), delta_e(c, soft), delta_e(c, accent)) >= 25]
    follow = apart[0] if apart else ink_for(ground, fpref, fpool, 4.5)
    r, g, b = rgb(ink)
    return {"ground": ground, "ink": ink, "soft": soft, "accent": accent, "follow": follow, "rule": f"rgba({r},{g},{b},0.18)",
            "gain": first(color.get("gain")), "loss": first(color.get("loss"))}


def mk(text, T=None):
    """*accent* → bold; *^gain* / *_loss* → the colorist's gain / loss when they read on the ground, else bold"""
    t = html.escape("" if text is None else str(text))      # a row with no change printed "None" on four slides (test 20, E-154)
    up = f' style="color:{T["gain"]}"' if T and T.get("gain") and contrast(T["gain"], T["ground"]) >= 4.5 else ""
    dn = f' style="color:{T["loss"]}"' if T and T.get("loss") and contrast(T["loss"], T["ground"]) >= 4.5 else ""
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*_([^*]+?)_?\*", lambda m: f"<b{dn}>{m.group(1)}</b>", t)
    t = re.sub(r"\*\^([^*]+?)\^?\*", lambda m: f"<b{up}>{m.group(1)}</b>", t)
    t = re.sub(r"\*([^*]+)\*", r"<b>\1</b>", t)
    return t.replace("*", "")


def block(s, T):
    b = s.get("block")
    if b == "rows":
        return '<div class="g-body g-rows">' + "".join(
            f'<div><span>{mk(r.get("name", ""), T)}</span><span class="v">{mk(r.get("value", ""), T)}</span>'
            f'<span class="c">{mk(r.get("change", ""), T)}</span></div>' for r in s.get("rows") or []) + "</div>"
    if b == "numbered":
        out = []
        for it in s.get("items") or []:
            if isinstance(it, dict):
                v = f'<span class="f">{mk(it.get("value", ""), T)}</span>' if it.get("value") else ""
                out.append(f'<div><div>{v}<p>{mk(it.get("text", ""), T)}</p></div></div>')
            else:
                out.append(f'<div><div><p>{mk(it, T)}</p></div></div>')
        return '<div class="g-body g-num">' + "".join(out) + "</div>"
    if b == "bullets":
        return '<div class="g-body g-bul">' + "".join(f"<p>{mk(x, T)}</p>" for x in s.get("bullets") or []) + "</div>"
    if b == "para":
        body = [x for x in (s.get("copy") or []) if x not in (s.get("heading"), s.get("dek"))]
        return ('<div class="g-body g-para"><p>' + " ".join(mk(x, T) for x in body) + "</p></div>") if body else ""
    return ""


PARA_BOX, PARA_PX = 880, 30                    # .g-para in engine/runtime/grammar.css


def text_px(text, size, weight, spacing=0):
    """how wide a line of Inter is, in the slide's own font; 0 when no font can be read here. spacing: CSS letter-spacing in em"""
    try:
        from PIL import ImageFont
        font = ImageFont.truetype(str(ROOT / "engine/runtime/fonts/Inter-Variable.woff2"), size)
        font.set_variation_by_axes([weight])
    except (ImportError, OSError, NotImplementedError):
        return 0
    return font.getlength(text) + spacing * size * len(text)


def para_lines(text):
    """the lines a composed paragraph takes, measured in the slide's own font. 176 characters took four lines where 186 can fit in three
    (premarket-2026-12-18-v2 slide 6, E-188): counting letters is no measure"""
    text = str(text).replace("*", "")
    wide = lambda x: text_px(x, PARA_PX, 400) or len(x) * PARA_BOX / 60  # noqa: E731 — no font reader here: about 62 characters a line
    lines, cur = 1, ""
    for word in text.split():
        if cur and wide(f"{cur} {word}") > PARA_BOX:
            lines, cur = lines + 1, word
        else:
            cur = f"{cur} {word}".strip()
    return lines


def text_zone(s, T, narrow=False, center=False):
    h = s.get("heading") or s.get("line") or ""
    cls = "g-title" + (" n" if narrow else " m" if len(h) > 34 else "")
    out = [f'<h1 class="{cls}">{mk(h, T)}</h1>'] if h else []
    dek = s.get("dek") if s.get("type") != "end" else s.get("cta")
    if dek:
        out.append(f'<p class="g-dek">{mk(dek, T)}</p>')
    hero = s.get("hero") if isinstance(s.get("hero"), str) else (s.get("hero") or {}).get("value") if isinstance(s.get("hero"), dict) else None
    if hero:
        out.append(f'<div class="g-hero">{html.escape(hero)}</div>')
    out.append(block(s, T))
    return "".join(out)


def picture(s, d):
    """the slide's own picture, as a path relative to build/ (the page lives in build/slides.html)"""
    cands = list(s.get("seedreamAssets") or [])
    pic = s.get("picture") if isinstance(s.get("picture"), dict) else {}
    cands += [pic.get("src"), s.get("photo") if isinstance(s.get("photo"), str) else None, s.get("image")]
    for c in cands:
        if not c:
            continue
        p = (ROOT / c) if not Path(c).is_absolute() else Path(c)
        if not p.exists():
            p = d / c
        if p.exists() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            return os.path.relpath(p, d / "build")
    return None


def logo(r=48):
    L = json.loads((ROOT / "engine/brand.json").read_text()).get("logo") or {}
    bg, ink = L.get("bg", "#9b222b"), L.get("ink", "#ffffff")
    lines = "<br>".join(html.escape(x) for x in L.get("lines", ["THE RUPEE", "MAGAZINE"]))
    return (f'<div style="flex:none;width:{2*r}px;height:{2*r}px;border-radius:50%;background:{bg};display:flex;flex-direction:column;'
            f'align-items:center;justify-content:center;gap:{r*0.34:.1f}px"><span style="font-family:\'RM Logo\',serif;font-size:{r*0.5:.1f}px;'
            f'line-height:1;color:{ink}">₹</span><span style="display:block;width:{r*1.3:.1f}px;height:{max(1.0, r*0.035):.1f}px;'
            f'background:{ink}"></span><span style="font-family:\'RM Logo\',serif;font-size:{r*0.235:.1f}px;line-height:.98;'
            f'text-align:center;color:{ink}">{lines}</span></div>')


def longest(s):
    items = list(s.get("bullets") or []) + [i.get("text", "") if isinstance(i, dict) else i for i in s.get("items") or []]
    return max([len(str(x).split()) for x in items] or [0])


def chrome_colors(s, n, color):
    """the engine's wordmark / footer over a composed slide sit on the slide's own ground (the header band is never picture):
    the colorist's ink on that ground, so gate "Header contrast (pixels)" holds by construction"""
    T = tokens(color, s, n)
    brand = T["accent"] if contrast(T["accent"], T["ground"]) >= 3 else T["ink"]
    return {"wm": T["ink"], "brand": brand, "swipe": T["soft"], "wmBg": T["ground"], "swipeBg": T["ground"]}


def who_is_it(pic):
    """"Anil Agarwal · Vedanta" for a leader's photo (engine/leaders.py names the file after the person); "" for any other picture"""
    import leaders
    stem = Path(pic or "").stem
    if not stem.startswith("leader-"):
        return ""
    for g in json.loads((ROOT / "studio/leaders.json").read_text())["groups"]:
        for f in g["faces"]:
            name = leaders.bare(leaders.face_name(f))
            if re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") == stem[len("leader-"):]:
                return name if g["name"].lower() in name.lower() else f"{name} · {g['name']}"
    return ""


def arranged(s):
    """the arrangement a slide is really set in: its layout's, unless its words need the full width"""
    comp = "poster" if s.get("type") == "end" else (s.get("composition") if s.get("composition") in set(COMPOSITION.values())
                                                     else COMPOSITION.get(s.get("layout"), "top"))
    if comp in ("right", "left") and (s.get("block") in ("rows", "para") or longest(s) > 14 or len(str(s.get("dek", "")).split()) > 22):
        comp = "top"                                  # a rows table or a long line needs the full width (gate "Paragraphs": ≤ 3 lines)
    if comp == "numeral" and not s.get("numeral"):
        comp = "top"
    return comp


def section(s, n, N, color, d):
    custom = d / "build" / f"custom-{n}.html"
    if custom.exists():
        return custom.read_text()
    T = tokens(color, s, n)
    style = (f"--g-ground:{T['ground']};--g-ink:{T['ink']};--g-soft:{T['soft']};--g-accent:{T['accent']};--g-rule:{T['rule']}")
    comp = arranged(s)
    pic = picture(s, d)
    if s.get("seedreamAssets") and not pic:             # a slide never prints a blank where its picture belongs (test 18, slide 4)
        sys.exit(f"slide {n}: its picture can't be used: {s['seedreamAssets'][0]} is missing or no .png, .jpg or .webp file")
    # a leader's portrait in a wide box is shown whole: cut to the box's width it lost the eyes (test 18's slide 4, 2026-12-23)
    face = " face" if pic and Path(pic).name.startswith("leader-") else ""
    img = f'<img class="cz-pic{face}" src="{html.escape(pic)}" alt="">' if pic else ""
    # slide 3's follow sentence: `follow3`, or the planner's `follow` line (editorial_coordinator.merge writes `follow`; 2026-12-22
    # test 5 rendered no footer on slide 3 → "Follow visible" / "Follow accent" failed)
    follow = (s.get("follow3") or (s.get("follow") if isinstance(s.get("follow"), str) else None)) if n == 3 else None
    bottom = FOOT + (150 if follow else 0)
    inner = text_zone(s, T, narrow=comp in ("right", "left"), center=comp == "poster")
    # the review could not tell whose photo it was (premarket-2026-12-23, slide 5): the name stands at the head of the words
    who = who_is_it(pic)
    if who:
        inner = f'<p class="cz-who">{html.escape(who)}</p>{inner}'
    if comp == "poster":
        body = (f'{img and f"<div class=cz-picbox>{img}</div>"}<div class="cz-text center"><div class="g-plate">{inner}'
                f'<div class="cz-logo">{logo()}</div></div></div>')
    elif comp in ("right", "left"):
        body = (f'<div class="cz-row {comp}"><div class="cz-text"><div class="g-plate">{inner}</div></div>'
                f'{img and f"<div class=cz-picbox>{img}</div>"}</div>')
    elif comp == "full":
        body = f'{img and f"<div class=cz-picbox full>{img}</div>"}<div class="cz-text over"><div class="g-plate">{inner}</div></div>'
    elif comp == "statement":
        body = f'<div class="cz-text statement"><div class="g-plate">{inner}</div></div>{img and f"<div class=cz-picbox small>{img}</div>"}'
    elif comp == "numeral":
        num = s.get("numeral") or (s.get("hero") if isinstance(s.get("hero"), str) else None)
        nb = f'<div class="cz-numeral">{html.escape(num)}</div>' if num else ""
        body = f'{nb}<div class="cz-text"><div class="g-plate">{inner}</div></div>{img and f"<div class=cz-picbox>{img}</div>"}'
    elif comp == "bottom":
        body = f'<div class="cz-text"><div class="g-plate">{inner}</div></div>{img and f"<div class=cz-picbox>{img}</div>"}'
    else:   # top
        body = f'{img and f"<div class=cz-picbox>{img}</div>"}<div class="cz-text"><div class="g-plate">{inner}</div></div>'
    fl = f'<div class="cz-follow" style="color:{T["follow"]}">{mk(follow)}</div>' if follow else ""
    foot = (f'<div class="g-foot"><span>{n:02d} / {N:02d}</span>'
            + ('' if n == N else '<span class="swipe">Swipe →</span>') + '</div>')
    return (f'<section class="g page cz {comp}" id="s{n}" style="{style}">'
            f'<div class="cz-col" style="bottom:{bottom}px">{body}</div>{fl}{foot}</section>')


CSS = """
  html,body{margin:0;background:#111}
  .page{display:block}
  .g *{letter-spacing:0!important;text-transform:none!important}
  .g-title+.g-dek{margin-top:24px}
  .cz-col{position:absolute;left:0;right:0;top:%(band)dpx;display:flex;flex-direction:column;overflow:hidden}
  .cz-picbox{flex:1 1 auto;min-height:240px;position:relative;overflow:hidden}
  .cz-picbox img,.cz-pic{position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover}
  .cz-picbox img.face{object-fit:contain}
  .cz-row .cz-picbox img.face,.cz-picbox.full img.face{object-fit:cover;object-position:50%% 20%%}
  .cz-picbox.small{flex:0 0 300px}
  .cz-picbox.full{position:absolute;inset:0}
  .cz-text{flex:0 0 auto;padding:0 72px;position:relative;z-index:1}
  .cz-text .g-plate{margin:0 -40px;padding:32px 40px}
  .cz-text.over{margin-top:auto}
  .cz-text.statement{flex:1 1 auto;display:flex;flex-direction:column;justify-content:center}
  .cz-text.statement .g-title{font-size:96px}
  .cz-text.center{text-align:center}
  .cz-text.center .g-dek,.cz-text.center .g-para{margin-left:auto;margin-right:auto}
  .cz-text.center .g-bul,.cz-text.center .g-num{text-align:left}   /* a list keeps its words beside its dots or numbers (E-339) */
  .cz-who{margin:0 0 30px;font-size:28px;line-height:1.2;font-weight:700;color:var(--g-soft)}
  .cz-logo{display:flex;justify-content:center;margin-top:40px}
  .cz-row{flex:1 1 auto;display:flex;min-height:0}
  .cz-row.left{flex-direction:row-reverse}
  .cz-row .cz-text{flex:0 0 560px;box-sizing:border-box;padding:0 40px 0 72px;display:flex;flex-direction:column;justify-content:safe center;overflow:hidden}
  .cz-row.left .cz-text{padding:0 72px 0 40px}
  .cz-row .cz-picbox{flex:1 1 auto}
  .g-title.n{font-size:64px;line-height:1.05}
  .g-num .f{margin-bottom:32px}
  .cz-row .g-dek{font-size:28px;line-height:1.34}
  .cz-row .g-bul>p,.cz-row .g-rows span{font-size:26px}
  .cz-numeral{flex:0 0 auto;padding:0 72px;font-size:300px;line-height:.9;font-weight:900;color:var(--g-accent);white-space:nowrap;overflow:hidden}
  .cz-follow{position:absolute;left:72px;right:72px;bottom:%(foot)dpx;font-size:34px;line-height:1.25;font-weight:800;max-width:900px}
  .g-foot{background:var(--g-ground);margin:0 -20px;padding:12px 20px}
  .g-foot .swipe{color:var(--g-soft)}
""" % {"band": BAND, "foot": FOOT + 44}

FIT_JS = """(open) => document.querySelectorAll('.cz').forEach(p => {   // shrink copy one step at a time until the text zone fits
  const col = p.querySelector('.cz-col'); if (!col) return;
  const over = () => col.scrollHeight > col.clientHeight + 1 ||
    [...p.querySelectorAll('.cz-text')].some(t => { const pl = t.querySelector('.g-plate'); return pl && pl.offsetHeight > t.clientHeight + 1; });
  const items = open ? [...p.querySelectorAll('.g-bul>p')] : [];       // the air between list lines goes first: the second line stood at 24 px over wide gaps (E-663)
  items.forEach(e => { e.style.marginTop = e.style.marginBottom = '0'; });       // the browser's own paragraph margin doubled that air
  for (let v = 17; v >= 9 && items.length && over(); v--) items.forEach(e => { e.style.paddingTop = v + 'px'; e.style.paddingBottom = v + 'px'; });
  const steps = [['.g-title', 4, 62], ['.g-dek', 1, open ? 28 : 24], ['.g-body span, .g-body p, .g-para', 1, 22]];
  for (let k = 0; k < 80 && over(); k++) {
    const pic = p.querySelector('.cz-col > .cz-picbox:not(.full)');
    if (pic && pic.getBoundingClientRect().height > 250) { pic.style.flex = `0 0 ${pic.getBoundingClientRect().height - 40}px`; continue; }
    let moved = false;
    for (const [sel, d, min] of steps) {
      const els = [...p.querySelectorAll(sel)]; if (!els.length) continue;
      const fs = parseFloat(getComputedStyle(els[0]).fontSize); if (fs - d < min) continue;
      els.forEach(e => e.style.fontSize = (fs - d) + 'px'); moved = true; break;
    }
    if (!moved && pic) { pic.style.minHeight = '0px'; const h = pic.getBoundingClientRect().height;   // last resort: a smaller picture
      if (h <= 100) break; pic.style.flex = `0 0 ${h - 40}px`; }
  }
  // a line that fits by a hair here wraps on another machine: every text is measured in a box 2 % narrower, and one past three lines gets smaller type (E-678)
  const rows = e => { const w = e.style.width, had = e.getBoundingClientRect().width; e.style.width = had * .98 + 'px';
    const g = document.createRange(); g.selectNodeContents(e); const n = Math.round(g.getBoundingClientRect().height / parseFloat(getComputedStyle(e).lineHeight)); e.style.width = w; return n; };
  p.querySelectorAll('.g-rows span, .g-bul>p, .g-num p, .g-para p, .g-dek').forEach(e => {
    for (let fs = parseFloat(getComputedStyle(e).fontSize); open && fs > 24 && rows(e) > 3; fs--) e.style.fontSize = (fs - 1) + 'px'; });
  p.querySelectorAll('.g-rows').forEach(g => {              // still too long: the figures beside the names give them room
    const names = [...g.querySelectorAll('span:first-child')], v = [...g.querySelectorAll('.v')];
    for (let fs = v.length ? parseFloat(getComputedStyle(v[0]).fontSize) : 0; open && fs > 28 && names.some(e => rows(e) > 3); fs--) v.forEach(e => e.style.fontSize = (fs - 1) + 'px'); });
  const box = p.querySelector('.cz-picbox:not(.full)'), tall = () => box ? box.getBoundingClientRect().height : 0, was = tall();      // short list lines take the room that is left, up to 34 px
  for (let fs = items.length ? parseFloat(getComputedStyle(items[0]).fontSize) : 99; fs < 34; fs++) {
    items.forEach(e => e.style.fontSize = (fs + 1) + 'px');
    if (over() || box && tall() < Math.min(was, 250)) { items.forEach(e => e.style.fontSize = fs + 'px'); break; }
  }
})"""


BOXES_JS = """() => [...document.querySelectorAll('.cz-pic:not(.face):not([data-cut])')].map(i => { const b = i.getBoundingClientRect();
  return {n: +i.closest('.cz').id.slice(1), w: b.width, h: b.height}; })"""


MEETS = re.compile(r"(?i)\btouch|\bgap\b|\bstops? (?:just )?short\b|\b(?:shorter|taller|higher|lower) than\b|\b(?:above|below|under) the (?:bar|rule|line|beam|shelf|rail)\b")


def level_line(px):
    """the row where one straight edge runs across nearly the whole picture (a rule, a shelf), or None: the biggest jump from row to row that 85 % of the columns share"""
    import numpy as np
    jump = np.abs(np.diff(px, axis=0)).mean(axis=2)
    wide = np.where((jump > 30).mean(axis=1) >= .85, jump.mean(axis=1), 0)
    return int(wide.argmax()) + 1 if wide.size and wide.max() else None


def must_show(order):
    """(the colour of the thing the order says must stay visible, whether the point is where that thing ends). "strip crimson #C2334D" with "a strip longer than the sheet":
    the cut took the strip's end away, and with it what the slide teaches (insurance trial, slide 2: E-677)"""
    seen = " ".join(map(str, order.get("visible") or [])).lower()
    for part in str(order.get("colour") or "").split(";"):
        m = re.search(r"([a-z]{3,})\b[^#;]*?(#[0-9A-Fa-f]{6})", part.lower())
        if m and re.search(rf"\b{re.escape(m[1].rstrip('s'))}s?\b", seen) and delta_chroma(m[2]) > 60:
            ends = any(re.search(rf"\b{re.escape(m[1].rstrip('s'))}s?\b", r.lower()) and re.search(r"(?i)\b(?:ends?|runs?|reach\w*) (?:on )?(?:below|past|beyond)\b", r) for r in map(str, order.get("relations") or []))
            return m[2].upper(), ends
    return None, False


def delta_chroma(h):
    return max(rgb(h)) - min(rgb(h))


def biggest(mask):
    """the largest connected part of a mask: a red tag at the picture's foot is not the red strip the order means"""
    import numpy as np
    left, best = mask.copy(), []
    while left.sum() > len(best):
        y, x = np.argwhere(left)[0]
        todo, part = [(int(y), int(x))], []
        left[y, x] = False
        while todo:
            y, x = todo.pop()
            part.append((y, x))
            for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= a < left.shape[0] and 0 <= b < left.shape[1] and left[a, b]:
                    left[a, b] = False
                    todo.append((a, b))
        best = max(best, part, key=len)
    out = np.zeros_like(mask)
    for y, x in best:
        out[y, x] = True
    return out


def low_end(path, ratio, colour, at=None):
    """the cut, in %, that keeps the lowest end of the one thing in that colour inside the box with air under it; None when it can't be told. at: None as well when
    a cut there already shows two thirds of the thing (slide 5's cut left its helmet out)"""
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im = im.resize((160, max(8, round(160 * im.height / im.width))), Image.Resampling.BOX)
    box, hsv = round(160 / ratio), np.asarray(im.convert("HSV"), dtype=float)
    hue = np.asarray(Image.new("RGB", (1, 1), colour).convert("HSV"), dtype=float)[0, 0, 0]
    off = np.abs(hsv[..., 0] - hue)
    thing = biggest((np.minimum(off, 255 - off) < 12) & (hsv[..., 1] > 130) & (hsv[..., 2] > 70))
    rows, room = np.where(thing.sum(axis=1) >= 3)[0], im.height - box
    if room < 2 or not len(rows) or thing.mean() > .4:
        return None
    if at is None and rows.max() >= im.height - 2:       # it runs out at the foot: its end is not there, so the picture shows it another way than ordered. No guess
        return None
    if at is not None and np.mean((rows >= at / 100 * room) & (rows < at / 100 * room + box)) >= .66:
        return None
    return max(0, min(100, round(100 * (rows.max() + 1 + .05 * box - box) / room)))


def crop_at(path, ratio, accent=None, meets=False):
    """where to cut a picture that is taller (or wider) than its box, in % along that side. Every cut was at the middle: slide 3 of
    premarket-2026-12-24 bought the mitt twice, whole and right, and both times the box showed a sliver of it (E-202). The cut goes
    through quiet rows, near the middle when nothing speaks against it, and keeps the accent-coloured object whole when there is one"""
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("RGB")
    tall = im.width / im.height < ratio
    if not tall:
        im = im.transpose(Image.Transpose.TRANSPOSE)
        ratio = 1 / ratio
    im = im.resize((160, max(8, round(160 * im.height / im.width))), Image.Resampling.BOX)
    px, box = np.asarray(im, dtype=float), min(round(160 / ratio), im.height)
    room = im.height - box
    if room < 2:
        return tall, 50
    noise = np.abs(np.diff(px, axis=1)).mean(axis=(1, 2))
    noise = np.convolve(np.pad(noise, 1, mode="edge"), np.ones(3) / 3, mode="valid") / (noise.max() or 1)
    keep = np.zeros(im.height)
    if accent:
        hsv = np.asarray(im.convert("HSV"), dtype=float)
        hue = np.asarray(Image.new("RGB", (1, 1), accent).convert("HSV"), dtype=float)[0, 0, 0]
        near = np.minimum(np.abs(hsv[..., 0] - hue), 255 - np.abs(hsv[..., 0] - hue)) < 9
        keep = (near & (hsv[..., 1] > 150) & (hsv[..., 2] > 200)).mean(axis=1)
        keep = keep / keep.sum() if keep.mean() > 0.02 else np.zeros(im.height)
    # what two things do at a line is the picture's point: the strip cut the rule away and left two posts under nothing (E-659)
    line = level_line(px) if meets and tall else None
    if line is not None and (first := max(0, line - round(.7 * box))) <= (last := min(room, line - round(.25 * box))):
        return tall, round(100 * min(range(first, last + 1), key=lambda y: abs(line - y - .4 * box)) / room)
    cost = [noise[y] * (y > 0) + noise[y + box - 1] * (y < room) + 0.6 * abs(2 * y / room - 1) - 6 * keep[y:y + box].sum()
            # with no object to follow, a picture was composed around its middle: a small shift only
            + (9 if not keep.any() and abs(y / room - 0.5) > 0.2 else 0) for y in range(room + 1)]
    return tall, round(100 * int(np.argmin(cost)) / room)


CARRIED = re.compile(r"(?i)\b(?:load|carriers?|carry(?:ing)?|carried|lifting|holding up|on (?:their|his|her|its) (?:heads?|shoulders?))\b")


def high_end(path, ratio):
    """the cut, in %, that keeps the top of what stands before a plain ground, with a little air over it; None when the ground is not plain. "Four people under one half of a load"
    were cut at the middle: heads and shirts stayed, the load they carry was a sliver (E-697)"""
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im = im.resize((160, max(8, round(160 * im.height / im.width))), Image.Resampling.BOX)
    px, box = np.asarray(im, dtype=float), round(160 / ratio)
    room, ground = im.height - box, np.median(px[0], axis=0)
    off = (np.abs(px - ground).mean(axis=2) > 24).mean(axis=1)
    rows = np.where(off >= .3)[0]
    if room < 2 or off[0] > .05 or not len(rows):
        return None
    return max(0, min(100, round(100 * (rows[0] - .06 * box) / room)))


def nudged(path, ratio, at, by):
    """the cut moved by `by` % of the box's height, on the side that is cut: a review said the edge takes something off the subject (E-486)"""
    from PIL import Image
    with Image.open(path) as im:
        shape = im.width / im.height
    room = ratio / shape - 1 if shape < ratio else shape / ratio - 1          # what is cut away, in boxes
    return at if room <= 0 else max(0, min(100, round(at + by / room)))


def aim(pg, d, spec):
    """set each picture's cut on the fitted page (its box is known only now)"""
    color = json.loads((d / "color.json").read_text())
    for b in pg.evaluate(BOXES_JS):
        s = spec["slides"][b["n"] - 1]
        pic = picture(s, d)
        if not pic or b["h"] < 1 or b["w"] < 1:
            continue
        accent = color.get("accent") if b["n"] == 3 and s.get("coverEcho") else None
        tall, at = crop_at(d / "build" / pic, b["w"] / b["h"], accent, bool(MEETS.search(" ".join(map(str, [*((s.get("pictureOrder") or {}).get("relations") or []), *((s.get("pictureOrder") or {}).get("visible") or [])])))))
        colour, ends = must_show(s.get("pictureOrder") or {})
        if tall and colour and (low := low_end(d / "build" / pic, b["w"] / b["h"], colour, None if ends else at)) is not None:
            at = max(at, low)
        order = s.get("pictureOrder") or {}
        if tall and CARRIED.search(" ".join(map(str, [*(order.get("relations") or []), *(order.get("visible") or [])]))) and (high := high_end(d / "build" / pic, b["w"] / b["h"])) is not None:
            at = min(at, high)
        at = s["cutAt"] if isinstance(s.get("cutAt"), int) else at          # set by hand on a slide whose cut still shows half an object
        at = nudged(d / "build" / pic, b["w"] / b["h"], at, s["cutNudge"]) if tall and isinstance(s.get("cutNudge"), int) else at
        if tall and (s.get("pictureOrder") or {}).get("cutBy") == "things":            # this band was chosen because the rail lost what stands there (E-711)
            import open_pages
            at = open_pages.down(d / "build" / pic, b["w"] / b["h"])
        pg.evaluate("([n, at]) => { document.querySelector(`#s${n} .cz-pic`).style.objectPosition = at; }", [b["n"], f"50% {at}%" if tall else f"{at}% 50%"])


def page(spec, d, nums):
    color = json.loads((d / "color.json").read_text())
    S = spec["slides"]
    N = len(S)
    parts = [section(S[n - 1], n, N, color, d) for n in nums]
    F = "../../../../engine/runtime/fonts"
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="composer" content="engine/compose.py">
<title>{html.escape(spec.get('title', spec.get('slug', '')))} · The Rupee Magazine</title>
<link rel="stylesheet" href="../../../../engine/runtime/grammar.css">
<style>
  @font-face{{font-family:Inter;src:url({F}/Inter-Variable.woff2) format('woff2');font-weight:100 900}}
  @font-face{{font-family:'RM Logo';src:url({F}/DMSerifDisplay.ttf)}}
{CSS}</style>
{''.join(parts)}
<script>
  const pages=[...document.querySelectorAll('.page')];
  function show(n){{ pages.forEach(p=>{{ p.hidden = p.id !== 's'+n; p.style.display = p.hidden ? 'none' : 'block'; if(!p.hidden) window.scrollTo(0,0); }}); }}
</script>
</html>
"""


def composable(s, n, N):
    if n == 1 or s.get("compose") is False:
        return False
    return s.get("type") in ("clip", "end") and not (isinstance(s.get("clip"), dict) and s["clip"].get("src"))


def render(d, nums, spec=None):
    from playwright.sync_api import sync_playwright
    out = {}
    with sync_playwright() as p:
        sys.path.insert(0, str(ROOT / "engine"))
        from assets import launch                    # falls back to the machine's Chromium (cloud sessions)
        b = launch(p)
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto((d / "build/slides.html").resolve().as_uri())
        pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready")
        import art_direction
        pg.evaluate(FIT_JS, art_direction.is_open(d.name))
        if spec:
            aim(pg, d, spec)
        # bake the fitted sizes into the page: engine/spacing.py and the audit open build/slides.html themselves
        (d / "build/slides.html").write_text("<!doctype html>" + pg.evaluate("document.documentElement.outerHTML"))
        for n in nums:
            pg.evaluate(f"show({n})")
            f = d / "build" / f"slide-{n}.png"
            pg.locator(f"#s{n}").screenshot(path=str(f))
            out[n] = f
        b.close()
    return out


def parse_range(r, N):
    if not r:
        return list(range(1, N + 1))
    nums = []
    for part in r.split(","):
        a, _, b = part.partition("-")
        nums += list(range(int(a), int(b or a) + 1))
    return nums


def builder():
    """which page builder set the pages: compose.py + grammar.css. A resume from render kept pages an older builder set, and a fix in
    it never reached them (test 20, 2026-12-23: "None" in empty row cells, fixed in E-154, still printed — E-160)"""
    import hashlib
    h = hashlib.sha256()
    for f in (ROOT / "engine/compose.py", ROOT / "engine/runtime/grammar.css"):
        h.update(f.read_bytes() if f.is_file() else b"")
    return h.hexdigest()[:16]


STAMP = "build/.builder"
SET = "build/.set.json"        # {slide: hash of the page its picture was taken of}


def pages(spec, d):
    """{slide: hash of its page as this carousel.json makes it now}"""
    import hashlib
    S = spec.get("slides") or []
    return {str(n): hashlib.sha256(page(spec, Path(d), [n]).encode()).hexdigest()[:16] for n in range(1, len(S) + 1) if composable(S[n - 1], n, len(S))}


def reworded(d):
    """slides whose words or picture changed in carousel.json after their picture was taken, by a person or another thread. The render stage took the
    old picture again, so the review's old findings still stood and its old words went over the corrected ones (evening-2026-12-24-v4,
    midday-2026-12-25-v2, E-575). [] for a post set before this record existed"""
    try:
        was = json.loads((Path(d) / SET).read_text())
        now = pages(json.loads((Path(d) / "carousel.json").read_text()), d)
    except (OSError, ValueError, KeyError, SystemExit):      # a picture that is missing is the art stage's to report
        return []
    return [int(n) for n in now if was.get(n) != now[n]]


def stale(d):
    """the post's pages were set by another version of the page builder (or before the stamp existed)"""
    f = Path(d) / STAMP
    return (Path(d) / "build/slides.html").is_file() and (not f.is_file() or f.read_text().strip() != builder())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--slides", help="e.g. 2-8 or 2,4,6 (default: every composable slide)")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--audit", action="store_true", help="then run carousel.py and print only the failing gates (audit_digest)")
    a = ap.parse_args()
    d = ROOT / "studio/carousels" / a.slug
    cj = d / "carousel.json"
    spec = json.loads(cj.read_text())
    S = spec["slides"]
    N = len(S)
    nums = [n for n in parse_range(a.slides, N) if 1 <= n <= N and composable(S[n - 1], n, N)]
    if not nums:
        sys.exit("nothing to compose (slide 1 is the poster cover; video clips and compose:false slides are left alone)")
    all_nums = [n for n in range(1, N + 1) if composable(S[n - 1], n, N)]
    (d / "build").mkdir(parents=True, exist_ok=True)
    (d / "build/slides.html").write_text(page(spec, d, all_nums))     # every composed slide stays in one page (spacing.py reads it)
    print(f"composed slides {','.join(map(str, nums))} → build/slides.html")
    if a.no_render:
        return
    files = render(d, nums, spec)
    color = json.loads((d / "color.json").read_text())
    changed = False
    for n in nums:
        s = S[n - 1]
        rel = str(files[n].relative_to(ROOT))
        cc = chrome_colors(s, n, color) if not (d / "build" / f"custom-{n}.html").exists() else s.get("chromeColors")
        if s.get("src") != rel or s.get("frame") is None or s.get("chromeColors") != cc:
            s["src"] = rel
            s.setdefault("frame", 0)
            s["chromeColors"] = cc
            s.pop("chromeInk", None)
            changed = True
    if changed:
        cj.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
    now = pages(spec, d)
    was = json.loads((d / SET).read_text()) if (d / SET).is_file() else {}
    if nums == all_nums or was:                # a partial run on an old post cannot vouch for the slides it did not set
        (d / SET).write_text(json.dumps({n: now[n] if int(n) in nums else was.get(n) for n in now}) + "\n")
    if nums == all_nums:                       # every page set by this builder; a partial run leaves the older stamp
        (d / STAMP).write_text(builder() + "\n")
    print(f"rendered {len(files)} slide(s) → build/slide-<n>.png")
    if a.audit:
        r = subprocess.run([sys.executable, str(ROOT / "engine/carousel.py"), a.slug, "--no-preview"], cwd=ROOT, capture_output=True, text=True)
        tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
        print("\n".join(tail))
        subprocess.run([sys.executable, str(ROOT / "engine/audit_digest.py"), a.slug], cwd=ROOT)


if __name__ == "__main__":
    main()
