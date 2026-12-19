"""Writes concepts a (same art: the editor's isometric room, kept, upscaled x8 and cut off its studio ground) and b (the same pages,
the room's own pixels gradient-mapped onto the colorist's option-b palette). Colours from color.json only (a = main tokens,
b = options.b). Run: python3 studio/posters/midday-2026-12-02-cover/recipes/pages_ab.py"""
from pathlib import Path
import json

D = Path(__file__).resolve().parent.parent
C = D / "concepts"
C.mkdir(exist_ok=True)
col = json.loads((D / "color.json").read_text())
ob = col["options"]["b"]
PAL = {
    "a": dict(g0=col["ground"][0], g1=col["ground"][1], ink=col["type"], soft=col["type_soft"], acc=col["accent"], ctr=col["counter"],
              plate=col["plate"], tint=col["tint"], hair=col["hairline"], room="room-cut.png"),
    "b": dict(g0=ob["ground"][0], g1=ob["ground"][1], ink=ob["type"], soft=ob["type_soft"], acc=ob["accent"], ctr=ob["counter"],
              plate=ob["plate"], tint=ob["tint"], hair="rgba(16,38,58,0.18)", room="room-cut-b.png"),
}

HEAD = """<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="/engine/runtime/fonts/library.css">
<script src="/engine/runtime/poster-kit.js"></script>
<style>
/* {note} Colours: color.json (colorist{pal}). Type: Unbounded (headline + every figure with the rupee sign) + Satoshi (body). */
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:{g0}}}
.stage{{position:relative;width:1080px;height:1350px;overflow:hidden;background:linear-gradient(170deg,{g0} 0%,{g0} 45%,{g1} 100%)}}
.grain{{position:absolute;inset:0;width:1080px;height:1350px;mix-blend-mode:multiply;opacity:.55}}
.t{{position:absolute}}
.u{{font-family:'Unbounded',Arial,sans-serif}}
.k{{font:700 34px/1.2 'Satoshi',Arial,sans-serif;color:{ink};left:72px;white-space:nowrap}}
.h{{font:700 74px/1.06 'Unbounded',Arial,sans-serif;color:{ink};left:72px;letter-spacing:-.01em}}
.b{{font:600 40px/1.22 'Satoshi',Arial,sans-serif;color:{ink}}}
.b .u{{font-weight:600;font-size:.86em}}
.tag{{font:700 28px/1.2 'Satoshi',Arial,sans-serif}}
img.room{{position:absolute;display:block;filter:drop-shadow(0 34px 30px {hair})}}
</style></head>
<body><div class="stage">
"""
FOOT = """  <img class="grain" src="../assets/grain.png" alt="">
</div>
<script>
window.posterReady = async () => {{
  await PK.fonts();
  await Promise.all([...document.images].map(i => i.complete ? 1 : new Promise(r => i.addEventListener('load', r, {{ once: true }}))));
  {js}
}};
</script>
</body></html>
"""


def cover(p, pid):
    body = f"""  <div class="t k" style="top:128px" data-t="headline">Friday's RBI call:</div>
  <div class="t u" id="l1" style="left:66px;top:178px;font-weight:800;font-size:170px;line-height:1;color:{p['ink']};white-space:nowrap;letter-spacing:-.02em" data-t="headline">25 or 50,</div>
  <div class="t u" id="l2" style="left:66px;top:356px;font-weight:800;font-size:150px;line-height:1;color:{p['ink']};white-space:nowrap;letter-spacing:-.02em" data-t="headline">who <span style="color:{p['acc']}">pays?</span></div>
  <img class="room" id="room" src="../assets/{p['room']}" style="left:148px;top:566px;width:792px" alt="" data-hero>
  <div class="t u" style="left:742px;top:600px;font-weight:600;font-size:28px;line-height:1.25;color:{p['soft']};white-space:nowrap" data-t="object">Your<br>₹50 lakh<br>home</div>
"""
    js = "PK.fitWidth('#l1', 940); PK.fitWidth('#l2', 940);"
    return HEAD.format(note=f"concept {pid}: the editor's isometric room kept (keep mode, §7g), upscaled x8, cut off its ground; the home that pays.",
                       pal="" if pid == "a" else ", option b", **p) + body + FOOT.format(js=js)


