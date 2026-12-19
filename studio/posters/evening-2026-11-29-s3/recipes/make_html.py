"""Writes poster.html for evening-2026-11-29-s3 (slide 3 art, signature-follow): the cover's tarnished-brass temple peacock,
now small and perched on the end of a jeweller's counter, tail hanging down, watching the tiny jeweller set the sapphire it
handed down into a necklace on a velvet bust; shoppers' silhouettes walk back in through the lit shop door. Upper left stays
dark and open for the slide's text; the floor's beaded brass threshold rail carries the follow footer (set in slides.html).
Geometry is computed here and written as static SVG (nothing random, no script maths in the page).
Run: python3 studio/posters/evening-2026-11-29-s3/recipes/make_html.py   (colours: color.json tokens only)"""
import math
from pathlib import Path

D = Path(__file__).resolve().parent.parent
f2 = lambda v: f"{v:.1f}"

# ---- colour tokens (studio/posters/evening-2026-11-29-s3/color.json) ----
BASE, VEL, NIGHT_INK, OLIVE = "#12291F", "#183526", "#0C1A14", "#3F4A3A"
M0, M1, M2, M3, M4, M5 = "#3A3018", "#6E5C2C", "#B59D5C", "#CDBE8E", "#DCCFA6", "#E6DBB8"
G0, G1, G2, G3, G4 = "#0F1F5C", "#2C47C8", "#5A7BFF", "#AFC0FF", "#E8EDFF"
INK, SOFT = "#EEF2EC", "#A9BBB0"
LAMP_A, LAMP_B = "rgba(181,157,92,0.45)", "rgba(181,157,92,0.18)"
GLINT_A, GLINT_B = "rgba(90,123,255,0.35)", "rgba(90,123,255,0.12)"

FLOOR = 1070          # floor line = the threshold rail (follow carrier) y
CTOP = 934            # counter top
svg = []
A = svg.append

A(f"""<defs>
  <linearGradient id="brass" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{M4}"/><stop offset="0.35" stop-color="{M3}"/><stop offset="0.75" stop-color="{M2}"/><stop offset="1" stop-color="{M1}"/>
  </linearGradient>
  <linearGradient id="counter" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{M1}"/><stop offset="1" stop-color="{M0}"/>
  </linearGradient>
  <linearGradient id="door" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{M1}"/><stop offset="0.6" stop-color="{M2}"/><stop offset="1" stop-color="{M3}"/>
  </linearGradient>
  <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{G3}" stop-opacity="0.9"/><stop offset="0.25" stop-color="{G2}" stop-opacity="0.45"/>
    <stop offset="0.6" stop-color="{G1}" stop-opacity="0.16"/><stop offset="1" stop-color="{G1}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="lampglow" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{M5}" stop-opacity="0.55"/><stop offset="0.35" stop-color="{M2}" stop-opacity="0.2"/><stop offset="1" stop-color="{M2}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="wall" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{M2}" stop-opacity="0.22"/><stop offset="1" stop-color="{M2}" stop-opacity="0"/>
  </radialGradient>
  <filter id="tarnish" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="0.03 0.04" numOctaves="4" seed="31" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 2.0 -1.15" result="m"/>
    <feFlood flood-color="{M0}" result="c"/>
    <feComposite in="c" in2="m" operator="in" result="spots"/>
    <feComposite in="spots" in2="SourceAlpha" operator="in" result="spots2"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" result="g"/>
    <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 2.4 -1.3" result="gm"/>
    <feFlood flood-color="{NIGHT_INK}" result="gc"/>
    <feComposite in="gc" in2="gm" operator="in" result="grit"/>
    <feComposite in="grit" in2="SourceAlpha" operator="in" result="grit2"/>
    <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="spots2"/><feMergeNode in="grit2"/></feMerge>
  </filter>
  <filter id="soft"><feGaussianBlur stdDeviation="5"/></filter>
  <filter id="softer"><feGaussianBlur stdDeviation="14"/></filter>
</defs>""")

