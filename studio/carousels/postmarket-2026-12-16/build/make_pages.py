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


def block(s):
    b = s.get("block")
    if b == "rows":
        return rows_block(s["rows"])
    if b == "bullets":
        return bullets_block(s["bullets"])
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
        f'<img class="g-pic right" src="../assets/seedream/postmarket-2026-12-16-s3.png" alt="">'
        f'<div class="g-text half" style="width:540px"><div class="g-plate">{head(s)}{block(s)}'
        f'<p class="g-follow" style="margin:28px 0 0;font-size:26px;font-weight:600;line-height:1.35;color:var(--g-accent)">{mk(s["follow3"])}</p>'
        f'</div></div>'
        f'{foot(n, N)}</section>')

    # s4 split-horizontal (rows): art band on top, rows at the foot
    n, s = 4, S[3]
    parts.append(
        f'<section class="g page" id="s4" style="{cols(s["palette"])}">'
        f'<img class="g-pic top" src="../assets/seedream/postmarket-2026-12-16-s4.png" alt="">'
        f'<div class="g-text bottom"><div class="g-plate">{head(s)}{block(s)}</div></div>'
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