def slide2(p, pid):
    body = f"""  <img class="room" src="../assets/{p['room']}" style="left:470px;top:742px;width:900px" alt="">
  <div class="t k" style="top:140px;color:{p['soft']}">Say your home loan is <span class="u" style="font-size:30px">₹50 lakh</span>, 20 years, at 8%</div>
  <div class="t h" style="top:206px;width:940px">The second 25 bps costs</div>
  <div class="t u" id="hero" style="left:62px;top:372px;font-weight:800;font-size:250px;line-height:1;color:{p['acc']};white-space:nowrap;letter-spacing:-.03em" data-t="figure" data-hero data-cite="own EMI maths: ₹50 lakh, 240 months; 8.25% ₹42,603 vs 8.50% ₹43,391 (notes.md); cross-check any bank EMI calculator">₹788</div>
  <div class="t h" style="top:640px;font-size:60px">more a month.</div>
  <div class="t b" style="left:72px;top:820px;width:430px" data-t="copy" data-cite="own EMI maths (notes.md)">Now: <span class="u">₹41,822</span> a month.<br><br>+25 bps: <span class="u">₹42,603</span>, up <span class="u">₹781</span>.<br><br>+50 bps: <span class="u" style="color:{p['acc']}">₹43,391</span>, up <span class="u" style="color:{p['acc']}">₹1,569</span>.</div>
"""
    return HEAD.format(note=f"concept {pid} slide 2 (lock-in): the same room, closer, bleeding off the corner; the one number.",
                       pal="" if pid == "a" else ", option b", **p) + body + FOOT.format(js="PK.fitWidth('#hero', 700);")


def slide3(p, pid):
    body = f"""  <div class="t k" style="top:140px;color:{p['soft']}">This week</div>
  <div class="t h" style="top:200px;width:940px">The RBI decides on Friday.</div>
  <div class="t b" style="left:72px;top:372px;width:936px" data-t="copy" data-cite="RBI MPC review began 2 Dec, decision 4 Dec (two ET reports); repo 5.50% since 7 Oct 2026 (SCC Online, Moneylife)">Its rate panel met on Wednesday, 2 December, and gives its call on Friday, 4 December. The repo rate has been 5.50% since 7 October. Economists are split:</div>
  <img class="room" src="../assets/{p['room']}" style="left:300px;top:640px;width:560px;transform:scaleX(-1) rotate(-11deg);transform-origin:50% 80%" alt="">
  <div class="t u" style="left:72px;top:690px;font-weight:800;font-size:64px;line-height:1;color:{p['acc']}" data-t="figure" data-cite="ET MPC article (PTI/ANI) + ET experts poll">50 bps</div>
  <div class="t tag" style="left:72px;top:768px;width:250px;color:{p['ink']}" data-cite="ET MPC article (PTI/ANI)">ICRA and SBI Research</div>
  <div class="t u" style="left:820px;top:690px;font-weight:800;font-size:64px;line-height:1;color:{p['ctr']}" data-t="figure" data-cite="ET MPC article (PTI/ANI) + ET experts poll">25 bps</div>
  <div class="t tag" style="left:820px;top:768px;width:210px;color:{p['ink']}" data-cite="ET MPC article (PTI/ANI)">Deloitte and Kotak Mutual Fund</div>
  <div class="t" style="left:72px;top:1196px;width:936px;border-top:3px dashed {p['hair']}"></div>
  <div class="t tag" id="fol3" style="left:72px;top:1214px;font-size:30px;font-weight:800;color:{p['ctr']};white-space:nowrap" data-t="chrome">Follow The Rupee Magazine: Friday's decimal, turned into your monthly bill.</div>
"""
    return HEAD.format(note=f"concept {pid} slide 3: the room comes back tipped toward the 50 side (the split); the follow line on the slip's tear line.",
                       pal="" if pid == "a" else ", option b", **p) + body + FOOT.format(js="PK.fitWidth('#fol3', 936);")


for pid, p in PAL.items():
    (C / f"{pid}.html").write_text(cover(p, pid))
    (C / f"{pid}-2.html").write_text(slide2(p, pid))
    (C / f"{pid}-3.html").write_text(slide3(p, pid))
print("ok")
