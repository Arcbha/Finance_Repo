#!/usr/bin/env python3
"""Build studio/carousels/evening-2026-12-16/build/slides.html — slides 2–8 as grammar sections (#s2 … #s8).

Every section links engine/runtime/grammar.css and takes its colours from the colorist's color.json tokens:
  --g-ground, --g-ink (#14161F), --g-soft (#474B5A), --g-accent, --g-rule (rgba(20,22,31,0.16)).
Text never sits over the art: each section's art is a .g-pic zone and the words sit on the ground above it.
"""
import json, html, pathlib, re

ROOT = pathlib.Path("/home/runner/work/Finance_Repo/Finance_Repo")
SLUG = "evening-2026-12-16"
D = ROOT / "studio/carousels" / SLUG
OUT = D / "build" / "slides.html"
ART = "assets/seedream"


def mk(s):
    """**bold** → <b>, *^gain* → .g-up, *_loss* → .g-dn ; any other *accents* print plain (no literal asterisks)"""
    t = html.escape(s)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*_([^*]+)_\*", r"<span class=\"g-dn\">\1</span>", t)
    t = re.sub(r"\*\^([^*]+)\^\*", r"<span class=\"g-up\">\1</span>", t)
    # any leftover emphasis markers: print the words, drop the asterisks
    t = re.sub(r"\*([^*]+)\*", r"<b>\1</b>", t)
    return t.replace("*", "")


def cols(pal):
    return (f"--g-ground:{pal['ground']};--g-ink:#14161F;--g-soft:#474B5A;"
            f"--g-accent:{pal['accent']};--g-rule:rgba(20,22,31,0.16)")


def head(s, n, N, small=False):
    h = s["heading"]
    cls = "g-title m" if small or len(h) > 34 else "g-title"
    out = [f'<h1 class="{cls}">{mk(h)}</h1>']
    if s.get("dek"):
        out.append(f'<p class="g-dek">{mk(s["dek"])}</p>')
    return "".join(out)


def num_block(items):
    rows = []
    for it in items:
        rows.append(f'<div><div><span class="f">{mk(it.get("value",""))}</span>'
                    f'<p>{mk(it.get("text",""))}</p></div></div>')
    return '<div class="g-body g-num">' + "".join(rows) + "</div>"


def rows_block(rows):
    out = ['<div class="g-body g-rows">']
    for r in rows:
        out.append(f'<div><span>{mk(r.get("name",""))}</span><span class="v">{mk(r.get("value",""))}</span>'
                   f'<span class="c">{mk(r.get("change",""))}</span></div>')
    out.append("</div>")
    return "".join(out)


def bullets_block(items):
    return '<div class="g-body g-bul">' + "".join(f"<p>{mk(b)}</p>" for b in items) + "</div>"


def block(s):
    b = s.get("block")
    if b == "numbered":
        return num_block(s["items"])
    if b == "rows":
        return rows_block(s["rows"])
    if b == "bullets":
        return bullets_block(s["bullets"])
    if b == "para":
        body = [x for x in s["copy"] if x != s.get("heading")]
        return '<div class="g-body g-para"><p>' + "".join(mk(x) + " " for x in body) + "</p></div>"
    return ""


def foot(n, N):
    return (f'<div class="g-foot" style="background:var(--g-ground);margin:0 -20px;padding:12px 20px">'
            f'<span>{n:02d} / {N:02d}</span>'
            f'<span class="swipe" style="color:#474B5A">Swipe →</span></div>')


def section(n, s, N, extra=""):
    pal = s["palette"]
    body = block(s)
    return (f'<section class="g page" id="s{n}" style="{cols(pal)}">'
            f'<img class="g-pic top" src="../assets/seedream/slide-{n}.png" alt="">'
            f'<div class="g-text bottom"><div class="g-plate">{head(s, n, N)}{body}</div></div>'
            f'{foot(n, N)}{extra}</section>')


