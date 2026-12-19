"""Writes poster.html for evening-2026-11-29-cover: the tarnished brass temple-jewellery peacock bowing its neck (gold that fell)
to drop one sapphire into a tiny jeweller's raised hand (the rise). Geometry is computed here (tapered neck, feather fan,
granulation beads) and written out as static SVG, so the page itself has no script maths and nothing random.
Run: python3 studio/posters/evening-2026-11-29-cover/recipes/make_html.py   (colours: color.json tokens only)"""
import math
from pathlib import Path

D = Path(__file__).resolve().parent.parent
f2 = lambda v: f"{v:.1f}"

# ---- colour tokens (color.json) ----
SKY0, SKY1, VEL, NIGHT_INK = "#0A1A14", "#12291F", "#183526", "#0C1A14"
M0, M1, M2, M3, M4, M5 = "#3A3018", "#6E5C2C", "#B59D5C", "#CDBE8E", "#DCCFA6", "#E6DBB8"
G0, G1, G2, G3, G4 = "#0F1F5C", "#2C47C8", "#5A7BFF", "#AFC0FF", "#E8EDFF"
TYPE, SOFT, ACC_HI = "#EEF2EC", "#A9BBB0", "#8FA6FF"
PLATE = "rgba(10,26,20,0.62)"


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def bez_d(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(3 * u * u * (b - a) + 6 * u * t * (c - b) + 3 * t * t * (d - c) for a, b, c, d in zip(p0, p1, p2, p3))


def tube(P, w0, w1, n=40):
    """closed path of a tapered tube along a cubic; returns (path d, centre points, normals, widths)"""
    L, R, cs = [], [], []
    for i in range(n + 1):
        t = i / n
        x, y = bez(*P, t); dx, dy = bez_d(*P, t); m = math.hypot(dx, dy)
        nx, ny = -dy / m, dx / m
        w = (w0 + (w1 - w0) * (t ** 0.8)) / 2
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w)); cs.append((x, y, nx, ny, w))
    pts = L + R[::-1]
    return "M" + " L".join(f"{f2(a)},{f2(b)}" for a, b in pts) + " Z", cs


# ================= peacock geometry =================
BODY = (842, 600)
NECK = ((752, 560), (650, 520), (470, 600), (452, 772))
neck_d, neck_cs = tube(NECK, 92, 44)
HEAD = (452, 800)
BEAK_TIP = (431, 866)
STAR = (424, 900)

svg = []
A = svg.append

# ---- defs ----
A(f"""<defs>
  <linearGradient id="brass" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{M3}"/><stop offset="0.38" stop-color="{M2}"/><stop offset="0.78" stop-color="{M1}"/><stop offset="1" stop-color="{M0}"/>
  </linearGradient>
  <linearGradient id="brassNeck" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0" stop-color="{M2}"/><stop offset="0.55" stop-color="{M2}"/><stop offset="1" stop-color="{M1}"/>
  </linearGradient>
  <linearGradient id="quill" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{M1}"/><stop offset="1" stop-color="{M0}"/>
  </linearGradient>
  <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{G3}" stop-opacity="0.85"/><stop offset="0.25" stop-color="{G2}" stop-opacity="0.45"/>
    <stop offset="0.6" stop-color="{G1}" stop-opacity="0.16"/><stop offset="1" stop-color="{G1}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="bounce" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{G2}" stop-opacity="0.55"/><stop offset="1" stop-color="{G2}" stop-opacity="0"/>
  </radialGradient>
  <filter id="tarnish" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="0.018 0.026" numOctaves="4" seed="29" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 2.2 -1.12" result="m"/>
    <feFlood flood-color="{M0}" result="c"/>
    <feComposite in="c" in2="m" operator="in" result="spots"/>
    <feComposite in="spots" in2="SourceAlpha" operator="in" result="spots2"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" result="g"/>
    <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 2.4 -1.25" result="gm"/>
    <feFlood flood-color="{NIGHT_INK}" result="gc"/>
    <feComposite in="gc" in2="gm" operator="in" result="grit"/>
    <feComposite in="grit" in2="SourceAlpha" operator="in" result="grit2"/>
    <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="spots2"/><feMergeNode in="grit2"/></feMerge>
  </filter>
  <filter id="brush" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="11" result="t"/>
    <feDisplacementMap in="SourceGraphic" in2="t" scale="7" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="soft"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="softer"><feGaussianBlur stdDeviation="16"/></filter>
</defs>""")

