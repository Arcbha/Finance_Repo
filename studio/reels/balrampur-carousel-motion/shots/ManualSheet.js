// @shot {"props": ["kicker", "subs", "revenue", "fy26", "estTag"], "anchors": ["in", "react", "zoom", "pellets", "products", "crates"]}
// ManualSheet: carousel slide 4 (THE LESSON, 2 · BODY 1 proof), Claude style: Instruction Manual Art (film-style S2),
// learned not copied: one sheet of off-white paper, black line art in true isometric, flat white parts, ONLY the part added
// in this step is amber (the house thread pushed from the style's yellow); arrow first, then the part follows; a beat of
// stillness after each landing; the manual's own signs (step number, dotted guides, magnifier, ✓/✗ box, parts count).
// Step 2 of making PLA: the lactic acid (slide 3) is linked into long chains in a ring reactor, cut into pellets, melted
// into products. The worth is the manual's parts count: one amber crate ≈ ₹2,000 Cr a year vs three FY26 crates ₹6,300 Cr.
// Composed for the 4:5 crop: slide (0..1350) = world y 285..1635; text inside slide y 150..1180, x 72..1008.
'use strict';
E.shot('ManualSheet', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, END = T0 + 6;
  const C = { paper: '#F4F1EA', ink: '#1E1D1B', inkRGB: '30,29,27', top: '#FFFFFF', left: '#ECE8DF', right: '#DCD7CC',
    ntop: '#F6C15A', nleft: '#EFAA38', nright: '#D9922A', blue: '#2C66AC', red: '#D23A2E', sub: '#5D5850' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), settle = E.bez(.2, .9, .3, 1), guide = E.bez(.4, 0, .2, 1);
  const DISP = 'Archivo, Inter, sans-serif';
  const S = 58, OX = 112, OY = sy(640), C30 = .8660, S30 = .5;
  const iso = (x, h, z) => [OX + (x - z) * C30 * S, OY + (x + z) * S30 * S - h * S];
  const P = (u, v, h = 0) => iso((u + v) / 2, h, (v - u) / 2);            // u = screen-horizontal, v = depth, h = height
  const rev = p.revenue, fy = p.fy26;                                     // figures:… (never typed)
  const crore = f => '₹' + Number(f.value).toLocaleString('en-IN') + ' CR';
  let cv, g, kick, l1, l2, s1, s2, step, cnt1, cnt2, est;

  // ---------- line-art primitives (pure functions of their inputs) ----------
  const stroke = () => { g.strokeStyle = C.ink; g.lineWidth = 3; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke() };
  const poly = (pts, fill) => { g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = fill; g.fill(); stroke() };
  function box(u, v, w, d, h, isNew, lift = 0) {                         // a true iso box anchored at (u, v): w along x, d along z, h up
    const x0 = (u + v) / 2, z0 = (v - u) / 2;
    const a = iso(x0, lift, z0), b = iso(x0 + w, lift, z0), c = iso(x0 + w, lift, z0 + d), e = iso(x0, lift, z0 + d), up = k => [k[0], k[1] - h * S];
    poly([e, c, up(c), up(e)], isNew ? C.nleft : C.left);
    poly([c, b, up(b), up(c)], isNew ? C.nright : C.right);
    poly([up(a), up(b), up(c), up(e)], isNew ? C.ntop : C.top);
  }
  function cyl(u, v, r, h, isNew, lift = 0) {                            // an upright cylinder
    const [cx, cy] = P(u, v, lift), rx = r * S * 1.225, ry = r * S * .707, top = cy - h * S;
    g.beginPath(); g.moveTo(cx - rx, cy); g.ellipse(cx, cy, rx, ry, 0, Math.PI, 0, true); g.lineTo(cx + rx, top); g.ellipse(cx, top, rx, ry, 0, 0, Math.PI, true); g.closePath();
    g.fillStyle = isNew ? C.nleft : C.left; g.fill(); stroke();
    g.beginPath(); g.ellipse(cx, top, rx, ry, 0, 0, 6.283); g.fillStyle = isNew ? C.ntop : C.top; g.fill(); stroke();
    return [cx, top];
  }
  function ring(u, v, r, isNew, lift = 0) {                              // the ring reactor: a thick iso torus
    const [cx, cy] = P(u, v, lift), rx = r * S * 1.225, ry = r * S * .707, th = .34 * S;
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, 6.283); g.ellipse(cx, cy - th, rx, ry, 0, 0, 6.283); g.fillStyle = isNew ? C.nleft : C.left; g.fill('evenodd');
    g.beginPath(); g.moveTo(cx - rx, cy); g.ellipse(cx, cy, rx, ry, 0, Math.PI, 0, true); g.lineTo(cx + rx, cy - th); g.ellipse(cx, cy - th, rx, ry, 0, 0, Math.PI, true); g.closePath();
    g.fillStyle = isNew ? C.nleft : C.left; g.fill(); stroke();
    g.beginPath(); g.ellipse(cx, cy - th, rx, ry, 0, 0, 6.283); g.fillStyle = isNew ? C.ntop : C.top; g.fill(); stroke();
    g.beginPath(); g.ellipse(cx, cy - th, rx * .52, ry * .52, 0, 0, 6.283); g.fillStyle = C.paper; g.fill(); stroke();
    return [cx, cy - th];
  }
  function dotted(a, b, k) {                                             // a dotted guide drawn a→b up to k, arrowhead at the end
    if (k <= 0) return;
    const x = a[0] + (b[0] - a[0]) * k, y = a[1] + (b[1] - a[1]) * k;
    g.save(); g.setLineDash([2, 12]); g.lineWidth = 3.5; g.lineCap = 'round'; g.strokeStyle = C.ink; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(x, y); g.stroke(); g.restore();
    if (k > .97) { const an = Math.atan2(b[1] - a[1], b[0] - a[0]); g.save(); g.translate(b[0], b[1]); g.rotate(an); g.beginPath(); g.moveTo(0, 0); g.lineTo(-18, -9); g.lineTo(-18, 9); g.closePath(); g.fillStyle = C.ink; g.fill(); g.restore() }
  }
  function pellet(x, y, sc, isNew) { g.save(); g.translate(x, y); g.rotate(-.5); g.beginPath(); g.roundRect(-9 * sc, -5.5 * sc, 18 * sc, 11 * sc, 5.5 * sc); g.fillStyle = isNew ? C.ntop : C.top; g.fill(); g.lineWidth = 2.4; g.strokeStyle = C.ink; g.stroke(); g.restore() }
  function cup(u, v) { const [cx, cy] = P(u, v); const rt = 30, rb = 22, h = 70; g.beginPath(); g.moveTo(cx - rt, cy - h); g.lineTo(cx - rb, cy); g.ellipse(cx, cy, rb, rb * .45, 0, Math.PI, 0, true); g.lineTo(cx + rt, cy - h); g.closePath(); g.fillStyle = C.left; g.fill(); stroke(); g.beginPath(); g.ellipse(cx, cy - h, rt, rt * .45, 0, 0, 6.283); g.fillStyle = C.top; g.fill(); stroke() }
  function film(u, v) { const [cx, cy] = P(u, v); g.beginPath(); g.ellipse(cx - 34, cy - 30, 18, 30, 0, 0, 6.283); g.fillStyle = C.top; g.fill(); stroke(); g.beginPath(); g.moveTo(cx - 34, cy - 60); g.lineTo(cx + 34, cy - 74); g.ellipse(cx + 34, cy - 44, 18, 30, 0, -Math.PI / 2, Math.PI / 2); g.lineTo(cx - 34, cy); g.fillStyle = C.left; g.fill(); stroke(); g.beginPath(); g.ellipse(cx - 34, cy - 30, 6, 10, 0, 0, 6.283); g.stroke() }
  function sack(x, y) { g.beginPath(); g.moveTo(x - 30, y + 36); g.quadraticCurveTo(x - 38, y - 10, x - 18, y - 30); g.lineTo(x + 18, y - 30); g.quadraticCurveTo(x + 38, y - 10, x + 30, y + 36); g.closePath(); g.fillStyle = C.top; g.fill(); stroke(); g.beginPath(); g.moveTo(x - 20, y - 30); g.lineTo(x - 12, y - 40); g.lineTo(x + 12, y - 40); g.lineTo(x + 20, y - 30); stroke(); g.save(); g.translate(x, y + 4); g.rotate(.6); g.strokeRect(-7, -7, 14, 14); g.restore() }
  function barrel(x, y) { g.beginPath(); g.moveTo(x - 26, y - 34); g.lineTo(x - 26, y + 34); g.ellipse(x, y + 34, 26, 9, 0, Math.PI, 0, true); g.lineTo(x + 26, y - 34); g.fillStyle = C.left; g.fill(); stroke(); g.beginPath(); g.ellipse(x, y - 34, 26, 9, 0, 0, 6.283); g.fillStyle = C.top; g.fill(); stroke(); g.beginPath(); g.moveTo(x - 26, y - 8); g.lineTo(x + 26, y - 8); g.moveTo(x - 26, y + 14); g.lineTo(x + 26, y + 14); stroke() }
  const tick = (x, y, k) => { g.save(); g.lineWidth = 7; g.strokeStyle = C.blue; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - 16, y); g.lineTo(x - 16 + 12 * Math.min(1, k * 2), y + 12 * Math.min(1, k * 2)); if (k > .5) g.lineTo(x - 4 + 24 * (k - .5) * 2, y + 12 - 30 * (k - .5) * 2); g.stroke(); g.restore() };
  const cross = (x, y, k) => { g.save(); g.lineWidth = 7; g.strokeStyle = C.red; g.lineCap = 'round'; g.beginPath(); const a = Math.min(1, k * 2), b = Math.max(0, k * 2 - 1); g.moveTo(x - 14, y - 14); g.lineTo(x - 14 + 28 * a, y - 14 + 28 * a); if (b) { g.moveTo(x + 14, y - 14); g.lineTo(x + 14 - 28 * b, y - 14 + 28 * b) } g.stroke(); g.restore() };

  return {
    z: 8,
    win: [T0 - .02, END + .5],
    keys: [[T0, 478, 860, 1], [END, 478, 860, 1]],
    fast: [],
    events: [T0, T0 + .3, at.react, at.react + .5, at.zoom, at.zoom + .6, at.pellets, at.pellets + .4, at.products, at.products + .5, at.crates, at.crates + .4, END - .6],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="manual-paper" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:${C.paper}"></div>`));
      const fib = E.el(`<canvas class="abs" width="1080" height="1350" style="left:0;top:${BAND}px;width:1080px;height:1350px;z-index:1;opacity:.55;mix-blend-mode:multiply"></canvas>`);
      const fg = fib.getContext('2d'), r = E.rng(404);                     // paper fibres
      for (let k = 0; k < 900; k++) { fg.strokeStyle = `rgba(${C.inkRGB},${.025 + r() * .035})`; fg.lineWidth = .8; fg.beginPath(); const x = r() * 1080, y = r() * 1350, a = r() * 6.28, l = 6 + r() * 14; fg.moveTo(x, y); fg.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); fg.stroke() }
      layer.appendChild(fib);
      cv = E.el(`<canvas class="abs" data-asset="manual-sheet" width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px;z-index:3"></canvas>`);
      g = cv.getContext('2d'); layer.appendChild(cv);
      kick = E.el(`<div class="abs" style="left:72px;top:${sy(150)}px;font:600 26px Inter,sans-serif;letter-spacing:.12em;color:${C.sub};z-index:5;opacity:0">${E.esc(p.kicker)}</div>`);
      l1 = E.el(`<div class="abs" style="left:72px;top:${sy(214)}px;font-family:${DISP};font-weight:800;font-stretch:112%;font-size:88px;line-height:1;color:${C.ink};z-index:5;white-space:nowrap;opacity:0">Step 2: link it</div>`);
      l2 = E.el(`<div class="abs" style="left:72px;top:${sy(316)}px;font-family:${DISP};font-weight:800;font-stretch:112%;font-size:88px;line-height:1;color:${C.ink};z-index:5;white-space:nowrap;opacity:0">into <span data-asset="plastic-word" style="background:linear-gradient(180deg,#E9A13A 0%,#D98A22 30%,#C2700F 62%,#A45A09 100%);-webkit-background-clip:text;background-clip:text;color:transparent">plastic</span>.</div>`);
      step = E.el(`<div class="abs" data-asset="step-number" style="right:72px;top:${sy(196)}px;font:700 150px Inter,sans-serif;line-height:1;color:${C.ink};z-index:4;opacity:0">2</div>`);
      const subEl = txt => { const el = E.el(`<div class="abs" style="left:72px;width:820px;top:${sy(1068)}px;font:650 46px Inter,sans-serif;line-height:1.15;color:${C.ink};z-index:5;text-wrap:balance"></div>`);
        el._w = txt.split(' ').map((w, i, all) => { const s = E.el(`<span style="opacity:0">${E.esc(w)}</span>`); el.appendChild(s); if (i < all.length - 1) el.appendChild(document.createTextNode(' ')); return s }); return el };
      s1 = subEl(p.subs[0]); s2 = subEl(p.subs[1]);
      const count = (txt, x, y, col) => E.el(`<div class="abs" style="left:${x}px;top:${sy(y)}px;font:700 26px Inter,sans-serif;letter-spacing:.04em;color:${col};z-index:5;opacity:0;white-space:nowrap">${txt}</div>`);
      cnt1 = count(`FY26 SALES ${crore(fy)}`, 540, 760, C.ink);
      cnt2 = count(`≈ ${crore(rev)} / YR`, 540, 1000, '#A45A09');
      est = count(E.esc(p.estTag), 540, 1030, C.sub); est.style.font = '600 22px Inter,sans-serif';
      [kick, l1, l2, step, s1, s2, cnt1, cnt2, est].forEach(el => layer.appendChild(el));
    },
    render(t) {
      E.css(kick, { opacity: String(out(E.P(t, T0, T0 + .3))) });
      [l1, l2].forEach((el, i) => { const k = out(E.P(t, T0 + .08 + i * .12, T0 + .48 + i * .12)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)` }) });
      E.css(step, { opacity: String(out(E.P(t, T0 + .2, T0 + .45))) });
      const swap = E.P(t, at.products - .15, at.products);
      s1._w.forEach((w, i) => E.css(w, { opacity: String(out(E.P(t, at.zoom + .1 + i * .08, at.zoom + .3 + i * .08)) * (1 - swap)) }));
      s2._w.forEach((w, i) => E.css(w, { opacity: String(out(E.P(t, at.products + i * .08, at.products + .22 + i * .08))) }));
      E.css(cnt1, { left: P(10.4, 9.4)[0] - 50 + 'px', top: sy(770) + 'px', opacity: String(out(E.P(t, at.crates, at.crates + .3))) });
      E.css(cnt2, { left: 'auto', right: '72px', top: sy(966) + 'px', opacity: String(out(E.P(t, at.crates + .55, at.crates + .85))) });
      E.css(est, { left: 'auto', right: '72px', top: sy(1002) + 'px', opacity: String(out(E.P(t, at.crates + .7, at.crates + 1))) });

      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920);
      // ROW A — the process, left → right: acid drum → ring reactor → cutter → pellets → products
      const fitted = k => k >= 1;
      const drumTop = cyl(.5, 0, .72, 1.5, false);
      const kr = settle(E.P(t, at.react + .25, at.react + .6));             // arrow first, then the reactor drops onto its guide
      dotted([drumTop[0] + 46, drumTop[1] + 30], P(3.4, 0, 1.0), guide(E.P(t, at.react - .3, at.react + .15)));
      if (kr > 0) { g.save(); g.translate(0, (1 - kr) * -60); g.globalAlpha = Math.min(1, kr * 3); ring(4.9, 0, 1.05, !fitted(E.P(t, at.pellets + .4, at.pellets + .41)) ); g.restore() }
      // the strand + cutter
      const ks = E.P(t, at.pellets - .2, at.pellets + .3);
      if (ks > 0) {
        const a = P(6.2, 0, .25), b = P(8.2, 0, .25);
        g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(a[0] + (b[0] - a[0]) * ks, a[1]); g.lineWidth = 9; g.strokeStyle = C.ink; g.stroke(); g.lineWidth = 5; g.strokeStyle = C.ntop; g.stroke();
        box(8.2, -.4, .65, .8, 1.25, false);
      }
      // pellets fall out of the cutter into a pile, then fly to the products
      const pile = P(10.2, .2), rnd = E.rng(9);
      const kp = E.P(t, at.pellets + .2, at.pellets + .9), kf = guide(E.P(t, at.products + .1, at.products + .8));
      const prods = [P(12.7, -1.4), P(14.4, -.1), P(12.9, 1.5)];
      for (let i = 0; i < 26; i++) {
        const dx = (rnd() - .5) * 90, dy = -rnd() * 34 * (1 - Math.abs(dx) / 60), tk = E.P(kp, i / 30, i / 30 + .2);
        if (tk <= 0) continue;
        let x = pile[0] + dx, y = pile[1] + dy - (1 - E.bez(.5, 0, .9, .4)(tk)) * 70;
        if (kf > 0) { const tg = prods[i % 3], kk = E.P(kf, (i % 9) / 14, (i % 9) / 14 + .5); x += (tg[0] - x) * kk; y += (tg[1] - 40 - y) * kk - Math.sin(Math.PI * kk) * 60; if (kk >= 1) continue }
        pellet(x, y, 1, true);
      }
      if (kf > 0) {
        [0, 1, 2].forEach(j => dotted([pile[0] + 30, pile[1] - 30], [prods[j][0] - 30, prods[j][1] - 50], Math.min(1, kf * 2.2)));
        const kpr = out(E.P(t, at.products + .2, at.products + .6));
        g.save(); g.globalAlpha = kpr; cup(12.7, -1.4); box(14, -.7, 1.2, 1.4, .3, false); film(12.9, 1.5); g.restore();
      }
      // the magnifier: beads joining into a chain (step 2's mechanism, shown, not named)
      const km = E.P(t, at.zoom, at.zoom + .3) * (1 - E.P(t, at.pellets + .15, at.pellets + .45));
      if (km > 0) {
        const [mx, my] = [P(4.9, 0, 1.4)[0] + 190, sy(548)], R = 112 * out(km);
        g.save(); g.beginPath(); g.arc(mx, my, R, 0, 6.283); g.fillStyle = '#FFFFFF'; g.fill(); g.clip();
        const kc = E.P(t, at.zoom + .2, at.zoom + 1.2);
        for (let i = 0; i < 9; i++) {
          const tx = mx - 92 + i * 23, k = E.P(kc, i / 12, i / 12 + .3), bx = tx + (1 - k) * ((i % 2 ? 1 : -1) * 30 + (i - 4) * 9), by = my + Math.sin(i * 1.1) * 10 * k + (1 - k) * ((i * 37) % 60 - 30);
          if (i && k > .9) { const px = mx - 92 + (i - 1) * 23; g.beginPath(); g.moveTo(px, my + Math.sin((i - 1) * 1.1) * 10); g.lineTo(bx, by); g.lineWidth = 5; g.strokeStyle = C.ink; g.stroke() }
          g.beginPath(); g.arc(bx, by, 9, 0, 6.283); g.fillStyle = C.ntop; g.fill(); g.lineWidth = 2.4; g.strokeStyle = C.ink; g.stroke();
        }
        g.restore();
        g.beginPath(); g.arc(mx, my, R, 0, 6.283); g.lineWidth = 6; g.strokeStyle = C.ink; g.stroke();
        g.beginPath(); g.moveTo(mx - R * .7, my + R * .7); g.lineTo(mx - R * 1.15, my + R * 1.15); g.lineWidth = 12; g.stroke();
      }
      // ROW B — left: the do / don't box (sugar ✓, crude oil ✗); right: the parts count (1 amber crate vs 3 FY26 crates)
      const kd = out(E.P(t, at.products + .35, at.products + .7));
      if (kd > 0) {
        g.save(); g.globalAlpha = kd;
        const bx = 72, by = sy(770), bw = 430, bh = 250;
        g.lineWidth = 3; g.strokeStyle = C.ink; g.strokeRect(bx, by, bw, bh); g.beginPath(); g.moveTo(bx + bw / 2, by); g.lineTo(bx + bw / 2, by + bh); g.stroke();
        sack(bx + 100, by + 120); barrel(bx + 300, by + 120);
        tick(bx + 150, by + 210, E.P(t, at.products + .55, at.products + .85)); cross(bx + 350, by + 205, E.P(t, at.products + .7, at.products + 1));
        g.restore();
      }
      const kc1 = settle(E.P(t, at.crates + .05, at.crates + .45)), kc2 = settle(E.P(t, at.crates + .5, at.crates + .9));
      if (kc1 > 0) for (let i = 0; i < 3; i++) { g.save(); g.translate(0, (1 - E.P(kc1, i / 4, i / 4 + .6)) * -80); g.globalAlpha = E.P(kc1, i / 4, i / 4 + .3); box(10.4 + i * 1.5, 9.4, .85, .85, 1.15, false); g.restore() }
      if (kc2 > 0) { g.save(); g.translate(0, (1 - kc2) * -80); g.globalAlpha = Math.min(1, kc2 * 2); box(15.4, 9.4, .85, .85, 1.15, true); g.restore() }
    },
  };
});