# ---- back-wall lamp wash behind the shoppers + the hanging shop lamp over the counter ----
A(f'<ellipse cx="330" cy="985" rx="330" ry="170" fill="url(#wall)"/>')
A(f'<ellipse cx="800" cy="900" rx="300" ry="190" fill="url(#lampglow)" opacity="0.6"/>')
LX = 984
A(f"""<g id="lamp">
  <line x1="{LX}" y1="0" x2="{LX}" y2="640" stroke="{M1}" stroke-width="3"/>
  <circle cx="{LX}" cy="700" r="120" fill="url(#lampglow)"/>
  <path d="M{LX - 46},690 C{LX - 40},654 {LX - 18},640 {LX},640 C{LX + 18},640 {LX + 40},654 {LX + 46},690 Z" fill="{M2}" stroke="{M0}" stroke-width="3" filter="url(#tarnish)"/>
  <g fill="{M3}" stroke="{M0}" stroke-width="1.2">{''.join(f'<circle cx="{LX - 42 + 12 * i}" cy="692" r="3.4"/>' for i in range(8))}</g>
  <ellipse cx="{LX}" cy="694" rx="30" ry="7" fill="{M5}"/>
</g>""")

# ---- the shop door (cusped temple arch), lit from the street, and the light spill on the floor ----
DX0, DX1, DY = 54, 254, 846
arch = (f"M{DX0},{FLOOR} L{DX0},{DY + 70} C{DX0},{DY + 30} {DX0 + 40},{DY + 20} {DX0 + 50},{DY + 10} "
        f"C{DX0 + 66},{DY - 6} {DX0 + 80},{DY - 4} {(DX0 + DX1) / 2},{DY - 30} "
        f"C{DX1 - 80},{DY - 4} {DX1 - 66},{DY - 6} {DX1 - 50},{DY + 10} C{DX1 - 40},{DY + 20} {DX1},{DY + 30} {DX1},{DY + 70} L{DX1},{FLOOR} Z")
A(f'<path d="{arch}" fill="url(#door)" opacity="0.62"/>')
A(f'<path d="{arch}" fill="none" stroke="{M2}" stroke-width="6" filter="url(#tarnish)"/>')
# a small brass "Open" plaque hung inside the arch
OCX = (DX0 + DX1) / 2
A(f"""<g id="open-sign">
  <path d="M{OCX - 24},{DY + 4} L{OCX},{DY - 14} L{OCX + 24},{DY + 4}" stroke="{M1}" stroke-width="2" fill="none"/>
  <rect x="{OCX - 40}" y="{DY + 4}" width="80" height="32" rx="5" fill="{M0}" stroke="{M2}" stroke-width="2.5"/>
  <text x="{OCX}" y="{DY + 28}" text-anchor="middle" font-family="'Familjen Grotesk', Inter, Arial, sans-serif" font-weight="700" font-size="21" fill="{M4}" data-t="object">Open</text>
</g>""")
A(f'<path d="M{DX0},{FLOOR} L{DX1},{FLOOR} L{DX1 + 260},{FLOOR + 120} L{DX0 + 40},{FLOOR + 120} Z" fill="{LAMP_B}" filter="url(#softer)"/>')