# ---- tail fan (behind everything of the bird) ----
FC = (968, 560)
fan = ['<g id="fan" filter="url(#tarnish)">']
for row, (R, n, a0, a1, op) in enumerate(((520, 13, -134, 22, 1.0), (360, 12, -128, 16, 1.0))):
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + (0.5 if row else 0)) / (n - 1 + (1 if row else 0)))
        ux, uy = math.cos(a), math.sin(a)
        tip = (FC[0] + ux * R, FC[1] + uy * R)
        base = (FC[0] + ux * 90, FC[1] + uy * 90)
        nx, ny = -uy, ux
        # vane: leaf from base to tip, widest near the eye
        we = 44 if row == 0 else 34
        e = (FC[0] + ux * R * 0.84, FC[1] + uy * R * 0.84)
        m1 = (FC[0] + ux * R * 0.45, FC[1] + uy * R * 0.45)
        vane = (f"M{f2(base[0])},{f2(base[1])} Q{f2(m1[0] + nx * we * 0.7)},{f2(m1[1] + ny * we * 0.7)} {f2(e[0] + nx * we)},{f2(e[1] + ny * we)} "
                f"Q{f2(tip[0] + nx * 12)},{f2(tip[1] + ny * 12)} {f2(tip[0])},{f2(tip[1])} "
                f"Q{f2(tip[0] - nx * 12)},{f2(tip[1] - ny * 12)} {f2(e[0] - nx * we)},{f2(e[1] - ny * we)} "
                f"Q{f2(m1[0] - nx * we * 0.7)},{f2(m1[1] - ny * we * 0.7)} {f2(base[0])},{f2(base[1])} Z")
        fill = M1 if row == 0 else M2
        fan.append(f'<path d="{vane}" fill="{fill}" stroke="{M0}" stroke-width="3"/>')
        # barbs: fine engraved lines
        for k in range(1, 9):
            t = 0.2 + 0.075 * k
            px, py = FC[0] + ux * R * t, FC[1] + uy * R * t
            ww = we * (0.45 + 0.5 * t)
            fan.append(f'<path d="M{f2(px + nx * ww * 0.15)},{f2(py + ny * ww * 0.15)} l{f2(nx * ww * 0.6 + ux * 14)},{f2(ny * ww * 0.6 + uy * 14)} '
                       f'M{f2(px - nx * ww * 0.15)},{f2(py - ny * ww * 0.15)} l{f2(-nx * ww * 0.6 + ux * 14)},{f2(-ny * ww * 0.6 + uy * 14)}" '
                       f'stroke="{M0}" stroke-width="2" opacity="0.7" fill="none"/>')
        fan.append(f'<line x1="{f2(base[0])}" y1="{f2(base[1])}" x2="{f2(tip[0])}" y2="{f2(tip[1])}" stroke="{M3 if row else M2}" stroke-width="3" opacity="0.8"/>')
        # the eye: an EMPTY stone setting (the gem is gone), ringed with granulation
        ang = math.degrees(a) + 90
        er = 30 if row == 0 else 24
        fan.append(f'<g transform="translate({f2(e[0])} {f2(e[1])}) rotate({f2(ang)})">'
                   f'<ellipse rx="{er}" ry="{er * 1.28:.1f}" fill="{M2}" stroke="{M0}" stroke-width="4"/>'
                   f'<ellipse rx="{er * 0.62:.1f}" ry="{er * 0.8:.1f}" fill="{M0}"/>'
                   f'<ellipse rx="{er * 0.36:.1f}" ry="{er * 0.47:.1f}" fill="{NIGHT_INK}"/>'
                   f'<path d="M{-er * 0.42:.1f},{-er * 0.4:.1f} q{er * 0.2:.1f},{-er * 0.25:.1f} {er * 0.5:.1f},{-er * 0.2:.1f}" stroke="{M1}" stroke-width="3" fill="none"/>')
        for b in range(14):
            bb = 2 * math.pi * b / 14
            fan.append(f'<circle cx="{er * 1.0 * math.cos(bb):.1f}" cy="{er * 1.28 * math.sin(bb):.1f}" r="3.6" fill="{M3}" stroke="{M0}" stroke-width="1.2"/>')
        fan.append('</g>')
