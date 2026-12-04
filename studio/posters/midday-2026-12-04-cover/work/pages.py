"""Writes the 9 option pages (concepts/a|b|c[-2|-3].html). a and b share one template (identical geometry), b = palette b
tokens + the gradient-mapped pixels. Colours: color.json tokens only (a/c: main + wild_c; b: options.b)."""
from pathlib import Path
OUT = Path('../concepts')
PA = dict(k='a', g1='#E8EFF9', g2='#DCE6F4', g3='#D4E0F0', ink='#08283F', soft='#3F5670', acc='#005FC0', plate='#08283F',
          pink='#EEF4FA', pacc='#62B6FF', cnt='#8A2E12', cond='conductor.png')
PB = dict(k='b', g1='#F8EAE4', g2='#F1DCD3', g3='#ECD3C8', ink='#10302C', soft='#4A6662', acc='#C2341A', plate='#0E3D3A',
          pink='#F8EAE4', pacc='#FF8466', cnt='#24786A', cond='conductor-b.png')
HEAD = """<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="/engine/runtime/fonts/library.css">
<script src="/engine/runtime/poster-kit.js"></script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:%(bg)s}
.stage{position:relative;width:1080px;height:1350px;overflow:hidden;background:%(bgimg)s;font-family:'Satoshi','Inter',Arial,sans-serif}
.d{font-family:'Cabinet Grotesk','Inter',Arial,sans-serif}
.r{font-family:'Inter',Arial,sans-serif}
.lay{position:absolute;left:0;top:0;width:100%%;height:100%%}
.tag{font-family:'Satoshi','Inter',Arial,sans-serif;font-weight:700;font-size:28px;line-height:1.2;letter-spacing:.12em;text-transform:uppercase}
%(css)s
</style></head><body><div class="stage">
"""
TAIL = "</div>\n<script>\n%(js)s\n</script>\n</body></html>\n"


def page(name, bg, bgimg, css, body, js):
    (OUT / name).write_text(HEAD % dict(bg=bg, bgimg=bgimg, css=css) + body + TAIL % dict(js=js))