# ---- shoppers: three silhouettes walking back in toward the counter (rim-lit by the sapphire side) ----
def walker(x, h, stride, bag=False, sari=False, head_tilt=0):
    s = h / 230.0
    y = FLOOR
    g = [f'<g transform="translate({x} {y}) scale({s:.3f})">']
    g.append(f'<ellipse cx="0" cy="2" rx="46" ry="6" fill="{NIGHT_INK}" opacity="0.7"/>')
    # legs (mid-stride)
    g.append(f'<path d="M-8,-104 L{-24 - stride},-4 M8,-104 L{20 + stride},-4" stroke="{NIGHT_INK}" stroke-width="20" stroke-linecap="round"/>')
    g.append(f'<path d="M{-30 - stride},-2 h20 M{16 + stride},-2 h22" stroke="{NIGHT_INK}" stroke-width="9" stroke-linecap="round"/>')
    if sari:
        g.append(f'<path d="M-24,-168 C-30,-120 -40,-60 {-34 - stride},-4 L{30 + stride},-4 C34,-60 26,-120 22,-168 Z" fill="{NIGHT_INK}"/>')
        g.append(f'<path d="M-22,-176 C-6,-150 14,-120 32,-78" stroke="{OLIVE}" stroke-width="6" fill="none" opacity="0.8"/>')
    # torso
    g.append(f'<path d="M-24,-180 C-26,-150 -22,-118 -16,-96 L16,-96 C22,-118 26,-150 24,-180 C14,-188 -14,-188 -24,-180 Z" fill="{NIGHT_INK}"/>')
    # arms swinging
    g.append(f'<path d="M-18,-176 L{-30 - stride * 0.6},-112 M18,-176 L{30 + stride * 0.6},-116" stroke="{NIGHT_INK}" stroke-width="13" stroke-linecap="round"/>')
    if bag:
        g.append(f'<g transform="translate({32 + stride * 0.6} -112)"><path d="M-8,0 C-8,-14 8,-14 8,0" stroke="{NIGHT_INK}" stroke-width="3" fill="none"/>'
                 f'<rect x="-18" y="0" width="36" height="40" rx="3" fill="{NIGHT_INK}"/><rect x="-18" y="0" width="36" height="40" rx="3" fill="none" stroke="{M1}" stroke-width="2"/></g>')
    # head
    g.append(f'<g transform="rotate({head_tilt} 0 -204)"><circle cx="0" cy="-206" r="21" fill="{NIGHT_INK}"/>'
             f'<path d="M-20,-214 C-10,-230 12,-232 22,-214" fill="{NIGHT_INK}"/></g>')
    # rim light on the side facing the counter (the sapphire / lamp side)
    g.append(f'<path d="M12,-223 A21,21 0 0 1 12,-189" stroke="{G3}" stroke-width="3" fill="none" stroke-linecap="round" opacity="0.7" transform="rotate({head_tilt} 0 -204)"/>'
             f'<path d="M23,-174 C25,-150 21,-118 16,-98" stroke="{G3}" stroke-width="3" fill="none" stroke-linecap="round" opacity="0.6"/>')
    g.append('</g>')
    return "\n".join(g)


A(walker(150, 178, 6, sari=True))              # in the doorway, against the street light
A(walker(318, 232, 14, bag=True, head_tilt=4))  # mid-stride
A(walker(452, 222, 10, head_tilt=8))             # nearly at the counter, looking at the bust

