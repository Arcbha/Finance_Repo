#!/usr/bin/env python3
"""Build studio/carousels/postmarket-2026-12-16/build/slides.html — slides 2–4 as grammar sections (#s2 … #s4).

Every section links engine/runtime/grammar.css and takes its colours from the colorist's color.json tokens:
  --g-ground (#F5EAE7), --g-ink (#22171B), --g-soft (#5E4D51), --g-accent (#D2402F), --g-rule (hairline rgba(34,23,27,0.16)).
Text never sits over the art: each section's art is a .g-pic zone and the words sit on the ground above/below it.
"""
import json, html, pathlib, re

ROOT = pathlib.Path("/home/runner/work/Finance_Repo/Finance_Repo")
SLUG = "postmarket-2026-12-16"
D = ROOT / "studio/carousels" / SLUG
OUT = D / "build" / "slides.html"


def mk(s):
    """**bold** → <b>, *_loss_* → .g-dn, *^gain^* → .g-up ; any other *accents* print plain"""
    t = html.escape(s)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*_([^*]+)_\*", r'<span class="g-dn">\1</span>', t)
    t = re.sub(r"\*\^([^*]+)\^\*", r'<span class="g-up">\1</span>', t)
    t = re.sub(r"\*([^*]+)\*", r"<b>\1</b>", t)
    return t.replace("*", "")


def cols(pal):
    return (f"--g-ground:{pal['ground']};--g-ink:#22171B;--g-soft:#5E4D51;"
            f"--g-accent:{pal['accent']};--g-rule:rgba(34,23,27,0.16)")


def head(s):
    h = s["heading"]
    cls = "g-title m" if len(h) > 34 else "g-title"
    out = [f'<h1 class="{cls}">{mk(h)}</h1>']
    if s.get("dek"):
        out.append(f'<p class="g-dek">{mk(s["dek"])}</p>')
    return "".join(out)


def rows_block(rows):
    out = ['<div class="g-body g-rows">']
    for r in rows:
        out.append(f'<div><span>{mk(r.get("name",""))}</span><span class="v">{mk(r.get("value",""))}</span>'
                   f'<span class="c">{mk(r.get("change",""))}</span></div>')
    out.append("</div>")
    return "".join(out)


def bullets_block(items):
    return '<div class="g-body g-bul">' + "".join(f"<p>{mk(b)}</p>" for b in items) + "</div>"


def numbered_block(items):
    out = ['<div class="g-body g-num">']
    for it in items:
        if isinstance(it, dict):
            out.append(f'<div><div><span class="f">{mk(it.get("value",""))}</span>'
                       f'<p>{mk(it.get("text",""))}</p></div></div>')
        else:
            out.append(f'<div><div><p>{mk(it)}</p></div></div>')
    out.append("</div>")
    return "".join(out)


def block(s):
    b = s.get("block")
    if b == "rows":
        return rows_block(s["rows"])
    if b == "bullets":
        return bullets_block(s["bullets"])
    if b == "numbered":
        return numbered_block(s["items"])
    return ""


def foot(n, N):
    return (f'<div class="g-foot" style="background:var(--g-ground);margin:0 -20px;padding:12px 20px">'
            f'<span>{n:02d} / {N:02d}</span>'
            f'<span class="swipe" style="color:#5E4D51">Swipe →</span></div>')


