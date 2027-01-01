#!/usr/bin/env python3
"""engine/marks.py: the real app icon or logo of a story's own companies (switch 42_real_subjects, E-715).

OFF BY DEFAULT with its switch. No model is called and nothing is bought. The UPI trial of 1 January 2027 was about two apps a reader knows by sight and showed lorries, sockets and a roof.
A mark is a file from the company's own page, kept with where it came from, who published it and its checksum; its pixels are never redrawn, recoloured or sent to an image model.

  find(name)        the saved mark of a company, by its full name or a written alias; never by a part of a name ("Yes" is not Yes Bank)
  sound(mark)       its file is there, unchanged, and published by the company it is saved for
  subjects(...)     the post's own companies: those its confirmed facts name, the ones in the cover headline first. A company that only the article names is not one
  plate(...)        the marks at equal size on one plain ground, as the cover's picture: bought from nobody
  carry(...)        one colour for one company and at most three grounds on every slide of the post

    python3 engine/marks.py add <app id on Google Play> --name "PhonePe" --publisher "PhonePe"        fetch and save, refused when another publisher owns the page
    python3 engine/marks.py check                                                                     every saved mark
"""
import hashlib
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
SHELF, SWITCH = ROOT / "studio/marks", "42_real_subjects"
GROUNDS = 3
FONT = ROOT / "engine/runtime/fonts/lib/inter-tight/InterTight[wght].ttf"          # the house Inter file here has no ₹


def on(slug):
    import art_direction
    return bool(slug) and art_direction.on(SWITCH, slug)


def book():
    at = SHELF / "marks.json"
    return json.loads(at.read_text())["marks"] if at.is_file() else []


def key(name):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"(?i)['’]s\b|\b(?:ltd|limited|pvt|private|inc)\b\.?", "", str(name)).lower())


def find(name):
    return next((m for m in book() if key(name) in {key(x) for x in [m["name"], *m.get("aliases", [])]}), None) if key(name) else None


def sound(m):
    """→ [] or what is wrong with it: the caller then says the name in type and logs why"""
    at = SHELF / str(m.get("file") or "none")
    if not at.is_file():
        return [f"{m.get('name')}: its file is missing"]
    out = []
    if hashlib.sha256(at.read_bytes()).hexdigest() != m.get("sha256"):
        out.append(f"{m['name']}: its file is not the one that was saved")
    if not m.get("page") or not m.get("published_by"):
        out.append(f"{m['name']}: nobody wrote down where it comes from")
    elif key(m["published_by"]) not in {key(x) for x in m.get("publishers", [])}:
        out.append(f"{m['name']}: published by {m['published_by']}, not by the company")
    return out


def named(text):
    """the saved companies a text names, in its own order; whole names only"""
    got = []
    for m in book():
        for x in [m["name"], *m.get("aliases", [])]:
            if hit := re.search(rf"(?<![\w]){re.escape(x)}(?![\w])", str(text)):
                got.append((hit.start(), m["name"]))
                break
    return [n for _, n in sorted(got)]


MANY = {"two": 2, "both": 2, "three": 3, "2": 2, "3": 3}
COUNTED = re.compile(r"(?i)\b(two|both|three|2|3) (?:[a-z]+ ){0,2}?(?:apps|banks|companies|firms|lenders|airlines|insurers|brokers|exchanges|carmakers|automakers|retailers|stocks|groups|rivals|platforms|brands)\b")


def subjects(spec, facts):
    """→ {"lead": [names in the cover headline, or under it where the headline counts them], "all": [names on any slide or in a confirmed fact], "gaps": [why a mark can't be used]}"""
    slides = spec.get("slides") or []
    top = slides[0] if slides else {}
    lead = named(top.get("heading") or top.get("title") or "")
    if not lead and (m := COUNTED.search(str(top.get("heading") or top.get("title") or "").replace("*", ""))):          # "Two apps handled …": the line under it says which two. Exactly as many, or nobody
        low = named(top.get("dek") or top.get("sub") or "")
        known = named(" ".join(str(f.get("text") or "") for f in facts if f.get("status", "OK") == "OK"))
        lead = low if len(low) == MANY[m[1].lower()] and all(n in known for n in low) else []
    said = " ".join(json.dumps([s.get(k) for k in ("heading", "title", "dek", "sub", "rows", "copy", "bullets", "items")], ensure_ascii=False) for s in slides)
    sure = named(" ".join(str(f.get("text") or "") for f in facts if f.get("status", "OK") == "OK"))
    every = [n for n in dict.fromkeys(lead + named(said)) if n in sure]
    gaps = [x for n in every for x in sound(find(n))]
    return {"lead": [n for n in lead if n in every], "all": every, "gaps": gaps}