for P in (PA, PB):
    k = P['k']
    # ---------- cover ----------
    css = f"""
.art{{position:absolute;left:-60px;top:560px;width:1240px;height:1108px}}
.art img{{position:absolute;left:0;top:0;width:100%;height:100%;transform-origin:50% 62%}}
.claim{{position:absolute;left:72px;top:150px;width:936px}}
.h1{{font-weight:900;font-size:136px;line-height:.92;letter-spacing:-.02em;color:{P['ink']}}}
.h1 .m{{display:inline-block;border-bottom:10px solid {P['acc']};padding-bottom:4px;line-height:.86}}
.h2{{margin-top:36px;font-weight:500;font-size:54px;line-height:1.08;letter-spacing:-.01em;color:{P['soft']}}}
.h2 b{{font-weight:800;color:{P['ink']}}}"""
    body = f"""  <div class="art" id="art">
    <img class="lay" id="base" src="../assets/{k}-base.png">
    <img class="lay" id="blades" src="../assets/{k}-blades.png">
    <img class="lay" id="head" src="../assets/{k}-head.png">
  </div>
  <div class="claim">
    <div class="h1 d" data-t="headline" data-hero>Copper can<br><span class="m">reprice</span></div>
    <div class="h2 d" data-t="headline">KSH International’s<br><b data-cite="order-value">₹1,850 crore</b> deal.</div>
  </div>
"""
    js = """window.posterReady = async () => { await PK.fonts(); };
// loop (shot only after the pick, poster.py loop): the head's own blades fan out and swing round the neck while the head
// turns a few degrees; framing fixed, type still, t = 0 and t = 1 are the finished poster.
window.coverLoop = (t) => {
  const e = Math.sin(Math.PI * t) ** 2, w = Math.sin(2 * Math.PI * t);
  document.getElementById('blades').style.transform = `rotate(${-22 * e + 6 * w}deg) scale(${1 + 0.10 * e})`;
  document.getElementById('head').style.transform = `rotate(${4 * w}deg) translateX(${-26 * e}px)`;
};"""
    page(f'{k}.html', P['g1'], f"linear-gradient(180deg,{P['g1']} 0%,{P['g1']} 45%,{P['g2']} 100%)", css, body, js)

    # ---------- slide 2 · split-horizontal ----------
    css = f"""
.kick{{position:absolute;left:72px;top:150px;color:{P['acc']}}}
.hd{{position:absolute;left:72px;top:210px;width:936px;font-weight:800;font-size:92px;line-height:104px;letter-spacing:-.015em;color:{P['ink']}}}
.bd{{position:absolute;left:72px;top:458px;width:880px;font-weight:500;font-size:44px;line-height:1.15;color:{P['ink']}}}
.band{{position:absolute;left:0;top:620px;width:1080px;height:560px;background:url(../assets/{k}-ribbon.jpg) center/cover}}
.plate{{position:absolute;left:72px;top:684px;width:936px;height:452px;background:{P['plate']};padding:44px 44px}}
.row{{margin-bottom:16px}} .row .tag{{color:{P['pacc']};display:block;margin-bottom:6px}}
.row .v{{font-weight:600;font-size:40px;line-height:46px;color:{P['pink']}}}
.wm{{position:absolute;right:44px;top:44px;font-weight:700;font-size:28px;color:{P['pacc']}}}"""
    body = f"""  <div class="kick tag" data-t="copy">The contract · signed 3 December 2026</div>
  <div class="hd d" data-t="headline" data-hero data-cite="order-value">About ₹1,850 crore over three years.</div>
  <div class="bd" data-t="copy" data-cite="order-value">An estimate: the value can move with copper prices and exchange rates.</div>
  <div class="band"></div>
  <div class="plate" data-cite="order-scope">
    <div class="wm" data-t="chrome">The Rupee Magazine</div>
    <div class="row"><span class="tag">Seller</span><span class="v" data-t="copy">KSH International Limited · NSE: KSHINTL</span></div>
    <div class="row"><span class="tag">Buyer</span><span class="v" data-t="copy">Virginia Transformer Corporation</span></div>
    <div class="row"><span class="tag">Supplies</span><span class="v" data-t="copy">Specialised magnet winding wire</span></div>
    <div class="row"><span class="tag">For</span><span class="v" data-t="copy">Its US and Mexico operations</span></div>
  </div>
"""
    page(f'{k}-2.html', P['g2'], P['g2'], css, body, "window.posterReady = async () => { await PK.fonts(); };")

    # ---------- slide 3 · full-bleed-caption · coverEcho (the head turned, its wrap unwinding into KSH wire) ----------
    css = f"""
.hd{{position:absolute;left:72px;top:150px;width:936px;font-weight:800;font-size:88px;line-height:102px;letter-spacing:-.015em;color:{P['ink']}}}
.hd span{{color:{P['cnt']}}}
.echo{{position:absolute;left:420px;top:560px;width:900px;height:805px}}
.bar{{position:absolute;height:74px;background:url(../assets/{P['cond']}) right center/cover no-repeat}}
.lab{{position:absolute;font-weight:700;font-size:28px;line-height:1.2;color:{P['ink']}}}
.same{{position:absolute;height:104px;border:5px solid {P['acc']};border-top:none}}
.samel{{position:absolute;font-weight:700;font-size:28px;line-height:1.2;color:{P['acc']}}}
.fol{{position:absolute;left:72px;top:1072px;width:600px;font-weight:600;font-size:32px;line-height:1.2;color:{P['acc']}}}"""
    body = f"""  <div class="hd d" data-t="headline" data-hero data-cite="copper-works"><span>Copper</span> can lift the bill. Earnings per tonne can stay flat.</div>
  <div class="lab" style="left:300px;top:578px" data-t="copy">The bill before</div>
  <div class="bar" style="left:300px;top:646px;width:520px"></div>
  <div class="lab" style="left:72px;top:740px" data-t="copy">The bill when copper costs more</div>
  <div class="bar" style="left:72px;top:808px;width:748px"></div>
  <div class="same" style="left:300px;top:620px;width:150px;height:110px"></div>
  <div class="same" style="left:72px;top:782px;width:150px;height:110px"></div>
  <div class="samel" style="left:72px;top:908px;width:520px" data-t="copy" data-cite="copper-works">Earnings per tonne: the same length</div>
  <img class="echo" src="../assets/{k}-head-turned.png">
  <div class="fol" data-t="copy">Follow The Rupee Magazine for the copper-versus-margin check on KSH International.</div>
"""
    page(f'{k}-3.html', P['g3'], P['g3'], css, body, "window.posterReady = async () => { await PK.fonts(); };")

# ---------- c · wild: the invoice printed on the insulation (riso) ----------
INK, SOFT, ACC, PAPER, KR = '#08283F', '#3F5670', '#005FC0', '#E8EFF9', '#D7B48A'
css = """
.cu{position:absolute;left:-260px;top:840px;width:1500px;transform:rotate(14deg);transform-origin:50% 50%}
.ins{position:absolute;left:470px;top:860px;width:900px;transform:rotate(-24deg)}
.strip{position:absolute;left:-80px;top:250px;width:1240px;height:540px;transform:rotate(-7deg);transform-origin:50% 50%;
  background:url(../assets/c-kraft.jpg) center/cover;box-shadow:0 18px 30px rgba(8,40,63,0.18)}
.st{position:absolute;left:180px;top:52px;width:860px}
.h1{font-family:'Antonio','Inter',sans-serif;font-weight:700;font-size:150px;line-height:.95;letter-spacing:.01em;text-transform:uppercase;color:#08283F}
.h2{margin-top:20px;font-weight:700;font-size:56px;line-height:1.05;color:#08283F}
.reg{position:absolute;left:180px;top:22px;width:200px;height:10px;background:#005FC0}"""
body = """  <img class="cu" src="../assets/c-conductor-riso.png">
  <img class="ins" id="ins" src="../assets/c-insulated-riso.png">
  <div class="strip" id="strip"><div class="reg"></div><div class="st">
    <div class="h1" data-t="headline" data-hero>Copper can reprice</div>
    <div class="h2 r" data-t="headline">KSH International’s <span style="white-space:nowrap" data-cite="order-value">₹1,850 crore</span> deal.</div>
  </div></div>
"""
js = """window.posterReady = async () => { await PK.fonts(); ; };
// loop (after the pick): the printed kraft tape peels further off the bare copper and lays back; the strands drift at their own
// speed; framing fixed, the printed claim moves only with its paper.
window.coverLoop = (t) => {
  const e = Math.sin(Math.PI * t) ** 2;
  document.getElementById('strip').style.transform = `rotate(${-7 - 9 * e}deg) translate(${-40 * e}px, ${-70 * e}px)`;
  document.getElementById('ins').style.transform = `rotate(${-24 + 6 * e}deg) translateX(${60 * e}px)`;
};"""
page('c.html', PAPER, PAPER, css, body, js)