def build():
    spec = json.loads((D / "carousel.json").read_text())
    S = spec["slides"]
    N = len(S)
    parts = []

    # s2 split-horizontal (rows): art band on top, text zone at the foot on the ground plate
    n, s = 2, S[1]
    parts.append(
        f'<section class="g page" id="s2" style="{cols(s["palette"])}">'
        f'<img class="g-pic top" src="../assets/seedream/postmarket-2026-12-16-s2.png" alt="">'
        f'<div class="g-text bottom"><div class="g-plate">{head(s)}{block(s)}</div></div>'
        f'{foot(n, N)}</section>')

    # s3 split-vertical (bullets): text column left, picture zone right, follow line under the bullets
    n, s = 3, S[2]
    parts.append(
        f'<section class="g page" id="s3" style="{cols(s["palette"])}">'
        f'<img class="g-pic right" style="height:560px;object-fit:cover" src="../assets/seedream/postmarket-2026-12-16-s3.png" alt="">'
        f'<div class="g-text half" style="width:540px;top:136px"><div class="g-plate" style="padding:28px 34px">{head(s)}{block(s)}'
        f'</div></div>'
        f'<div class="g-foot" style="background:var(--g-ground);margin:0 -20px;top:1090px;padding:16px 20px;z-index:2;display:block">'
        f'<div style="font-size:20px">{n:02d} / {N:02d}</div>'
        f'<div style="margin-top:26px;width:470px;font-weight:800;font-size:34px;letter-spacing:0;color:#AE2A20">{mk(s["follow3"]).split(".")[0]}</div></div>'
        f'</section>')

    # s4 split-horizontal (rows): art band on top, rows at the foot
    n, s = 4, S[3]
    parts.append(
        f'<section class="g page" id="s4" style="{cols(s["palette"])}">'
        f'<img class="g-pic top" src="../assets/seedream/postmarket-2026-12-16-s4.png" alt="">'
        f'<div class="g-text bottom"><div class="g-plate">{head(s)}{block(s)}</div></div>'
        f'{foot(n, N)}</section>')

    # s5 wild · numeral-bleed: the one red slide — the numeral printed 520 px on the crimson ground;
    # headline + dek in the text zone, picture band below on the ground plate
    n, s = 5, S[4]
    red = ("--g-ground:#A92A22;--g-ink:#FBF7F2;--g-soft:#FBF7F2;--g-accent:#FBF7F2;"
           "--g-rule:rgba(251,247,242,0.30)")
    parts.append(
        f'<section class="g page" id="s5" style="{red};text-align:left">'
        f'<div style="position:absolute;left:72px;top:196px;width:936px;height:330px;overflow:hidden;'
        f'font-family:Inter,system-ui,sans-serif;font-size:420px;font-weight:900;line-height:.9;'
        f'letter-spacing:-.05em;color:#FBF7F2">12%</div>'
        f'<div class="g-text" style="top:596px;left:72px;right:72px">'
        f'<h1 class="g-title">{mk(s["heading"])}</h1>'
        f'<p class="g-dek" style="color:#FBF7F2">{mk(s["dek"])}</p></div>'
        f'<img class="g-pic" style="top:880px;left:0;width:1080px;height:330px;object-fit:cover" '
        f'src="../assets/seedream/postmarket-2026-12-16-s5.png" alt="">'
        f'<div class="g-foot" style="background:var(--g-ground);margin:0 -20px;padding:12px 20px;z-index:2">'
        f'<span>{n:02d} / {N:02d}</span><span class="swipe" style="color:#FBF7F2">Swipe →</span></div>'
        f'</section>')

    # s6 cards-grid (numbered): five moves, art band on top, numbered list at the foot
    n, s = 6, S[5]
    parts.append(
        f'<section class="g page" id="s6" style="{cols(s["palette"])}">'
        f'<img class="g-pic top" src="../assets/seedream/postmarket-2026-12-16-s6.png" alt="">'
        f'<div class="g-text bottom"><div class="g-plate">{head(s)}{block(s)}</div></div>'
        f'{foot(n, N)}</section>')

    # s7 split-vertical (bullets): text column left, picture zone right
    n, s = 7, S[6]
    parts.append(
        f'<section class="g page" id="s7" style="{cols(s["palette"])}">'
        f'<img class="g-pic right" style="top:150px;height:calc(100% - 150px);object-fit:cover" src="../assets/seedream/postmarket-2026-12-16-s7.png" alt="">'
        f'<div class="g-text half" style="width:540px"><div class="g-plate">{head(s)}{block(s)}</div></div>'
        f'{foot(n, N)}</section>')

    # s8 end card: centred poster, editor logo mark
    n, s = 8, S[7]
    L = json.loads((ROOT / "engine/brand.json").read_text())["logo"]
    r = 48
    def logo_span(r):
        bg, ink = L.get("bg", "#9b222b"), L.get("ink", "#ffffff")
        lines = "<br>".join(html.escape(x) for x in L.get("lines", ["THE RUPEE", "MAGAZINE"]))
        return (f'<div style="flex:none;width:{2*r}px;height:{2*r}px;border-radius:50%;background:{bg};display:flex;'
                f'flex-direction:column;align-items:center;justify-content:center;gap:{r*0.34:.1f}px">'
                f'<span style="font-family:\'RM Logo\',serif;font-size:{r*0.5:.1f}px;line-height:1;color:{ink}">₹</span>'
                f'<span style="display:block;width:{r*1.3:.1f}px;height:{max(1.0,r*0.035):.1f}px;background:{ink}"></span>'
                f'<span style="font-family:\'RM Logo\',serif;font-size:{r*0.235:.1f}px;line-height:.98;text-align:center;'
                f'color:{ink}">{lines}</span></div>')
    parts.append(
        f'<section class="g page" id="s8" style="{cols(s["palette"])};text-align:center">'
        f'<img class="g-pic" style="top:130px;left:72px;width:936px;height:430px;object-fit:cover" '
        f'src="../assets/seedream/postmarket-2026-12-16-s8.png" alt="">'
        f'<div class="g-text" style="top:598px;left:72px;right:72px;align-items:center">'
        f'<h1 class="g-title m" style="text-align:center">{mk(s["line"])}</h1>'
        f'<p class="g-dek" style="text-align:center">{mk(s["cta"])}</p>'
        f'<div style="display:flex;align-items:center;gap:22px;margin-top:44px">{logo_span(r)}</div></div>'
        f'{foot(n, N)}</section>')

    F = "../../../../engine/runtime/fonts"
    doc = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>{html.escape(spec['title'])} · The Rupee Magazine</title>
<link rel="stylesheet" href="../../../../engine/runtime/grammar.css">
<style>
  @font-face{{font-family:Inter;src:url({F}/Inter-Variable.woff2) format('woff2');font-weight:100 900}}
  html,body{{margin:0;background:#111;}}
  .page{{display:block;}}
  .g-follow{{letter-spacing:0;}}
  .g-title+.g-dek{{margin-top:24px;}}
  #s3 .g-title{{font-size:60px;line-height:1.05}}
  #s3 .g-dek{{font-size:28px;line-height:1.34;margin-top:32px}}
  #s3 .g-bul>p{{font-size:26px;line-height:1.32;padding:13px 0 13px 28px}}
  #s7 .g-title{{font-size:60px;line-height:1.05}}
  #s7 .g-dek{{font-size:28px;line-height:1.34;margin-top:32px}}
  #s7 .g-bul>p{{font-size:26px;line-height:1.3;padding:11px 0 11px 28px}}
</style>
{''.join(parts)}
<script>
  const pages=[...document.querySelectorAll('.page')];
  function show(n){{ pages.forEach(p=>{{ p.hidden = p.id !== 's'+n; p.style.display = p.hidden ? 'none' : 'block'; if(!p.hidden) window.scrollTo(0,0); }}); }}
</script>
</html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(doc)
    print("wrote", OUT, len(doc))


if __name__ == "__main__":
    build()