def usable(name):
    m = find(name)
    return m if m and not sound(m) else None


def icon(name, px, folder=None):
    """the mark as it stands in a page, its pixels untouched: a rounded tile as phones show it. "" when it is missing"""
    m = usable(name)
    if not m:
        return ""
    import os
    at = SHELF / m["file"]
    src = html.escape(os.path.relpath(at, folder) if folder else at.as_uri(), quote=True)
    if m.get("box"):                                       # a logo that stands inside the company's own icon: a window on the untouched file
        a, b, c, e = m["box"]
        k = px / (e - b)
        return (f'<span style="display:block;flex:none;position:relative;overflow:hidden;width:{(c - a) * k:.1f}px;height:{px}px"><img data-mark="{html.escape(m["name"], quote=True)}" src="{src}" alt="" '
                f'style="position:absolute;left:{-a * k:.1f}px;top:{-b * k:.1f}px;width:{m["width"] * k:.1f}px;height:auto;max-width:none"></span>')
    return (f'<img data-mark="{html.escape(m["name"], quote=True)}" src="{src}" alt="" style="display:block;flex:none;width:{px}px;height:{px}px;border-radius:{round(px * .22)}px;'
            f'{"box-shadow:0 0 0 2px rgba(0,0,0,.14);" if m.get("pale") else ""}object-fit:cover">')


def colours(color, name, ground, least=3.0):
    """the company's own colour where it reads on this ground, from what the colorist approved for it → hex or None"""
    import compose
    held = (color.get("brand") or {}).get(name) or {}
    pool = [held[k] for k in (("on_dark", "text_on_dark", "hex", "text") if compose.contrast("#FFFFFF", ground) > 7 else ("hex", "text", "on_dark")) if held.get(k)]
    return next((c for c in pool if compose.contrast(c, ground) >= least), None)


def _font(px, weight=800):
    from PIL import ImageFont
    f = ImageFont.truetype(str(FONT), px)
    f.set_variation_by_axes([weight])
    return f


LINE = 820                   # where the limit or price runs when the marks hang under it: the words stand above


