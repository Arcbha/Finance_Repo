// HeadlineProof — the real article crop tilts up into place, location/date pins land on their words, the claim is
// highlighted as it is spoken. If the next shot is SearchToChart (in:"morph") the crop flies into its search pill.
// props: image (assets/…), imageW, imageH (compile fills), highlight [x,y,w,h] in image px, tags[], source,
//        faces? [{image (cutout), name, role?}] — the people the highlighted line names rise out of it (≤3)
// anchors: in, tags[], highlight, faces? [one word each]
'use strict';
E.shot('HeadlineProof', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 2.5;
  const fly = ctx.next && ctx.next.type === 'SearchToChart' && ctx.next.in === 'morph';
  const W = E.tl.camera === 'v2' ? 787 : 817, sc = W / p.imageW, Hh = Math.round(p.imageH * sc), [hx, hy, hw, hh] = p.highlight.map(v => v * sc);
  // camera v2: a gentler push and a 30 px inset so the card and its source line stay inside the safe zone at full zoom
  const v2 = E.tl.camera === 'v2', L = v2 ? 100 : 70;
  const KH = [[T, 478, 760, 1.0], [N - 0.05, 478, 760, v2 ? 1.05 : 1.1]];
  let pinC, pins, head, hl, srcL, faceEls = [];
  const FA = E.arr(at.faces), faces = p.faces || [];
  return {
    win: [T, N + 0.51],
    keys: KH,
    fast: [[T, T + 0.4]],
    events: [T, ...E.arr(at.tags), at.highlight, ...FA],
    build() {
      pinC = E.el(`<div class="abs" style="left:${L}px;top:478px;display:flex;gap:14px">${p.tags.map((tg, i) => i === 0
        ? `<div style="display:flex;align-items:center;gap:12px;padding:14px 24px;border-radius:999px;background:var(--accent);color:var(--onAccent);font-weight:600;font-size:28px;box-shadow:0 10px 24px rgba(var(--accentRGB),.35)"><span style="width:14px;height:14px;border-radius:50%;background:var(--onAccent)"></span>${E.esc(tg)}</div>`
        : `<div style="padding:14px 24px;border-radius:999px;background:var(--surf0);color:var(--ink);font-weight:600;font-size:28px;box-shadow:0 0 0 1px rgba(var(--shadowRGB),.06),0 10px 24px rgba(var(--shadowRGB),.10)">${E.esc(tg)}</div>`).join('')}</div>`);
      pins = [...pinC.children];
      head = E.el(`<div class="abs surf" style="left:${L}px;top:568px;width:${W}px;height:${Hh}px;border-radius:30px;overflow:hidden;transform-origin:0 0">
        <img src="${E.asset(p.image)}" style="position:absolute;left:0;top:0;width:${W}px;height:${Hh}px">
        <div class="abs" style="left:${hx}px;top:${hy}px;height:${hh}px;width:0;background:rgba(var(--accentRGB),${p.dark ? .42 : .3});border-radius:6px;mix-blend-mode:${p.dark ? 'screen' : 'multiply'}"></div></div>`);
      hl = head.children[1];
      srcL = E.el(`<div class="abs" style="left:${L + 2}px;top:${568 + Hh + 21}px;font-size:24px;font-weight:600;letter-spacing:.1em;color:var(--sub)">${E.esc((p.source || '').toUpperCase())}</div>`);
      cam.append(pinC, head, srcL);
      faceEls = faces.map((f, i) => {
        const el = E.el(`<div class="abs" style="left:0;top:0;width:300px;height:420px;transform-origin:50% 100%">
          <img src="${E.asset(f.image)}" style="position:absolute;left:0;top:0;width:300px;height:360px;object-fit:contain;object-position:50% 100%;filter:drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 20px 26px rgba(0,0,0,.3))">
          <div style="position:absolute;left:-40px;right:-40px;top:368px;text-align:center;font-weight:600;font-size:38px;letter-spacing:-.01em;color:var(--ink);white-space:nowrap">${E.esc(f.name)}</div>
          ${f.role ? `<div style="position:absolute;left:-40px;right:-40px;top:408px;text-align:center;font-weight:500;font-size:32px;color:var(--sub);white-space:nowrap">${E.esc(f.role)}</div>` : ''}</div>`);
        cam.append(el); return el;
      });
    },
    render(t) {
      const c = E.cam(KH, t);
      const inn = E.eOut(E.P(t, T + 0.05, T + 0.45)); E.css(layer, { opacity: inn, filter: `blur(${(1 - inn) * 18}px)` });
      const e = E.eOut(E.P(t, T + 0.05, T + 0.65)), fl = fly ? E.eIO(E.P(t, N, N + 0.45)) : 0;
      // fly into the search pill's attachment slot (screen 118,816 · 120×88) → world coords of this camera
      const tx = (118 - E.AX) / c[2] + c[0], ty = (816 - E.AY) / c[2] + c[1];
      const sx = E.lerp(1, 120 / c[2] / W, fl), sy = E.lerp(1, 88 / c[2] / Hh, fl);
      E.css(head, { transform: `perspective(1600px) translate(${E.lerp(0, tx - 70, fl)}px,${E.lerp(40 * (1 - e), ty - 568, fl)}px) rotateX(${E.lerp(12, 0, e)}deg) scale(${sx},${sy})`, borderRadius: E.lerp(30, 18 * W / 120, fl) + 'px' });
      head.style.opacity = fly && t > N + 0.43 ? 0 : 1;
      pins.forEach((pn, i) => E.blurIn(pn, t, E.arr(at.tags)[i], .28, 12));
      hl.style.width = hw * E.eOut(E.P(t, at.highlight, at.highlight + 0.65)) + 'px';
      E.css(srcL, { opacity: E.P(t, at.highlight, at.highlight + 0.2) * (1 - E.P(t, N - 0.05, N + 0.1)) });
      pinC.style.opacity = 1 - E.P(t, N - 0.05, N + 0.1);
      // faces lift out of the highlighted line: from the highlight's centre (small, inside the crop) up above the card
      faceEls.forEach((el, i) => {
        const a = FA[i] ?? at.highlight + 0.4 + i * 0.3, k = E.eOut(E.P(t, a, a + 0.5)), n = faceEls.length;
        const hx0 = 70 + hx + hw / 2 - 150, hy0 = 568 + hy - 360, x1 = 478 - 150 + (i - (n - 1) / 2) * (n > 2 ? 230 : 260), y1 = 568 + Hh - 150;   // land on the card's bottom edge, under the copy (headline + highlight stay readable), at 0.75 size
        E.css(el, { opacity: k > 0 ? Math.min(1, k * 2) * (1 - E.P(t, N - 0.05, N + 0.15)) : 0,
          transform: `translate(${E.lerp(hx0, x1, k)}px,${E.lerp(hy0, y1, k)}px) scale(${E.lerp(0.2, 0.75, k)}) rotate(${(i % 2 ? 3 : -3) * k}deg)` });
        [...el.children].slice(1).forEach(l => l.style.opacity = E.P(k, 0.85, 1));   // name tags only once the face has landed full size
      });
    },
  };
});