fan.append('</g>')
A("\n".join(fan))
# the fan's hub: a beaded brass rosette that hides where the quills meet
hub = [f'<g filter="url(#tarnish)"><circle cx="{FC[0]}" cy="{FC[1]}" r="128" fill="{M1}" stroke="{M0}" stroke-width="5"/>'
       f'<circle cx="{FC[0]}" cy="{FC[1]}" r="96" fill="none" stroke="{M0}" stroke-width="3"/></g>']
for b in range(30):
    bb = 2 * math.pi * b / 30
    hub.append(f'<circle cx="{FC[0] + 112 * math.cos(bb):.1f}" cy="{FC[1] + 112 * math.sin(bb):.1f}" r="4.4" fill="{M3}" stroke="{M0}" stroke-width="1.3"/>')
A("\n".join(hub))

# ---- legs (long storybook legs, planted on the hill) ----
A(f"""<g stroke="{M1}" stroke-linecap="round" stroke-linejoin="round" fill="none" filter="url(#tarnish)">
  <path d="M818,684 L792,880 L812,1066" stroke-width="15"/>
  <path d="M880,676 L902,872 L884,1076" stroke-width="15"/>
  <path d="M812,1066 l-34,10 M812,1066 l-4,16 M812,1066 l26,8 M884,1076 l-32,8 M884,1076 l4,15 M884,1076 l30,4" stroke-width="9"/>
</g>
<g fill="{M3}" opacity="0.8"><circle cx="792" cy="880" r="7"/><circle cx="902" cy="872" r="7"/></g>""")

# ---- body ----
A(f"""<g filter="url(#tarnish)">
  <ellipse cx="{BODY[0]}" cy="{BODY[1]}" rx="168" ry="112" transform="rotate(-24 {BODY[0]} {BODY[1]})" fill="url(#brass)" stroke="{M0}" stroke-width="5"/>
  <path d="M752,560 C780,500 900,470 990,520 C1010,560 990,640 930,680 C880,700 790,690 752,640 Z" fill="{M1}" stroke="{M0}" stroke-width="4"/>
</g>""")
# scale rows on the breast + wing (engraved arcs)
sc = ['<g fill="none" stroke-linecap="round">']
for r_i, (y0, x0, x1, step, col) in enumerate(((540, 720, 860, 26, M0), (575, 712, 880, 26, M0), (610, 716, 860, 26, M0),
                                               (645, 740, 830, 26, M0))):
    for x in range(x0, x1, step):
        xx = x + (13 if r_i % 2 else 0)
        sc.append(f'<path d="M{xx - 12},{y0 - 0.25 * (xx - 720)} q12,16 24,0" stroke="{col}" stroke-width="3" opacity="0.65"/>')
for k in range(7):  # wing primaries: long engraved lines with beads
    y = 548 + k * 18
    sc.append(f'<path d="M800,{y} C860,{y - 26} 930,{y - 30} 1000,{y - 10 + k * 4}" stroke="{M0}" stroke-width="3" opacity="0.7"/>')
sc.append('</g>')
A("\n".join(sc))