def fields(names, color, out, held, rest="All others"):
    """the headline tells what these companies hold together: the picture is that whole. Each company's own colour is as wide as its share and its mark stands in it, equal in size; what is left is everybody else. No rule, no figure"""
    from PIL import Image, ImageDraw
    import compose
    import told_pages
    k, W, H, top, high = 2, 1080, 1350, 130, 560
    plan = ((color.get("slides") or {}).get("1") or {}).get("palette") or {}
    ground = plan.get("ground") or color.get("base") or "#FFFFFF"
    hues = [colours(color, n, ground) for n in names]
    if not all(hues) or len(set(hues)) < len(hues):
        return None
    parts = told_pages.hundred([held[n] for n in names])
    im, x = Image.new("RGB", (W * k, H * k), ground), 0
    d, side = ImageDraw.Draw(im), min(250, *(round(p / 100 * W) - 56 for p in parts[:-1]))
    if side < 150:                                         # a field too narrow for its mark would make the small one look like less than it is
        return None
    for n, hue, p in zip(names, hues, parts):
        w = round(p / 100 * W)
        d.rectangle((x * k, top * k, (x + w) * k - 1, (top + high) * k), fill=hue)
        with Image.open(SHELF / usable(n)["file"]) as icon_:
            art = icon_.convert("RGBA").resize((side * k, side * k), Image.LANCZOS)
        base = Image.new("RGBA", art.size, "#FFFFFF")
        base.alpha_composite(art)
        mask, r = Image.new("L", art.size, 0), round(side * .22)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, side * k - 1, side * k - 1), r * k, fill=255)
        ax, ay = x + (w - side) // 2, top + (high - side) // 2
        d.rounded_rectangle(((ax - 7) * k, (ay - 7) * k, (ax + side + 7) * k, (ay + side + 7) * k), (r + 7) * k, fill="#FFFFFF")          # every mark on the same white tile: one colour over its own field would vanish
        im.paste(base.convert("RGB"), (ax * k, ay * k), mask)
        x += w
    if parts[-1]:
        rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]  # noqa: E731
        pale = "#" + "".join(f"{round(a + (b - a) * .16):02X}" for a, b in zip(rgb(ground), rgb(color.get("type") or "#111111")))
        d.rectangle((x * k, top * k, W * k, (top + high) * k), fill=pale)
        words, font = rest.rsplit(" ", 1), _font(36 * k, 700)
        if W - x >= 170:
            ink = compose.ink_for(pale, [color.get("type") or "#111111", "#111111"], compose.approved(color), 4.5)
            for i, w in enumerate(words):
                d.text(((x + W) // 2 * k, (top + high // 2 - 4 + i * 44) * k), w, font=font, fill=ink, anchor="ms")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


OWNS = re.compile(r"(?i)\b(?:control\w*|majority|owns?|owned|owner\w*|stake|takes? over|take-?over|holding)\b")


def stake_told(slug, names, head):
    """this option's headline says who would own one company, and a confirmed fact gives the share before and after → told_pages' own reading {"who", "now", "then", "open"} or None"""
    import told_pages
    if len(names) != 1 or not OWNS.search(head):
        return None
    spec, facts, _ = post(slug)
    first = lambda x: re.findall(r"[A-Za-z&]+", str(x).lower())[:2]  # noqa: E731
    near = lambda a, b: first(a)[:min(len(first(a)), len(first(b)))] == first(b)[:min(len(first(a)), len(first(b)))]  # noqa: E731          # "Zen" is Zen Holdings, "Zen Bank" is not
    deals = {}
    for n in range(2, len(spec.get("slides") or [])):
        j = told_pages.job(n, spec["slides"], facts)
        if not j or j["job"] != "STAKE" or not j["who"]:
            continue
        fact = next(f for f in facts if f.get("id") == j["fact"])
        text = str(fact.get("text") or "")
        if near(names[0], j["who"]) or not any(near(names[0], x) for x in re.findall(r"[A-Z][\w&.]*(?: [A-Z][\w&.]*)*", text)):          # one cited fact gives the buyer, the company and both shares, or it is another deal
            continue
        long = {m for m in re.findall(rf"\b{re.escape(j['who'])} [A-Z][a-z]+", text)}
        if not long:                                      # the whole name from elsewhere, where only one company goes by it
            long = {m for f in facts for m in re.findall(rf"\b{re.escape(j['who'])} [A-Z][a-z]+", str(f.get("text") or ""))}
            if len(long) > 1 and " " not in j["who"] and not j["who"].isupper():
                continue
        who = next(iter(long)) if len(long) == 1 and " " not in j["who"] and not j["who"].isupper() else j["who"]          # two words of a company's name, as every slide has to say it
        needs = [f for f in facts if f.get("status", "OK") == "OK" and f.get("needs")]
        matching = [f for f in needs if f is fact or re.search(rf"(?i)\b{re.escape(who)}\b", f.get("text", ""))]
        if j["open"] and needs and not matching:
            continue
        deals[(who, j["now"], j["then"])] = {**j, "who": who, "awaits": bool(matching and j["open"])}
    said = lambda d: f"{d['then']}%" in head or first(d["who"])[0] in head.lower().split()  # noqa: E731
    if len(deals) > 1:                                    # two deals in one company: the headline says which one, or the cover stays plain
        deals = {k: d for k, d in deals.items() if said(d)}
    d = next(iter(deals.values())) if len(deals) == 1 else None
    other = re.findall(r"(\d+(?:\.\d+)?)%", head)
    return d if d and all(x in (d["now"], d["then"]) for x in other) else None


def owned(name, color, out, j):
    """the picture is the company itself, its own colour and sign, and the buyer's part has as much of it as is told: a field for what it would hold, a mark for what it holds now and one for the half"""
    from PIL import Image, ImageDraw
    import compose
    k, W, H, top = 2, 1080, 1350, 760
    plan = ((color.get("slides") or {}).get("1") or {}).get("palette") or {}
    ground, ink = plan.get("ground") or color.get("base") or "#FFFFFF", color.get("type") or "#111111"
    box, edge = usable(name).get("box"), round(float(j["then"]) / 100 * W)
    if not box or W - edge < 300 or edge < 420 or compose.contrast("#FFFFFF", ink) < 7:          # no room for the sign, or for the figure
        return None
    with Image.open(SHELF / usable(name)["file"]) as whole:
        art = whole.convert("RGB").crop(box)
    im, blue, bar = Image.new("RGB", (W * k, H * k), ground), max(art.getcolors(1 << 20))[1], top + 150
    if compose.contrast("#FFFFFF", "#%02x%02x%02x" % blue) < 4.5:
        return None
    d = ImageDraw.Draw(im)
    d.rectangle((0, top * k, W * k, H * k), fill=blue)          # the whole company, under its own sign: two readers took a sign inside the rest for "Yes Bank keeps 38% of itself"
    art = art.resize((400 * k, round(400 * k * art.height / art.width)), Image.LANCZOS)
    im.paste(art, (62 * k, (top + 75) * k - art.height // 2))
    now, half = round(float(j["now"]) / 100 * W), W // 2
    rgb = [int(ink[i:i + 2], 16) for i in (1, 3, 5)]
    d.rectangle((0, bar * k, edge * k - 1, H * k), fill=tuple(round(a + (b - a) * .3) for a, b in zip(rgb, blue)) if j["open"] else ink)          # what is only proposed is paler than what is held
    d.rectangle((0, bar * k, now * k, H * k), fill=ink)
    say = lambda text, px, x, y, weight=700, at="ls": d.text((x * k, y * k), text, font=_font(px * k, weight), fill="#FFFFFF", anchor=at)  # noqa: E731
    say(f"{j['then']}%", 210, 62, bar + 205, 800)
    whose = f"{j['who']}, {'if approved' if j.get('awaits') else 'as proposed'}" if j["open"] else j["who"]
    px = next((p for p in (40, 36, 32) if d.textlength(whose, font=_font(p * k, 700)) <= (edge - 100) * k), 0)
    if not px:
        return None
    say(whose, px, 72, bar + 265)
    for i, w in enumerate(("Other", "shareholders")):
        say(w, 36, edge + 36, bar + 225 + i * 42)
    if now >= 250:
        say(f"{j['now']}% now", 32, now - 22, H - 52, 700, "rs")
    if now + 90 < half < edge - 10:
        for y in range(bar + 300, H, 26):
            d.rectangle((half * k - 3, y * k, half * k + 3, (y + 14) * k), fill="#FFFFFF")
        say("half", 32, half - 16, H - 52, 700, "rs")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def held_together(slug, names, head, sources=None):
    """this option's headline says what two or three companies hold of one whole together, as a figure or as a fraction, and the article gives each one's share → {name: share} or {}"""
    import deal_words
    import share_words
    sources = deal_words.articles(slug) if sources is None else sources
    two = share_words.pair(sources) if len(names) > 1 else None
    if not two or {key(n) for n in two["names"]} != {key(n) for n in names}:
        return {}
    if share_words.pair_scope(head, two):
        return {}
    total = float(two["sum"])
    told = any(abs(float(v) - total) < .06 for v, *_ in share_words.pcts(head)) or any(low <= total <= high and not change for _, _, low, high, change in share_words.fractions(head))
    by = {key(n): float(v) for n, v in zip(two["names"], two["parts"])}
    return {n: by[key(n)] for n in names} if told and total <= 100 else {}


def plate(slug, names, color, out, line="", below=None):
    """the cover's picture from the marks themselves, equal in size, on the cover's own ground. line: the limit they all stand above, in its own
    colour; below: the line is a price this company's share closed under, so its mark hangs under it with that close, and the words stand above. A sign
    alone told a fresh reader nothing the headline had not said (E-723)"""
    from PIL import Image, ImageDraw
    import compose
    if not 1 <= len(names) <= 3 or not all(usable(n) for n in names):
        return None
    k, W, H = 2, 1080, 1350
    plan = ((color.get("slides") or {}).get("1") or {}).get("palette") or {}
    ground = plan.get("ground") or color.get("base") or "#FFFFFF"
    im, side = Image.new("RGB", (W * k, H * k), ground), {1: 560, 2: 420, 3: 290}[len(names)]
    gap = 936 - side * len(names) if len(names) > 1 else 0
    gap = gap // max(1, len(names) - 1)
    below = below if below and line and len(names) == 1 else None
    top, d = LINE + (12 if below and usable(names[0]).get("box") else 52) if below else 170, ImageDraw.Draw(im)
    signs = len(names) == 1 and usable(names[0]).get("box")
    if signs:                                              # the company's own sign across the page, in the sign's own colour, read from its file
        side = H - top if below else 420
        with Image.open(SHELF / usable(names[0])["file"]) as whole:
            art = whole.convert("RGB").crop(signs)
        field = max(art.getcolors(1 << 20))[1]
        d.rectangle((0, top * k, W * k, (top + side) * k), fill=field)
        wide = 936 if not below else 480
        art = art.resize((wide * k, round(wide * k * art.height / art.width)), Image.LANCZOS)
        im.paste(art, (72 * k, (top + side // 2) * k - art.height // 2) if not below else (72 * k, (top + 64) * k))
    if below:
        side = H - top if signs else 190
        ink = next((c for c in ("#FFFFFF", color.get("type") or "#111111", "#111111") if compose.contrast(c, "#%02x%02x%02x" % field if signs else ground) >= 7), "#111111")
        type_ = lambda text, px, x, y, weight=800: (f := _font(px * k, weight), d.text((x * k, y * k), text, font=f, fill=ink, anchor="ls"))  # noqa: E731
        type_(below[0], 236, 62, LINE + 420)
        type_(below[1], 40, 72, LINE + 482, 700)
    for i, n in enumerate(names if not signs else ()):
        m = usable(n)
        x, r = 72 + i * (side + gap), round(side * .22)
        with Image.open(SHELF / m["file"]) as icon_:
            art = icon_.convert("RGBA").resize((side * k, side * k), Image.LANCZOS)
        base = Image.new("RGBA", art.size, "#FFFFFF")
        base.alpha_composite(art)
        mask = Image.new("L", art.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, side * k - 1, side * k - 1), r * k, fill=255)
        im.paste(base.convert("RGB"), (x * k, top * k), mask)
        if m.get("pale"):
            d.rounded_rectangle((x * k, top * k, (x + side) * k, (top + side) * k), r * k, outline="#D0D0D0", width=3 * k)
    if line:
        cap = ((color.get("brand") or {}).get("limit") or {}).get("hex")
        if cap:
            y = LINE if below else top + side + 46
            d.rectangle((0, y * k, W * k, (y + 12) * k), fill=cap)
            if isinstance(line, str):                      # a bare line read as a rule under two logos (a cold reader, 1 January): the limit's own figure stands on it, from the article
                font = _font(54 * k)
                small = (color["brand"]["limit"].get("text") or cap)
                d.text(((W - 72) * k - d.textlength(line, font=font), (y - 78 if below else y + 26) * k), line, font=font, fill=small)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def carry(color, spec, who):
    """the whole post in one identity: every slide's ground is one of the post's own few. → what was changed. The colours are the colorist's, none is made here"""
    import compose
    if not who["all"]:
        return []
    plan, out = color.setdefault("slides", {}), []
    of = lambda n: ((plan.get(str(n)) or {}).get("palette") or {}).get("ground")  # noqa: E731
    used = [g for g in dict.fromkeys(of(n) for n in range(1, len(spec["slides"]) + 1)) if g]
    # Reuse an authored, legible non-brand treatment for repeated logo grounds.
    accents = {str(v.get("hex") or "").upper() for name,v in (color.get("brand") or {}).items()
               if name != "limit" and isinstance(v,dict)}
    other = [g for g in used if g.upper() not in accents]
    seen = False
    for n in range(1, len(spec["slides"])+1):
        g = of(n)
        if not g or g.upper() not in accents:
            continue
        if seen and other:
            near = min(other,key=lambda v: abs(compose.contrast("#FFFFFF",v)-compose.contrast("#FFFFFF",g)))
            peer = next(v for v in plan.values() if (v.get("palette") or {}).get("ground")==near)
            if peer.get("type") and compose.contrast(peer["type"],near)>=4.5 and (not peer.get("type_soft") or compose.contrast(peer["type_soft"],near)>=4.5):
                plan[str(n)] = {**plan[str(n)], "type":peer["type"],"type_soft":peer.get("type_soft") or peer["type"], "palette":dict(peer["palette"])}
                out.append(f"slide {n}: keep brand ink for identity, use the authored {near} ground")
        seen = True
    used = list(dict.fromkeys(of(n) for n in range(1,len(spec["slides"])+1) if of(n)))
    if len(used) <= GROUNDS:
        return out
    first = of(1) or color.get("base")
    light, dark = sorted(used, key=lambda g: compose.contrast("#FFFFFF", g))[0], sorted(used, key=lambda g: -compose.contrast("#FFFFFF", g))[0]
    keep = list(dict.fromkeys([first, dark, light]))[:GROUNDS]
    for n in range(2, len(spec["slides"]) + 1):
        g = of(n)
        if g and g not in keep:
            near = min([x for x in keep if x.upper() not in accents] or keep, key=lambda k: abs(compose.contrast("#FFFFFF", k) - compose.contrast("#FFFFFF", g)))
            like = next(p for p in plan.values() if (p.get("palette") or {}).get("ground") == near)
            plan[str(n)] = {**plan[str(n)], **{k: like.get(k) for k in ("type", "type_soft") if like.get(k)}, "palette": dict(like["palette"])}
            out.append(f"slide {n}: its ground {g} belongs to no other slide: {near}, one of the post's own {len(keep)}")
    return out


def ordered(o):
    """the company whose mark an order asks an image model to draw, or "". "no logo" and a company that is only named are no such order"""
    for t in [o.get("shows"), *(o.get("visible") or []), *(o.get("relations") or [])]:
        for part in re.split(r"[.;]", str(t or "")):
            m = re.search(r"(?i)\b(?:logos?|app icons?|wordmarks?|brand marks?|emblems?|trademarks?)\b", part)
            if m and not re.search(r"(?i)\b(?:no|without|never|unmarked|blank|free of)\b", part[:m.start()]):
                return next(iter(named(part)), "a company")
    return ""


def problems(spec, color, who, pages):
    """the finished pages read back: {n: html} → [(n, what breaks the identity)]"""
    out = []
    brand = {n: {str(v).upper() for k, v in (c or {}).items() if k != "role"} for n, c in (color.get("brand") or {}).items() if n != "limit"}
    for n, page in pages.items():
        for name, tag in re.findall(r'data-of="([^"]+)"[^>]*?style="([^"]*)"', page):
            used = {x.upper() for x in re.findall(r"#[0-9A-Fa-f]{6}", tag)}
            if wrong := [o for o, held in brand.items() if o != name and used & held - brand.get(name, set())]:
                out.append((n, f"{name} is drawn in the colour of {wrong[0]}"))
        for mark, label in re.findall(r'data-mark="([^"]+)"[^>]*>\s*(?:</span>)?\s*<(?:b|span)[^>]*>([^<]+)<', page):
            if find(label) and find(label)["name"] != html.unescape(mark):
                out.append((n, f"the mark of {html.unescape(mark)} stands beside the name {label}"))
    inside = [n for n, p in pages.items() if n > 1 and n < len(spec["slides"]) and "data-mark=" in p]
    if who["lead"] and not inside and any(usable(x) for x in who["lead"]):
        out.append((1, "the companies are seen on the cover only"))
    return out


ASK = """ART FIRST. Real marks available: {names}. Compose an editorial scene about a consequence, not an advert.
- Keep one original illustration. Translate a specific reference technique into the way a real object behaves. Say where its effect is visible. Preserve room for the headline. Check the art without the logo and against an unrelated headline.
- Use the scene's own light and material as the dominant palette, supporting contrast for the words, true brand colour only where it identifies. No fixed percentages. A chart may own a slide. Follow it with a different viewpoint or medium when the facts warrant one.
- Keep the other option as the factual control: "art": {{"marks": [{names_q}]}} and no order; the engine sets the files themselves, at equal size. If this story is better without them, write
  "exception": "<why>" in that option instead. Never order a mark, an app screen or a likeness from the image model, and never put one on an object.
- color.json gets "brand": {{"<name>": {{"hex": "<measured from its mark: {measured}>", "on_dark": "<its step that reads on a dark ground>"}}, "limit": {{"hex": ..., "on_dark": ...}} where the story has a limit or target}}.
  One company keeps one colour on every slide, no other company, good or bad news takes it. At most three grounds in the post; what a regulator or court decides stands on a neutral one.
"""


def measured(m):
    """the mark's own strongest colour, read from its pixels → hex"""
    import colorsys
    from PIL import Image
    with Image.open(SHELF / m["file"]) as im:
        px = im.convert("RGBA").resize((96, 96)).quantize(12).convert("RGBA").getcolors(9216)
    best = max(px, key=lambda c: c[0] * (colorsys.rgb_to_hsv(*(x / 255 for x in c[1][:3]))[1] ** 2) * (c[1][3] > 200))
    return "#%02X%02X%02X" % best[1][:3]


def post(slug):
    """the post's spec and facts as they are saved, and its own companies"""
    d = ROOT / "studio/carousels" / slug
    rj = lambda f: json.loads((d / f).read_text()) if (d / f).is_file() else {}  # noqa: E731
    spec, facts = rj("carousel.json"), rj("facts.json").get("facts") or []
    return spec, facts, subjects(spec, facts)


def ask(slug):
    if not on(slug):
        return ""
    who = post(slug)[2]
    names = [n for n in who["all"] if usable(n)]
    lead = [n for n in who["lead"] if n in names][:3]
    return ASK.format(names=", ".join(names), names_q=", ".join(f'"{n}"' for n in lead), measured=", ".join(f"{n} {measured(find(n))}" for n in names)) if lead else ""


def above(slug, names, sources=None):
    """do the article's own shares put every one of them above its limit? Then their marks may stand on the limit's line; what stands on it, or an empty text"""
    import deal_words
    import share_words
    sources = deal_words.articles(slug) if sources is None else sources
    cap, two = share_words.limit(sources), share_words.pair(sources)
    if not cap or not two or cap["people"]:
        return ""
    held = {key(n): v for n, v in zip(two["names"], two["parts"])}
    return share_words.show(cap["figure"]) + " limit" if all(held.get(key(n), 0) > cap["figure"] for n in names) else ""


def line_of(slug, names, head=None, sources=None):
    """what the headline stands under or the marks stand above, in the facts' own figures: the limit they all pass, or the price this company's share closed below. "" when there is none"""
    if got := above(slug, names, sources):
        return got
    two = closed_under(slug, names, head)
    return f"{two['high'][1]} {two['high'][0]}" if two else ""


def closed_under(slug, names, head=None):
    """this company's share closed under a price, and this option's headline says so: a price line over another story is a riddle → told_pages.prices, or None"""
    import deal_words
    import told_pages
    spec, facts, _ = post(slug)
    top = (spec.get("slides") or [{}])[0]
    two = told_pages.prices(top, told_pages.cited(top, facts)) if len(names) == 1 else None
    head = str(top.get("heading") or top.get("title") or "") if head is None else head
    if not two or not re.search(r"(?i)\b(?:below|under)\b", head):
        return None
    if "proposed" not in two["high"][0] and deal_words.pending({f.get("id"): f for f in facts}):          # a fresh reader took "deal price" for terms that are settled
        two["high"] = (f"proposed {two['high'][0]}", *two["high"][1:])
    return two


def cover(slug, reply):
    """one option of the answer stands on the real marks; the artist's own exception is kept and written down. → [what was settled]"""
    if not on(slug):
        return []
    who, opts, out = post(slug)[2], [o for o in (reply.get("cover_spec") or {}).get("options") or [] if isinstance(o, dict)], [f"no mark: {x}" for x in post(slug)[2]["gaps"]]
    lead = [n for n in who["lead"] if usable(n)][:3]
    if not lead or len(lead) != len([n for n in who["lead"]][:3]) or not opts:          # one mark beside a missing one would take sides
        return out
    if why := next((str(o["exception"]) for o in opts if str(o.get("exception") or "").strip()), ""):
        return out + [f"no real mark on a cover, by the artist's own exception: {why[:160]}"]
    told = lambda x: " ".join(map(str, (x.get("claim") or {}).get("lines") or [])).replace("*", "") if isinstance(x.get("claim"), dict) else ""  # noqa: E731
    o = next((x for x in opts if (x.get("art") or {}).get("marks")), None) or next((x for x in opts if held_together(slug, lead, told(x)) or stake_told(slug, lead, told(x))), None) or next((x for x in opts if not above(slug, lead) and line_of(slug, lead, told(x))), next((x for x in opts if x.get("id") == "c"), opts[-1]))
    from reader_art import art_value
    if len(opts) > 1 and not (o.get("art") or {}).get("marks") and art_value(o):
        # Convert the least informative option, never erase the sole translated reference.
        o = min(opts, key=lambda x: (art_value(x), x is not o))
    at = ROOT / "studio/posters" / f"{slug}-cover/assets/marks-cover.png"
    import print_scene
    held = held_together(slug, lead, told(o))
    j = stake_told(slug, lead, told(o))
    kind = print_scene.eligible(told(o), held, j, post(slug)[1])
    # Reserve the footer and masthead. A long claim needs a different layout.
    height = sum(len(b.get("lines") or [1]) * px + gap for k, px, gap in
                 (("label", 34, 32), ("claim", 96, 38), ("dek", 53, 0))
                 if isinstance((b := o.get(k)), dict) and (b.get("lines") or b.get("text")))
    if kind and height <= 520 and print_scene.plate(lead, reply.get("color") or {}, at, kind):
        o["art"] = {"src": at.relative_to(ROOT).as_posix(), "marks": lead, "position": "50% 50%"}
        o["approach"] = "direction"
        for k in ("inkOn", "motion"):
            o.pop(k, None)
        if isinstance(o.get("claim"), dict):
            o["claim"]["size"] = 96
        under(o, 706 if kind == "tickets" else 138, 1236 if kind == "tickets" else 665)
        return out + [f"{o.get('id')}: original {kind} illustration with verified identity accents, no picture is bought"]
    if held and fields(lead, reply.get("color") or {}, at, held, "All other apps" if re.search(r"(?i)\bapps?\b", told(o)) else "All others"):
        o["art"] = {"src": at.relative_to(ROOT).as_posix(), "marks": lead, "position": "50% 50%"}
        o["approach"] = "direction"
        for k in ("inkOn", "motion"):
            o.pop(k, None)
        under(o, 740)
        return out + [f"{o.get('id')}: the cover is what {' and '.join(lead)} hold together, each as wide as its share; no picture is bought for it"]
    if j and owned(lead[0], reply.get("color") or {}, at, j):
        o["art"] = {"src": at.relative_to(ROOT).as_posix(), "marks": lead, "position": "50% 50%"}
        o["approach"] = "direction"
        for k in ("inkOn", "motion"):
            o.pop(k, None)
        under(o, 170, 760 - 40)
        return out + [f"{o.get('id')}: the cover is {lead[0]} itself, with the part {j['who']} would hold; no picture is bought for it"]
    two = None if above(slug, lead) else closed_under(slug, lead, told(o))
    said = {"close": "closing price"}
    at = plate(slug, lead, reply.get("color") or {}, ROOT / "studio/posters" / f"{slug}-cover/assets/marks-cover.png", line_of(slug, lead, told(o)),
               below=two and (two["low"][1], said.get(two["low"][0], two["low"][0])))
    o["art"] = {"src": at.relative_to(ROOT).as_posix(), "marks": lead, "position": "50% 50%"}
    o["approach"] = "direction"
    for k in ("inkOn", "motion"):                         # a clip model would redraw the marks
        o.pop(k, None)
    under(o, 170, LINE - 96) if two else under(o, {1: 700 if usable(lead[0]).get("box") else 800, 2: 700, 3: 560}[len(lead)])
    return out + [f"{o.get('id')}: the cover stands on the real marks of {' and '.join(lead)}; no picture is bought for it"]


def stands(slug):
    """the companies whose real marks the chosen cover stands on, [] when it stands on anything else. Read from the files, never from what a cover says of itself"""
    at = ROOT / "studio/posters" / f"{slug}-cover/cover-spec.json"
    if not on(slug) or not at.is_file():
        return []
    try:
        c = json.loads(at.read_text())
        o = next((x for x in c.get("options") or [] if x.get("id") == c.get("chosen")), {})
        art, lead = o.get("art") or {}, post(slug)[2]["lead"]
        names = art.get("marks") or []
        ok = names and all(n in lead and usable(n) for n in names) and str(art.get("src") or "").endswith("/marks-cover.png") and (ROOT / art["src"]).is_file()
    except (ValueError, AttributeError, TypeError, KeyError, OSError):
        return []
    return list(names) if ok else []


def under(o, y, end=1236):
    """the words below the marks, or above the line they hang from, on the plain ground, in the slide's own ink"""
    claim, n = o.get("claim"), lambda k: len((o.get(k) or {}).get("lines") or []) if isinstance(o.get(k), dict) else 0
    if isinstance(claim, dict):                            # three long lines and two under them still end above the footer
        room = end - y - 66 - 38 - round(n("dek") * ((o.get("dek") or {}).get("size") or 44) * 1.2)
        big = claim.get("size") or 96
        claim["size"] = big if big <= 96 or big >= 118 and big * n("claim") <= room else 96          # the ladder: a heading, or a hero of 118 and more
    for k, size, gap in (("label", 28, 32), ("claim", 96, 38), ("dek", 44, 0)):
        b = o.get(k)
        if not isinstance(b, dict) or not b.get("lines") and not b.get("text"):
            continue
        b.update(x=72, y=y, w=936, ink="type_soft" if k == "label" else "type")
        b.pop("plate", None)
        y += round(len(b.get("lines") or [1]) * (b.get("size") or size) * (1.0 if k == "claim" else 1.2)) + gap


def add(app, name, publisher, aliases=(), at=None):
    """the icon on the company's own page of the app store. The page must be published by the company"""
    import datetime
    import io
    import urllib.request
    from PIL import Image
    page = f"https://play.google.com/store/apps/details?id={app}&hl=en&gl=IN"
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read()  # noqa: E731
    text = get(page).decode("utf-8", "ignore")
    by = html.unescape((re.search(r'/store/apps/dev[^"]*"[^>]*><span>([^<]+)', text) or [0, ""])[1])
    if key(by) != key(publisher):
        raise SystemExit(f"{app} is published by {by or 'nobody named'}, not {publisher}: nothing is saved")
    src = re.search(r'og:image" content="([^"]+)', text)[1].split("=s0")[0] + "=s1024"
    data = get(src)
    return keep(data, Image.open(io.BytesIO(data)), name, publisher, by, page, src, aliases, at or datetime.date.today().isoformat())


def keep(data, im, name, publisher, by, page, src, aliases, at):
    SHELF.mkdir(parents=True, exist_ok=True)
    file = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + ".png"
    (SHELF / file).write_bytes(data)
    small = im.convert("RGBA").resize((64, 64))
    edge = [small.getpixel((x, 3)) for x in range(8, 56)]
    row = {"name": name, "aliases": list(aliases), "file": file, "sha256": hashlib.sha256(data).hexdigest(), "width": im.width, "kind": "app icon", "pale": all(p[3] < 40 or min(p[:3]) > 235 for p in edge),
           "page": page, "src": src, "published_by": by, "publishers": [publisher], "fetched": at}
    (SHELF / "marks.json").write_text(json.dumps({"note": "Real marks of companies the posts are about, from the companies' own pages. Never redrawn, never sent to an image model, never on the end card (engine/marks.py).",
                                                  "marks": [m for m in book() if m["name"] != name] + [row]}, indent=1, ensure_ascii=False) + "\n")
    return row


def main(argv):
    if argv[:1] == ["add"]:
        get = lambda k: argv[argv.index(k) + 1] if k in argv else ""  # noqa: E731
        print(json.dumps(add(argv[1], get("--name"), get("--publisher"), [x for x in get("--aliases").split("|") if x]), indent=1, ensure_ascii=False))
        return 0
    bad = [x for m in book() for x in sound(m)]
    print("\n".join(bad) or f"✓ {len(book())} marks, each from its company's own page")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) if len(sys.argv) > 1 else __doc__)