def build():
    spec = json.loads((D / "carousel.json").read_text())
    S = spec["slides"]
    N = len(S)
    parts = []
    # s2 numeral-bleed : art full bleed, words on their own butter plate at the foot
    n, s = 2, S[1]
    parts.append(
        f'<section class="g page" id="s2" style="{cols(s["palette"])}">'
        f'<img class="g-pic full" src="../assets/seedream/slide-2.png" alt="">'
        f'<div class="g-text bottom"><div class="g-plate">{head(s,n,N)}{block(s)}</div></div>'
        f'{foot(n,N)}</section>')
    # s3 stack-bottom + follow line (signature-follow)
    n, s = 3, S[2]
    parts.append(section(n, s, N,
        extra=f'<div class="ticket"><span class="g-follow">{mk(s["follow3"])}</span></div>')
)
    parts[-1] = parts[-1].replace('<img class="g-pic top" src="../assets/seedream/slide-3.png" alt="">',
        '<img class="g-pic top" style="top:124px;height:calc(52% - 124px)" src="../assets/seedream/slide-3.png" alt="">')
    parts[-1] = parts[-1].replace('<div class="g-text bottom">', '<div class="g-text bottom" style="bottom:206px">')
    # s4 stack-top-left : art at the foot, words up top
    n, s = 4, S[3]
    parts.append(section(n, s, N))
    # s5 quote-portrait : portrait art, words below
    n, s = 5, S[4]
    parts.append(section(n, s, N))
    # s6 magazine-columns : rows block
    n, s = 6, S[5]
    parts.append(section(n, s, N))
    # s7 cards-grid : bullets
    n, s = 7, S[6]
    parts.append(section(n, s, N))
    parts[-1] = parts[-1].replace('<img class="g-pic top" src="../assets/seedream/slide-7.png" alt="">',
        '<img class="g-pic top" style="top:124px;height:calc(52% - 124px)" src="../assets/seedream/slide-7.png" alt="">')
    # s8 end card : centred poster, editor logo mark
    n, s = 8, S[7]
    L = json.loads((ROOT / "engine/brand.json").read_text())["logo"]
    r = 48
    def logo_span(r):
        bg, ink = L.get("bg", "#000000"), L.get("ink", "#ffffff")
        lines = "<br>".join(html.escape(x) for x in L.get("lines", ["THE RUPEE", "MAGAZINE"]))
        return (f'<div style="flex:none;width:{2*r}px;height:{2*r}px;border-radius:50%;background:{bg};display:flex;'
                f'flex-direction:column;align-items:center;justify-content:center;gap:{r*0.34:.1f}px">'
                f'<span style="font-family:\'RM Logo\',serif;font-size:{r*0.5:.1f}px;line-height:1;color:{ink}">₹</span>'
                f'<span style="display:block;width:{r*1.3:.1f}px;height:{max(1.0,r*0.035):.1f}px;background:{ink}"></span>'
                f'<span style="font-family:\'RM Logo\',serif;font-size:{r*0.235:.1f}px;line-height:.98;text-align:center;'
                f'color:{ink}">{lines}</span></div>')
    parts.append(
        f'<section class="g page" id="s8" style="{cols(s["palette"])};text-align:center">'
        f'<img class="g-pic top" src="../assets/seedream/slide-8.png" alt="">'
        f'<div class="g-text" style="top:820px;left:72px;right:72px;align-items:center">'
        f'<h1 class="g-title m" style="text-align:center">{mk(s["line"])}</h1>'
        f'<p class="g-dek" style="text-align:center">{mk(s["cta"])}</p>'
        f'<div style="display:flex;align-items:center;gap:22px;margin-top:44px">{logo_span(r)}</div></div>'
        f'{foot(n,N)}</section>')

    F = "../../../../engine/runtime/fonts"
    doc = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>{html.escape(spec['title'])} · The Rupee Magazine</title>
<link rel="stylesheet" href="../../../../engine/runtime/grammar.css">
<style>
  @font-face{{font-family:Inter;src:url({F}/Inter-Variable.woff2) format('woff2');font-weight:100 900}}
  @font-face{{font-family:'RM Logo';src:url({F}/DMSerifDisplay.ttf)}}
  html,body{{margin:0;background:#111;}}
  .page{{display:block;}}
  .accent{{font-style:normal;color:var(--g-accent);}}
  .g-follow{{letter-spacing:0;}}
  .ticket{{position:absolute;left:72px;bottom:104px;max-width:780px;background:#FFF4D6;
    border:3px solid #1B44C2;padding:22px 30px;box-shadow:0 6px 0 #1B44C2;
    font-size:26px;font-weight:600;line-height:1.3;color:#B0142F;}}
  .ticket:before,.ticket:after{{content:"";position:absolute;width:26px;height:26px;border-radius:50%;
    background:#FDE6EA;top:50%;margin-top:-13px;}}
  .ticket:before{{left:-14px}} .ticket:after{{right:-14px}}
  .g-title+.g-dek{{margin-top:24px;}}
  .g-num .f{{margin-bottom:32px;display:block;}}
  .g-num p{{margin-top:0;}}
</style>
{''.join(parts)}
<script>
  const pages=[...document.querySelectorAll('.page')];
  function show(n){{ pages.forEach(p=>{{ p.hidden = p.id !== 's'+n; p.style.display = p.hidden ? 'none' : 'block'; if(!p.hidden) window.scrollTo(0,0); }}); }}
</script>
</html>
"""
    OUT.write_text(doc)
    print("wrote", OUT, len(doc))


if __name__ == "__main__":
    build()