# ---- neck: tapered tube, collar of beads, a band every so often (temple-jewellery granulation) ----
A(f'<g filter="url(#tarnish)"><path d="{neck_d}" fill="url(#brassNeck)" stroke="{M0}" stroke-width="5" stroke-linejoin="round"/></g>')
nb = ['<g>']
for i, (x, y, nx, ny, w) in enumerate(neck_cs):
    if i % 3 == 0 and 2 < i < 38:
        nb.append(f'<circle cx="{f2(x + nx * (w - 7))}" cy="{f2(y + ny * (w - 7))}" r="4.2" fill="{M3}" stroke="{M0}" stroke-width="1.3"/>')
    if i in (6, 14, 22, 30):
        nb.append(f'<line x1="{f2(x + nx * w)}" y1="{f2(y + ny * w)}" x2="{f2(x - nx * w)}" y2="{f2(y - ny * w)}" stroke="{M0}" stroke-width="5"/>')
        nb.append(f'<line x1="{f2(x + nx * w + 6 * ny)}" y1="{f2(y + ny * w - 6 * nx)}" x2="{f2(x - nx * w + 6 * ny)}" y2="{f2(y - ny * w - 6 * nx)}" stroke="{M3}" stroke-width="2" opacity="0.8"/>')
nb.append('</g>')
A("\n".join(nb))
# sapphire bounce light on the underside of the neck + head (lit from the stone below)
bl = [f'<g opacity="0.95" style="mix-blend-mode:screen">']
for i, (x, y, nx, ny, w) in enumerate(neck_cs):
    if i > 18:
        k = (i - 18) / 22
        bl.append(f'<circle cx="{f2(x - nx * (w - 4))}" cy="{f2(y - ny * (w - 4))}" r="{f2(4 + 5 * k)}" fill="{G2}" opacity="{0.15 + 0.45 * k:.2f}" filter="url(#soft)"/>')
bl.append('</g>')
A("\n".join(bl))

# ---- head, crest, eye, beak ----
A(f"""<g filter="url(#tarnish)">
  <path d="M424,770 C430,748 466,742 482,764 C494,782 486,820 468,842 C458,856 444,860 436,850 C424,834 418,792 424,770 Z" fill="url(#brass)" stroke="{M0}" stroke-width="5"/>
  <path d="M436,846 L{BEAK_TIP[0]},{BEAK_TIP[1]} L452,850 Z" fill="{M3}" stroke="{M0}" stroke-width="3" stroke-linejoin="round"/>
</g>
<g stroke="{M2}" stroke-width="3.5" stroke-linecap="round">
  <path d="M470,752 L502,712"/><path d="M476,758 L516,726"/><path d="M480,766 L526,744"/>
</g>
<g fill="{M3}" stroke="{M0}" stroke-width="2"><circle cx="502" cy="712" r="7"/><circle cx="516" cy="726" r="7"/><circle cx="526" cy="744" r="7"/></g>
<circle cx="448" cy="790" r="8" fill="{M3}" stroke="{M0}" stroke-width="2.5"/>
<circle cx="447" cy="791" r="4.6" fill="{NIGHT_INK}"/>
<path d="M432,812 q10,8 26,4" stroke="{M0}" stroke-width="3" fill="none"/>
<ellipse cx="440" cy="846" rx="26" ry="16" fill="url(#bounce)" style="mix-blend-mode:screen"/>""")

# ---- the rising trail: dry-brush strands sweeping up from the hill to the stone ----
tr = [f'<g filter="url(#brush)" fill="none" stroke-linecap="round">']
P0, P1, P2, P3 = (214, 1046), (250, 1000), (330, 900), STAR
for s in range(16):
    off = (s - 7.5) * 1.9
    wdt = 1.6 + (s % 4) * 0.9
    col = (G1, G2, G3, G2)[s % 4]
    op = 0.25 + 0.5 * ((s * 7) % 11) / 10
    pts = []
    for i in range(30):
        t = i / 29
        x, y = bez(P0, P1, P2, P3, t)
        dx, dy = bez_d(P0, P1, P2, P3, t); m = math.hypot(dx, dy)
        sp = off * math.sin(math.pi * min(t * 1.15, 1.0)) ** 0.8   # pinched at the hill, fullest mid-climb, gathered into the stone
        pts.append((x - dy / m * sp, y + dx / m * sp))
    t0 = ((s * 5) % 7) / 18
    pts = pts[int(t0 * 29):]
    op = op * 0.8
    tr.append(f'<path d="M' + " L".join(f"{f2(a)},{f2(b)}" for a, b in pts) + f'" stroke="{col}" stroke-width="{wdt:.1f}" opacity="{op:.2f}"/>')