# ---- the counter: brass top, velvet front panel with beaded trim ----
CX0, CX1 = 560, 910
A(f"""<g id="counter">
  <rect x="{CX0}" y="{CTOP}" width="{CX1 - CX0}" height="{FLOOR - CTOP}" fill="{VEL}" stroke="{M0}" stroke-width="4"/>
  <rect x="{CX0 + 18}" y="{CTOP + 30}" width="{CX1 - CX0 - 36}" height="{FLOOR - CTOP - 48}" rx="6" fill="none" stroke="{M1}" stroke-width="3"/>
  <rect x="{CX0 - 14}" y="{CTOP - 14}" width="{CX1 - CX0 + 28}" height="18" rx="4" fill="url(#counter)" stroke="{M0}" stroke-width="3" filter="url(#tarnish)"/>
  <line x1="{CX0 - 10}" y1="{CTOP - 11}" x2="{CX1 + 10}" y2="{CTOP - 11}" stroke="{M3}" stroke-width="2" opacity="0.8"/>
</g>""")
A('<g fill="' + M2 + '" stroke="' + M0 + '" stroke-width="1.2">' +
  "".join(f'<circle cx="{CX0 + 30 + 20 * i}" cy="{CTOP + 16}" r="3.6"/>' for i in range((CX1 - CX0 - 50) // 20 + 1)) + '</g>')

# ---- the velvet jewellery bust on the counter, necklace draped, pendant setting at the front ----
BX = 790
A(f"""<g id="bust">
  <path d="M{BX - 62},{CTOP - 14} C{BX - 60},{CTOP - 50} {BX - 40},{CTOP - 70} {BX - 20},{CTOP - 84} L{BX - 16},{CTOP - 128}
           C{BX - 14},{CTOP - 136} {BX + 14},{CTOP - 136} {BX + 16},{CTOP - 128} L{BX + 20},{CTOP - 84}
           C{BX + 40},{CTOP - 70} {BX + 60},{CTOP - 50} {BX + 62},{CTOP - 14} Z" fill="{VEL}" stroke="{M0}" stroke-width="3"/>
  <ellipse cx="{BX}" cy="{CTOP - 130}" rx="17" ry="6" fill="{M1}"/>
</g>""")
neck = ['<g id="necklace">']
for i in range(17):  # beads draped as a U around the bust's neck
    t = i / 16
    ang = math.pi * (0.08 + 0.84 * t)
    x = BX - 30 * math.cos(ang)
    y = CTOP - 104 + 34 * math.sin(ang)
    neck.append(f'<circle cx="{f2(x)}" cy="{f2(y)}" r="{4.6 if i % 2 else 3.6}" fill="{M3 if i % 2 else M4}" stroke="{M0}" stroke-width="1.2"/>')
PX, PY = BX, CTOP - 58
neck.append(f'<path d="M{PX - 12},{PY - 14} L{PX + 12},{PY - 14} L{PX + 16},{PY + 4} L{PX},{PY + 22} L{PX - 16},{PY + 4} Z" fill="{M2}" stroke="{M0}" stroke-width="2.5" stroke-linejoin="round"/>')
for b in range(10):
    bb = 2 * math.pi * b / 10
    neck.append(f'<circle cx="{f2(PX + 15 * math.cos(bb))}" cy="{f2(PY + 2 + 15 * math.sin(bb))}" r="2.4" fill="{M4}" stroke="{M0}" stroke-width="0.8"/>')
neck.append('</g>')
A("\n".join(neck))
# the sapphire, half seated in the setting, lit
A(f"""<g id="sapphire">
  <circle cx="{PX}" cy="{PY}" r="110" fill="url(#halo)"/>
  <path d="M{PX},{PY - 44} L{PX + 3},{PY - 3} L{PX + 30},{PY} L{PX + 3},{PY + 3} L{PX},{PY + 34} L{PX - 3},{PY + 3} L{PX - 30},{PY} L{PX - 3},{PY - 3} Z" fill="{G4}" opacity="0.9"/>
  <path d="M{PX - 10},{PY - 3} L{PX - 5},{PY - 9} L{PX + 5},{PY - 9} L{PX + 10},{PY - 3} L{PX},{PY + 10} Z" fill="{G2}" stroke="{G0}" stroke-width="1.4" stroke-linejoin="round"/>
  <path d="M{PX - 10},{PY - 3} L{PX + 10},{PY - 3} M{PX - 5},{PY - 9} L{PX},{PY + 10} L{PX + 5},{PY - 9}" stroke="{G1}" stroke-width="1" fill="none"/>
</g>""")

# ---- the tiny jeweller behind the counter, leaning in with tweezers (the cover's figure: pale coat, cap) ----
JX = 676
A(f"""<g id="jeweller">
  <path d="M{JX - 34},{CTOP - 14} C{JX - 38},{CTOP - 60} {JX - 30},{CTOP - 100} {JX - 6},{CTOP - 116} C{JX + 14},{CTOP - 122} {JX + 34},{CTOP - 104} {JX + 40},{CTOP - 70} L{JX + 44},{CTOP - 14} Z"
        fill="{SOFT}" stroke="{NIGHT_INK}" stroke-width="2.5"/>
  <path d="M{JX + 4},{CTOP - 118} C{JX + 20},{CTOP - 104} {JX + 34},{CTOP - 80} {JX + 40},{CTOP - 40}" stroke="{G3}" stroke-width="3.5" fill="none" opacity="0.9"/>
  <path d="M{JX + 22},{CTOP - 98} C{JX + 50},{CTOP - 92} {JX + 76},{CTOP - 78} {PX - 40},{PY - 6}" stroke="{SOFT}" stroke-width="12" stroke-linecap="round" fill="none"/>
  <path d="M{JX + 22},{CTOP - 98} C{JX + 50},{CTOP - 92} {JX + 76},{CTOP - 78} {PX - 40},{PY - 6}" stroke="{G3}" stroke-width="3" fill="none" opacity="0.6" transform="translate(0 -5)"/>
  <circle cx="{PX - 38}" cy="{PY - 6}" r="6.5" fill="{OLIVE}" stroke="{NIGHT_INK}" stroke-width="1.5"/>
  <path d="M{PX - 34},{PY - 8} L{PX - 9},{PY - 2} M{PX - 34},{PY - 4} L{PX - 9},{PY}" stroke="{M4}" stroke-width="2" stroke-linecap="round"/>
  <circle cx="{JX + 16}" cy="{CTOP - 140}" r="18" fill="{OLIVE}" stroke="{NIGHT_INK}" stroke-width="2.5"/>
  <path d="M{JX - 2},{CTOP - 144} C{JX},{CTOP - 164} {JX + 30},{CTOP - 166} {JX + 34},{CTOP - 146} C{JX + 24},{CTOP - 152} {JX + 8},{CTOP - 152} {JX - 2},{CTOP - 144} Z" fill="{NIGHT_INK}"/>
  <path d="M{JX + 2},{CTOP - 156} C{JX + 10},{CTOP - 164} {JX + 24},{CTOP - 164} {JX + 32},{CTOP - 152}" stroke="{G3}" stroke-width="3" stroke-linecap="round" fill="none"/>
  <circle cx="{JX + 30}" cy="{CTOP - 140}" r="6" fill="{M3}" stroke="{NIGHT_INK}" stroke-width="2"/>
  <circle cx="{JX + 30}" cy="{CTOP - 140}" r="3" fill="{G3}"/>
</g>""")

# ---- the peacock, perched low on the counter's end: small, calm, brighter brass, tail hanging down ----
RUMP = (972, 900)
tail = ['<g id="tail" filter="url(#tarnish)">']
VANES = [(98, 380), (90, 368), (82, 350), (106, 352), (74, 318), (114, 312), (66, 268)]
LIT = {1, 3}   # two settings hold a stone again: the shine coming back
for i, (deg, R) in enumerate(VANES):
    a = math.radians(deg)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    base = (RUMP[0] + ux * 10, RUMP[1] + uy * 10)
    tip = (RUMP[0] + ux * R, RUMP[1] + uy * R)
    e = (RUMP[0] + ux * R * 0.84, RUMP[1] + uy * R * 0.84)
    m1 = (RUMP[0] + ux * R * 0.45, RUMP[1] + uy * R * 0.45)
    we = 26
    d = (f"M{f2(base[0])},{f2(base[1])} Q{f2(m1[0] + nx * we * 0.6)},{f2(m1[1] + ny * we * 0.6)} {f2(e[0] + nx * we)},{f2(e[1] + ny * we)} "
         f"Q{f2(tip[0] + nx * 8)},{f2(tip[1] + ny * 8)} {f2(tip[0])},{f2(tip[1])} "
         f"Q{f2(tip[0] - nx * 8)},{f2(tip[1] - ny * 8)} {f2(e[0] - nx * we)},{f2(e[1] - ny * we)} "
         f"Q{f2(m1[0] - nx * we * 0.6)},{f2(m1[1] - ny * we * 0.6)} {f2(base[0])},{f2(base[1])} Z")
    tail.append(f'<path d="{d}" fill="{M2 if i % 2 else M1}" stroke="{M0}" stroke-width="2.5"/>')
    tail.append(f'<line x1="{f2(base[0])}" y1="{f2(base[1])}" x2="{f2(tip[0])}" y2="{f2(tip[1])}" stroke="{M3}" stroke-width="2" opacity="0.8"/>')
    for k in range(1, 8):
        t = 0.22 + 0.08 * k
        px, py = RUMP[0] + ux * R * t, RUMP[1] + uy * R * t
        ww = we * (0.4 + 0.5 * t)
        tail.append(f'<path d="M{f2(px)},{f2(py)} l{f2(nx * ww * 0.6 + ux * 9)},{f2(ny * ww * 0.6 + uy * 9)} M{f2(px)},{f2(py)} l{f2(-nx * ww * 0.6 + ux * 9)},{f2(-ny * ww * 0.6 + uy * 9)}" '
                    f'stroke="{M0}" stroke-width="1.5" opacity="0.6" fill="none"/>')
    er = 16
    ang = deg - 90
    core = f'<ellipse rx="{er * 0.5:.1f}" ry="{er * 0.66:.1f}" fill="{G2}" stroke="{G0}" stroke-width="1.5"/><circle cx="-2" cy="-4" r="2.2" fill="{G4}"/>' if i in LIT \
        else f'<ellipse rx="{er * 0.5:.1f}" ry="{er * 0.66:.1f}" fill="{NIGHT_INK}"/>'
    tail.append(f'<g transform="translate({f2(e[0])} {f2(e[1])}) rotate({f2(ang)})"><ellipse rx="{er}" ry="{er * 1.28:.1f}" fill="{M3}" stroke="{M0}" stroke-width="2.5"/>'
                f'<ellipse rx="{er * 0.66:.1f}" ry="{er * 0.86:.1f}" fill="{M0}"/>{core}</g>')
    for b in range(10):
        bb = 2 * math.pi * b / 10
        cx = e[0] + er * 1.0 * math.cos(bb) * math.cos(math.radians(ang)) - er * 1.28 * math.sin(bb) * math.sin(math.radians(ang))
        cy = e[1] + er * 1.0 * math.cos(bb) * math.sin(math.radians(ang)) + er * 1.28 * math.sin(bb) * math.cos(math.radians(ang))
        tail.append(f'<circle cx="{f2(cx)}" cy="{f2(cy)}" r="2.4" fill="{M4}" stroke="{M0}" stroke-width="0.8"/>')
tail.append('</g>')
A("\n".join(tail))
for i, (deg, R) in enumerate(VANES):
    if i in LIT:
        a = math.radians(deg)
        A(f'<circle cx="{f2(RUMP[0] + math.cos(a) * R * 0.84)}" cy="{f2(RUMP[1] + math.sin(a) * R * 0.84)}" r="34" fill="url(#halo)" opacity="0.55"/>')

# feet gripping the counter's top rail
A(f"""<g stroke="{M1}" stroke-width="6" stroke-linecap="round" fill="none">
  <path d="M920,900 L914,{CTOP - 16}"/><path d="M948,904 L950,{CTOP - 16}"/>
  <path d="M914,{CTOP - 16} l-14,6 M914,{CTOP - 16} l2,10 M914,{CTOP - 16} l14,4 M950,{CTOP - 16} l-14,5 M950,{CTOP - 16} l2,10 M950,{CTOP - 16} l14,4" stroke-width="4"/>
</g>""")
# body (smaller than the cover's, sitting down, brighter brass)
A(f"""<g filter="url(#tarnish)">
  <ellipse cx="940" cy="868" rx="74" ry="50" transform="rotate(-14 940 868)" fill="url(#brass)" stroke="{M0}" stroke-width="3.5"/>
  <path d="M906,846 C930,822 990,820 1012,846 C1020,866 1008,894 980,906 C950,914 916,904 906,884 Z" fill="{M2}" stroke="{M0}" stroke-width="3"/>
</g>""")
sc = ['<g fill="none" stroke-linecap="round">']
for r_i, y0 in enumerate((852, 868, 884)):
    for x in range(916, 1000, 16):
        xx = x + (8 if r_i % 2 else 0)
        sc.append(f'<path d="M{xx - 7},{y0} q7,9 14,0" stroke="{M0}" stroke-width="2" opacity="0.6"/>')
sc.append('</g>')
A("\n".join(sc))


# neck: a short S rising from the breast, head bowed gently toward the bust (watching, not dropping)
def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def bez_d(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(3 * u * u * (b - a) + 6 * u * t * (c - b) + 3 * t * t * (d - c) for a, b, c, d in zip(p0, p1, p2, p3))


NECK = ((900, 856), (884, 820), (900, 780), (874, 752))
L, R, cs = [], [], []
for i in range(25):
    t = i / 24
    x, y = bez(*NECK, t); dx, dy = bez_d(*NECK, t); m = math.hypot(dx, dy)
    nx, ny = -dy / m, dx / m
    w = (34 + (20 - 34) * t) / 2
    L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w)); cs.append((x, y, nx, ny, w))
neck_d = "M" + " L".join(f"{f2(a)},{f2(b)}" for a, b in L + R[::-1]) + " Z"
A(f'<g filter="url(#tarnish)"><path d="{neck_d}" fill="url(#brass)" stroke="{M0}" stroke-width="3" stroke-linejoin="round"/></g>')
nb = []
for i, (x, y, nx, ny, w) in enumerate(cs):
    if i % 3 == 1 and i < 23:
        nb.append(f'<circle cx="{f2(x + nx * (w - 4))}" cy="{f2(y + ny * (w - 4))}" r="2.6" fill="{M4}" stroke="{M0}" stroke-width="0.9"/>')
    if i in (6, 14):
        nb.append(f'<line x1="{f2(x + nx * w)}" y1="{f2(y + ny * w)}" x2="{f2(x - nx * w)}" y2="{f2(y - ny * w)}" stroke="{M0}" stroke-width="3"/>')
A("<g>" + "".join(nb) + "</g>")
HX, HY = 866, 750
A(f"""<g filter="url(#tarnish)">
  <path d="M{HX - 4},{HY - 18} C{HX + 12},{HY - 24} {HX + 22},{HY - 8} {HX + 18},{HY + 6} C{HX + 14},{HY + 16} {HX - 2},{HY + 18} {HX - 12},{HY + 12} C{HX - 20},{HY + 4} {HX - 18},{HY - 12} {HX - 4},{HY - 18} Z" fill="url(#brass)" stroke="{M0}" stroke-width="3"/>
  <path d="M{HX - 14},{HY + 6} L{HX - 34},{HY + 18} L{HX - 12},{HY + 13} Z" fill="{M4}" stroke="{M0}" stroke-width="2" stroke-linejoin="round"/>
</g>
<g stroke="{M2}" stroke-width="2.5" stroke-linecap="round"><path d="M{HX + 2},{HY - 18} L{HX - 2},{HY - 44}"/><path d="M{HX + 8},{HY - 16} L{HX + 12},{HY - 42}"/><path d="M{HX + 13},{HY - 12} L{HX + 26},{HY - 34}"/></g>
<g fill="{M4}" stroke="{M0}" stroke-width="1.5"><circle cx="{HX - 2}" cy="{HY - 44}" r="5"/><circle cx="{HX + 12}" cy="{HY - 42}" r="5"/><circle cx="{HX + 26}" cy="{HY - 34}" r="5"/></g>
<path d="M{HX - 10},{HY - 3} q6,-6 12,0" stroke="{NIGHT_INK}" stroke-width="2.6" fill="none" stroke-linecap="round"/>
<path d="M{HX - 8},{HY + 8} q8,5 16,1" stroke="{M0}" stroke-width="2" fill="none"/>""")

# ---- the floor's beaded brass threshold rail (the follow footer's carrier; the line itself is set by slides.html) ----
A(f'<line x1="0" y1="{FLOOR}" x2="1080" y2="{FLOOR}" stroke="{M1}" stroke-width="5"/>')
A(f'<line x1="0" y1="{FLOOR - 2}" x2="1080" y2="{FLOOR - 2}" stroke="{M3}" stroke-width="1.5" opacity="0.6"/>')
A('<g fill="' + M2 + '" stroke="' + M0 + '" stroke-width="1">' + "".join(f'<circle cx="{9 + 18 * i}" cy="{FLOOR + 9}" r="3.2"/>' for i in range(60)) + '</g>')

SVG = "\n".join(svg)
HTML = f"""<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="/engine/runtime/fonts/library.css">
<script src="/engine/runtime/poster-kit.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:{BASE}}}
.stage{{position:relative;width:1080px;height:1350px;overflow:hidden;background:{BASE};font-family:'Inter',Arial,sans-serif}}
.layer{{position:absolute;left:0;top:0;width:1080px;height:1350px}}
</style></head>
<body><div class="stage">
  <img class="layer" src="build/ground.png" alt="">
  <svg class="layer" viewBox="0 0 1080 1350" xmlns="http://www.w3.org/2000/svg">
{SVG}
  </svg>
  <img class="layer" src="build/grain.png" alt="">
</div>
<script>
window.posterReady = async () => {{ await PK.fonts(); }};
</script>
</body></html>
"""
(D / "poster.html").write_text(HTML)
print("wrote", D / "poster.html", len(HTML) // 1024, "KB")
