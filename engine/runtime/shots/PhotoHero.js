// PhotoHero — any story's hero: a real fetched photo cutout (launch treatment), a logo, or a framed photo.
// It lands soft-focus → sharp with a small rise, floats, the camera pushes in (~3%/s), a sheen sweeps across it,
// then a caption and a label typed on the spoken words.
// props: image, frame ("cutout" | "logo" | "card"), caption?, label?, tone? ("light" logos sit on a dark plate)
//        compile adds: imageW, imageH, mask? (the -cutout.png, used as an alpha mask), maskBox [x,y,w,h] inside the launch image
// anchors: in, label[]? (words), sheen[]? (extra sweeps)
'use strict';
E.shot('PhotoHero', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  const fromBlur = ctx.in === 'focusPull' || ctx.in === undefined;
  const frame = p.frame || 'cutout';
  // fit inside a 700×700 box above the caption (cards: 700 wide, 4:5 at most)
  const box = frame === 'logo' ? [560, 300] : frame === 'card' ? [700, 760] : [760, 720];
  const ar = p.imageW / p.imageH;
  let w = box[0], h = w / ar; if (h > box[1]) { h = box[1]; w = h * ar }
  const cx = 478, cy = frame === 'logo' ? 760 : 720, x0 = cx - w / 2, y0 = cy - h / 2;
  const words = p.label ? p.label.split(/\s+/) : [], lt = E.arr(at.label);
  const sweeps = [T + 0.3, ...E.arr(at.sheen)].sort((a, b) => a - b).filter((s, i, a) => i === 0 || s - a[i - 1] >= 0.9).map(s => [s, s + 0.8]); // never overlap
  const zEnd = Math.min(1.15, Math.pow(1.03, Math.max(0.5, N - T)));
  let wrap, plate, img, sheen, cap, lab, spans;
  return {
    win: [T, N + 0.42],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, zEnd]],
    fast: fromBlur ? [[T, T + 0.4]] : [],
    events: [T, ...lt, ...E.arr(at.sheen)],
    build() {
      wrap = E.el(`<div class="abs" style="left:${x0}px;top:${y0}px;width:${w}px;height:${h}px"></div>`);
      if (frame === 'logo' && p.tone === 'light') {
        plate = E.el(`<div class="abs" style="left:${-w * .12}px;top:${-h * .3}px;width:${w * 1.24}px;height:${h * 1.6}px;border-radius:44px;background:linear-gradient(180deg,#141a2e,#0d1222);box-shadow:0 12px 28px rgba(13,18,34,.18),0 48px 96px rgba(13,18,34,.22)"></div>`);
        wrap.appendChild(plate);
      }
      const card = frame === 'card';
      img = E.el(`<img src="${E.asset(p.image)}" style="position:absolute;left:0;top:0;width:${w}px;height:${h}px;${card ? 'object-fit:cover;border-radius:30px;box-shadow:0 0 0 1px rgba(13,18,34,.05),0 12px 28px rgba(13,18,34,.07),0 48px 96px rgba(13,18,34,.10)' : ''}${frame === 'logo' ? ';filter:drop-shadow(0 18px 26px rgba(10,20,60,.22))' : ''}">`);
      wrap.appendChild(img);
      // sheen: a soft white band, clipped to the subject (its mask), or to the card's rounded rect
      const mb = p.maskBox || [0, 0, p.imageW, p.imageH], k = w / p.imageW;
      const mUrl = E.asset(p.mask || p.image);
      sheen = E.el(`<div class="abs" style="left:${mb[0] * k}px;top:${mb[1] * k}px;width:${mb[2] * k}px;height:${mb[3] * k}px;overflow:hidden;${card ? 'border-radius:30px' : `-webkit-mask-image:url('${mUrl}');mask-image:url('${mUrl}');-webkit-mask-size:100% 100%;mask-size:100% 100%;`}">
        <div style="position:absolute;top:-20%;height:140%;width:22%;left:-40%;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.42),rgba(255,255,255,0));transform:rotate(18deg)"></div></div>`);
      wrap.appendChild(sheen);
      cap = E.el(`<div class="abs" style="left:0;width:956px;top:${cy + Math.max(h, frame === 'logo' ? h * 1.6 : h) / 2 + 60}px;text-align:center;font-size:30px;color:var(--sub);font-weight:500">${E.esc(p.caption || '')}</div>`);
      lab = E.el(`<div class="abs d" style="left:0;width:956px;top:${cy + Math.max(h, frame === 'logo' ? h * 1.6 : h) / 2 + 104}px;text-align:center;font-weight:500;font-size:${Math.min(120, Math.floor(860 / Math.max(1, (p.label || '').length * 0.52)))}px;letter-spacing:-.045em;white-space:nowrap">${words.map(x => `<span>${E.esc(x)} </span>`).join('')}</div>`);
      spans = [...lab.children];
      cam.append(wrap, cap, lab);
    },
    render(t) {
      const inn = E.eOut(E.P(t, T + 0.05, T + 0.45)), out = E.P(t, N, N + 0.4);
      E.css(layer, fromBlur ? { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 18 + out * 16}px)` } : { opacity: 1 - out, filter: `blur(${out * 16}px)` });
      const e = E.eOut(E.P(t, T, T + 0.45));
      E.css(wrap, { opacity: e, filter: `blur(${(1 - e) * 14}px)`, transform: `translateY(${(1 - e) * 24 + 6 * Math.sin(t * 1.6) * e}px) scale(${E.lerp(.92, 1, e)})` });
      const sw = sweeps.map(([a, b]) => E.P(t, a, b)).find(v => v > 0 && v < 1);
      sheen.firstElementChild.style.left = (sw === undefined ? -40 : E.lerp(-40, 120, E.eIO(sw))) + '%';
      E.blurIn(cap, t, T + 0.35, .3, 10);
      spans.forEach((s, i) => E.blurIn(s, t, lt[i] ?? (lt.length ? lt[lt.length - 1] + (i - lt.length + 1) * 0.12 : T + 0.5 + i * 0.12), .25, 20));
    },
  };
});