tr.append('</g>')
A("\n".join(tr))

# ---- the jeweller: a tiny figure on the crest, arm raised, the stone landing in the hand ----
FX, FY = 392, 1032
A(f"""<g id="jeweller">
  <ellipse cx="{FX}" cy="{FY + 4}" rx="30" ry="6" fill="{NIGHT_INK}" opacity="0.7"/>
  <path d="M{FX - 7},{FY} L{FX - 5},{FY - 32} L{FX + 5},{FY - 32} L{FX + 8},{FY} Z" fill="{NIGHT_INK}"/>
  <path d="M{FX - 17},{FY - 30} C{FX - 15},{FY - 58} {FX - 12},{FY - 74} {FX},{FY - 78} C{FX + 12},{FY - 74} {FX + 15},{FY - 58} {FX + 17},{FY - 30} Z" fill="{SOFT}" stroke="{NIGHT_INK}" stroke-width="2"/>
  <path d="M{FX - 4},{FY - 76} C{FX + 6},{FY - 70} {FX + 10},{FY - 52} {FX + 16},{FY - 32}" stroke="{G3}" stroke-width="3" fill="none" opacity="0.85"/>
  <path d="M{FX + 8},{FY - 70} C{FX + 16},{FY - 86} {FX + 22},{FY - 104} {STAR[0] + 6},{STAR[1] + 16}" stroke="{SOFT}" stroke-width="8" stroke-linecap="round" fill="none"/>
  <path d="M{FX - 10},{FY - 66} C{FX - 18},{FY - 56} {FX - 20},{FY - 46} {FX - 16},{FY - 40}" stroke="{SOFT}" stroke-width="7" stroke-linecap="round" fill="none"/>
  <circle cx="{FX + 1}" cy="{FY - 90}" r="11" fill="#3F4A3A" stroke="{NIGHT_INK}" stroke-width="2"/>
  <path d="M{FX - 10},{FY - 92} C{FX - 9},{FY - 104} {FX + 9},{FY - 105} {FX + 12},{FY - 92} C{FX + 6},{FY - 97} {FX - 4},{FY - 97} {FX - 10},{FY - 92} Z" fill="{NIGHT_INK}"/>
  <path d="M{FX + 2},{FY} L{FX + 1},{FY - 32}" stroke="{SKY1}" stroke-width="2"/>
  <path d="M{FX - 7},{FY - 98} C{FX - 2},{FY - 103} {FX + 7},{FY - 102} {FX + 11},{FY - 94}" stroke="{G3}" stroke-width="3" stroke-linecap="round" fill="none"/>
  <circle cx="{STAR[0] + 6}" cy="{STAR[1] + 17}" r="5" fill="{NIGHT_INK}"/>
</g>""")

# ---- the sapphire: halo, rays, cut stone ----
sx, sy = STAR
A(f"""<g id="sapphire">
  <circle cx="{sx}" cy="{sy}" r="120" fill="url(#halo)"/>
  <path d="M{sx},{sy - 62} L{sx + 4},{sy - 4} L{sx + 40},{sy} L{sx + 4},{sy + 4} L{sx},{sy + 46} L{sx - 4},{sy + 4} L{sx - 40},{sy} L{sx - 4},{sy - 4} Z" fill="{G4}"/>
  <g transform="translate({sx} {sy}) rotate(45)"><path d="M0,-22 L2,-2 L22,0 L2,2 L0,22 L-2,2 L-22,0 L-2,-2 Z" fill="{G3}" opacity="0.8"/></g>
  <path d="M{sx - 13},{sy - 4} L{sx - 7},{sy - 12} L{sx + 7},{sy - 12} L{sx + 13},{sy - 4} L{sx},{sy + 13} Z" fill="{G2}" stroke="{G0}" stroke-width="1.6" stroke-linejoin="round"/>
  <path d="M{sx - 13},{sy - 4} L{sx + 13},{sy - 4} M{sx - 7},{sy - 12} L{sx - 4},{sy - 4} L{sx},{sy + 13} L{sx + 4},{sy - 4} L{sx + 7},{sy - 12}" stroke="{G1}" stroke-width="1.2" fill="none"/>
  <path d="M{sx - 6},{sy - 10} L{sx - 2},{sy - 5}" stroke="{G4}" stroke-width="2"/>
</g>""")