css = """
.kick{position:absolute;left:72px;top:150px;color:#005FC0}
.hd{position:absolute;left:72px;top:210px;width:936px;font-family:'Antonio','Inter',sans-serif;font-weight:700;font-size:96px;line-height:104px;text-transform:uppercase;color:#08283F}
.bd{position:absolute;left:72px;top:458px;width:880px;font-weight:500;font-size:44px;line-height:1.15;color:#08283F}
.cu{position:absolute;left:-200px;top:610px;width:1480px;transform:rotate(-4deg)}
.tape{position:absolute;left:0;top:700px;width:1080px;height:440px;background:url(../assets/c-kraft.jpg) center/cover;box-shadow:0 14px 26px rgba(8,40,63,0.18)}
.rows{position:absolute;left:72px;top:40px;width:936px}
.row{margin-bottom:16px} .row .tag{display:block;color:#08283F;opacity:.78;margin-bottom:4px}
.row .v{font-weight:700;font-size:40px;line-height:46px;color:#08283F}
.wm{position:absolute;right:72px;top:40px;font-weight:700;font-size:28px;color:#08283F}"""
body = """  <div class="kick tag" data-t="copy">The contract · signed 3 December 2026</div>
  <div class="hd" data-t="headline" data-hero data-cite="order-value">About ₹1,850 crore over three years.</div>
  <div class="bd" data-t="copy" data-cite="order-value">An estimate: the value can move with copper prices and exchange rates.</div>
  <img class="cu" src="../assets/c-conductor-riso.png">
  <div class="tape" data-cite="order-scope"><div class="wm" data-t="chrome">The Rupee Magazine</div><div class="rows">
    <div class="row"><span class="tag">Seller</span><span class="v" data-t="copy">KSH International Limited · NSE: KSHINTL</span></div>
    <div class="row"><span class="tag">Buyer</span><span class="v" data-t="copy">Virginia Transformer Corporation</span></div>
    <div class="row"><span class="tag">Supplies</span><span class="v" data-t="copy">Specialised magnet winding wire</span></div>
    <div class="row"><span class="tag">For</span><span class="v" data-t="copy">Its US and Mexico operations</span></div>
  </div></div>
"""
page('c-2.html', '#DCE6F4', '#DCE6F4', css, body, "window.posterReady = async () => { await PK.fonts(); };")

css = """
.hd{position:absolute;left:72px;top:150px;width:936px;font-family:'Antonio','Inter',sans-serif;font-weight:700;font-size:96px;line-height:102px;text-transform:uppercase;color:#08283F}
.hd span{color:#8A2E12}
.ins{position:absolute;left:560px;top:520px;width:820px;transform:rotate(-8deg)}
.k{position:absolute;height:72px;background:url(../assets/c-kraft.jpg) center/cover;box-shadow:0 8px 14px rgba(8,40,63,0.16)}
.lab{position:absolute;font-weight:700;font-size:28px;line-height:1.2;color:#08283F}
.same{position:absolute;border:5px solid #005FC0;border-top:none}
.fol{position:absolute;left:72px;top:1072px;width:600px;font-weight:600;font-size:32px;line-height:1.2;color:#005FC0}"""
body = """  <div class="hd" data-t="headline" data-hero data-cite="copper-works"><span>Copper</span> can lift the bill. Earnings per tonne can stay flat.</div>
  <img class="ins" src="../assets/c-insulated-riso.png">
  <div class="lab" style="left:300px;top:578px" data-t="copy">The bill before</div>
  <div class="k" style="left:300px;top:646px;width:480px"></div>
  <div class="lab" style="left:72px;top:740px" data-t="copy">The bill when copper costs more</div>
  <div class="k" style="left:72px;top:808px;width:708px"></div>
  <div class="same" style="left:300px;top:620px;width:150px;height:110px"></div>
  <div class="same" style="left:72px;top:782px;width:150px;height:110px"></div>
  <div class="lab" style="left:72px;top:908px;width:520px;color:#08283F" data-t="copy" data-cite="copper-works">Earnings per tonne: the same length</div>
  <div class="fol" data-t="copy">Follow The Rupee Magazine for the copper-versus-margin check on KSH International.</div>
"""
page('c-3.html', '#D4E0F0', '#D4E0F0', css, body, "window.posterReady = async () => { await PK.fonts(); };")
print('9 pages')
