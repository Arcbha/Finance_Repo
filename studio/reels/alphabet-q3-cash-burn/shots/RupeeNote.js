// @shot {"props": ["share", "per", "of"], "anchors": ["in", "light", "tear"]}
// RupeeNote — your ₹100, under one cold light. A sliver exactly share/per of its width (6 % → 48 of 800 px) lights in
// Google's four colours and tears off: that is the part of every ₹100 in a Nasdaq 100 fund that sits in Alphabet.
// The sliver then lifts out of frame toward the machine's slot (the next shot swallows it). No scale note: the
// sliver IS the share.
// v4: no heading (the subtitle says 'a Nasdaq 100 fund'); the note is the reel's repeatable asset (data-asset rupee-note),
// the sliver becomes its own object (rupee-sliver) the moment it lights.
// props: head (optional heading), share (figures: rupees of every 100), per (figures: 100), of (words between the two figures)
// anchors: in, head, light (sliver lights), tear (sliver tears off + hero lands)
'use strict';
E.shot('RupeeNote', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4.5;
  const { P, eOut, eIO, eExpIn, lerp, css, esc } = E, h = E.kh;
  const NW = 800, NH = 372, SW = Math.round(NW * p.share.value / p.per.value), CX = 478, CY = 640, X0 = CX - NW / 2, Y0 = CY - NH / 2;
  const rs = v => '₹' + Math.round(v.value);
  let spot, wrap, main, sl, gs, head, hero, shadow;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 850, 1.05]],
    events: [T, T + 0.35, at.light, at.tear, at.tear + 0.3, at.tear + 0.9],
    build() {
      spot = E.el(`<div class="abs" style="left:-200px;top:-200px;width:1480px;height:2320px;background:radial-gradient(48% 30% at 50% 36%,rgba(205,225,255,.30),rgba(205,225,255,.06) 70%,rgba(205,225,255,0)),radial-gradient(80% 60% at 50% 40%,rgba(0,0,0,0),rgba(0,0,0,.35))"></div>`);
      shadow = E.el(`<div class="abs" style="left:${X0 + 30}px;top:${Y0 + NH - 10}px;width:${NW - 60}px;height:60px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.7),rgba(0,0,0,0));filter:blur(8px)"></div>`);
      // draw the note once, then split it: main (94 %) + sliver (6 %)
      const full = document.createElement('canvas'); full.width = NW; full.height = NH; const g = full.getContext('2d');
      const bg = g.createLinearGradient(0, 0, NW, NH); bg.addColorStop(0, '#cbbbe8'); bg.addColorStop(.45, '#a892d2'); bg.addColorStop(.75, '#c2ade4'); bg.addColorStop(1, '#9c86c8');
      g.fillStyle = bg; g.fillRect(0, 0, NW, NH);
      g.strokeStyle = 'rgba(80,50,130,.16)'; g.lineWidth = 1.2;
      for (let k = 0; k < 26; k++) { g.beginPath(); for (let x = 0; x <= NW; x += 6) { const y = 30 + k * 12.5 + 10 * Math.sin(x / 38 + k * .7) + 6 * Math.sin(x / 13 + k); x ? g.lineTo(x, y) : g.moveTo(x, y) } g.stroke() }
      g.strokeStyle = 'rgba(80,50,130,.35)'; g.lineWidth = 3; g.strokeRect(14, 14, NW - 28, NH - 28); g.lineWidth = 1; g.strokeRect(24, 24, NW - 48, NH - 48);
      for (let r = 10; r < 120; r += 9) { g.strokeStyle = `rgba(80,50,130,${.08 + (r % 27 === 1 ? .1 : 0)})`; g.beginPath(); g.ellipse(470, NH / 2, r * .82, r, 0, 0, 6.283); g.stroke() }
      const wm = g.createRadialGradient(650, NH / 2, 5, 650, NH / 2, 80); wm.addColorStop(0, 'rgba(255,255,255,.65)'); wm.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = wm; g.beginPath(); g.ellipse(650, NH / 2, 62, 82, 0, 0, 6.283); g.fill();
      g.fillStyle = 'rgba(40,130,120,.75)'; g.fillRect(560, 0, 6, NH);
      g.fillStyle = 'rgba(70,40,120,.78)'; g.font = '600 120px Inter'; g.fillText('100', 52, NH - 52);
      g.font = '600 64px Inter'; g.fillText('₹', 60, 110); g.font = '600 46px Inter'; g.fillText('100', NW - 150, 86);
      const cut = (x, w) => { const c = document.createElement('canvas'); c.width = w; c.height = NH; c.getContext('2d').drawImage(full, x, 0, w, NH, 0, 0, w, NH); c.style.cssText = `position:absolute;left:0;top:0;width:${w}px;height:${NH}px`; return c };
      wrap = E.el(`<div class="abs" data-asset="rupee-note" style="left:${X0}px;top:${Y0}px;width:${NW}px;height:${NH}px;transform:perspective(1600px) rotateX(12deg) rotateZ(-3deg);transform-style:preserve-3d"></div>`);
      main = E.el(`<div class="abs" style="left:0;top:0;width:${NW - SW}px;height:${NH}px;border-radius:8px 0 0 8px;overflow:hidden;box-shadow:0 14px 40px rgba(0,0,0,.6)"></div>`);
      main.append(cut(0, NW - SW));
      sl = E.el(`<div class="abs" style="left:${NW - SW}px;top:0;width:${SW}px;height:${NH}px;border-radius:0 8px 8px 0;overflow:hidden;transform-origin:0 50%"></div>`);
      sl.append(cut(NW - SW, SW));
      gs = E.el(`<div class="abs" style="inset:0;background:linear-gradient(180deg,${E.G4[0]} 0 25%,${E.G4[1]} 25% 50%,${E.G4[2]} 50% 75%,${E.G4[3]} 75% 100%);opacity:0"></div>`);
      sl.append(gs); wrap.append(main, sl);
      head = E.el(`<div class="abs" style="left:110px;top:300px;width:740px;text-align:center;font-weight:600;font-size:${E.TY.sub}px;letter-spacing:.16em;color:var(--ink);text-shadow:0 2px 18px rgba(0,0,0,.7)">${esc(p.head || '')}</div>`);
      hero = E.el(`<div class="abs" style="left:110px;top:870px;width:740px;text-align:center">
        <div class="d" style="font-weight:650;font-size:${E.TY.hero}px;line-height:1;letter-spacing:-.03em;color:var(--ink);text-shadow:0 0 36px rgba(var(--accentRGB),.55),0 6px 26px rgba(0,0,0,.8)">${rs(p.share)}</div>
        <div style="margin-top:8px;font-weight:600;font-size:${E.TY.sub}px;letter-spacing:.1em;color:var(--accentHi)">${esc(p.of)} ${rs(p.per)}</div></div>`);
      cam.append(spot, shadow, wrap, head, hero);
    },
    render(t) {
      const en = eOut(P(t, T, T + 0.35)), ex = P(t, N, N + 0.45);
      css(ctx.layer, { opacity: en * (1 - ex), filter: `blur(${(1 - en) * 14 + ex * 16}px)` });
      // the note settles into the light (one slow drift), never stops breathing
      css(wrap, { transform: `perspective(1600px) rotateX(${12 - 3 * eOut(P(t, T, T + 1.2))}deg) rotateZ(${-3 + 1.2 * Math.sin(t * .8)}deg) translateY(${(1 - en) * 30}px)` });
      const L = eOut(P(t, at.light, at.light + 0.35));
      css(gs, { opacity: L * .92 }); css(sl, { boxShadow: `0 0 ${40 * L}px rgba(255,255,255,${.55 * L})` });
      // the tear: the sliver pulls away with a ragged edge, then lifts toward the machine above the frame
      const k = eOut(P(t, at.tear, at.tear + 0.45)), up = eExpIn(P(t, N - 0.55, N + 0.35));
      sl.style.clipPath = k > 0 ? `polygon(0 0,100% 0,100% 100%,0 100%,${18 * k}% 88%,0 76%,${22 * k}% 63%,0 50%,${16 * k}% 38%,0 24%,${20 * k}% 11%)` : 'none';
      css(sl, { transform: `translate(${60 * k + (CX - (X0 + NW)) * up}px,${-46 * k - 900 * up}px) rotate(${12 * k + 70 * up}deg) scale(${1 - .4 * up})` });
      main.style.clipPath = k > 0 ? `polygon(0 0,100% 0,${100 - 2 * k}% 11%,100% 24%,${100 - 2.4 * k}% 38%,100% 50%,${100 - 2 * k}% 63%,100% 76%,${100 - 2.2 * k}% 88%,100% 100%,0 100%)` : 'none';
      E.blurIn(head, t, at.head ?? T + 0.2, .32, 0); if (!p.head) head.style.opacity = 0;
      if (t >= at.light) sl.setAttribute('data-asset', 'rupee-sliver'); else sl.removeAttribute('data-asset');
      E.blurIn(hero, t, at.tear + 0.05, .34, 0);
    },
  };
});