SVG = "\n".join(svg)

HTML = f"""<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="/engine/runtime/fonts/library.css">
<script src="/engine/runtime/poster-kit.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:{SKY0}}}
.stage{{position:relative;width:1080px;height:1350px;overflow:hidden;background:{SKY0};font-family:'Inter',Arial,sans-serif}}
.layer{{position:absolute;left:0;top:0;width:1080px;height:1350px}}
.t{{position:absolute;white-space:nowrap;line-height:1;font-family:'DM Serif Display','Inter',Georgia,serif;font-weight:400;color:{TYPE};
   text-shadow:0 3px 26px {PLATE},0 1px 2px {PLATE}}}
.t span{{display:block;line-height:1.0}}
.brass{{color:{M3}}}
.tk{{position:absolute;left:72px;font:600 28px/1 'Inter',Arial,sans-serif;color:{SOFT};white-space:nowrap}}
.sap{{color:{ACC_HI}}}
</style></head>
<body><div class="stage">
  <img class="layer" src="build/ground.png" alt="">
  <svg class="layer" viewBox="0 0 1080 1350" xmlns="http://www.w3.org/2000/svg">
<defs><radialGradient id="moon" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#183526" stop-opacity="1"/><stop offset="0.6" stop-color="#183526" stop-opacity="0.7"/><stop offset="1" stop-color="#183526" stop-opacity="0"/></radialGradient><radialGradient id="nite" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#0F1F5C" stop-opacity="0.75"/><stop offset="0.6" stop-color="#0F1F5C" stop-opacity="0.45"/><stop offset="1" stop-color="#0F1F5C" stop-opacity="0"/></radialGradient></defs><circle cx="180" cy="300" r="560" fill="url(#nite)"/><circle cx="900" cy="640" r="560" fill="url(#moon)"/><circle cx="860" cy="560" r="620" fill="url(#moon)"/>
{SVG}
  </svg>
  <img class="layer" src="build/grain.png" alt="" style="mix-blend-mode:normal">
  <div class="t" id="title" data-t="headline" data-hero style="left:72px" data-cite="F1: gold ~30% off its Jan 2026 peak (Mint MCX + ET/Bloomberg 28 Nov) · F2: KALYANKJIL.NS 354.75 (27 May) → 659.5 (27 Nov) = +85.9% (Yahoo) + Mint 86%">
    <span id="l1">Gold fell</span><span id="l2"><span class="brass" style="display:inline">30%.</span></span>
  </div>
  <div class="t" id="title2" data-t="headline" style="left:72px" data-cite="F2: KALYANKJIL.NS +85.9% in six months, Yahoo closes 354.75 → 659.5 + Mint (86%)">
    <span id="l3"><span id="l3a" style="display:inline;font-size:96px;line-height:0.86">Kalyan Jewellers</span><br>rose <span class="sap" style="display:inline">86%.</span></span>
  </div>
  <div class="tk" id="ticker" data-t="kicker" data-cite="NSE symbol of Kalyan Jewellers India Ltd (KALYANKJIL; Yahoo KALYANKJIL.NS)">NSE: KALYANKJIL</div>
</div>
<script>
window.posterReady = async () => {{
  await PK.fonts();
  document.querySelector('#l3').style.fontSize='123px';
  PK.matchSize('#l1', '#l3'); PK.matchSize('#l2', '#l3');
  document.querySelector('#l2').style.display='block';document.querySelector('#l2').style.marginTop='46px';
  PK.capTop('#title', 150);
  document.querySelector('#l3').style.lineHeight='0.86'; PK.capTop('#title2', 1028);
  const tb=document.querySelector('#title').getBoundingClientRect(); document.querySelector('#ticker').style.top=(tb.bottom+36)+'px';
}};
</script>
</body></html>
"""
(D / "poster.html").write_text(HTML)
print("wrote", D / "poster.html", len(HTML) // 1024, "KB")
