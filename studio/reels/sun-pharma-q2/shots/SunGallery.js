// @shot {"props": ["exhibits", "net", "price"], "anchors": ["in", "recolour"]}
// BACK HOME — the gallery room (reference 1:28–1:38), shot vertically: a grey room with a skylight, white plinths
// holding the reel's objects, one slow dolly forward; on the CTA's key word a yellow highlighter sweeps the
// "−36%" on the centre plinth's PROFIT card — the headline the viewer is asked about.
'use strict';
E.shot('SunGallery', ctx => {
  const { props: p, at, cam } = ctx, S = E.SUN, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  let world, hl;
  const RW = 1500, RH = 1600, RD = 3400, Z0 = 300, y0 = 260;   // room width, height, depth; front edge z; eye above mid-height
  const plane = (w, h, tf, bg, extra = '') => E.el(`<div class="abs" style="left:${-w / 2}px;top:${-h / 2}px;width:${w}px;height:${h}px;transform:${tf};background:${bg};backface-visibility:visible;${extra}"></div>`);
  const SPOTS = { profit: [0, -1150, 340], hold: [-470, -520, 280], blocks: [470, -600, 280], dash: [-430, -1650, 300], clock: [420, -1600, 300], tile: [180, -2550, 260], mark: [-260, -2350, 260] };
  return {
    win: [T, N],
    events: [T, at.recolour],
    build() {
      const scr = S.screen(cam, '#6d6d70');
      css(scr, { perspective: '1000px', perspectiveOrigin: '50% 44%' });
      world = E.el(`<div class="abs" style="left:${S.W / 2}px;top:${S.H * 0.44}px;width:0;height:0;transform-style:preserve-3d"></div>`); scr.append(world);
      const zc = Z0 - RD / 2;
      world.append(plane(RW, RD, `translate3d(0,${RH / 2 - y0}px,${zc}px) rotateX(90deg)`, 'radial-gradient(80% 60% at 50% 40%,#9a9a9c,#6f6f72)'));
      world.append(plane(RW, RD, `translate3d(0,${-RH / 2 - y0}px,${zc}px) rotateX(-90deg)`, '#d4d4d6'));
      world.append(plane(RW * .5, RD * .62, `translate3d(0,${-RH / 2 - y0 + 1}px,${zc - 80}px) rotateX(-90deg)`, 'linear-gradient(#f6f8fb,#e9edf3)', `box-shadow:inset 0 0 0 5px ${S.OR}`));
      world.append(plane(RW, RH, `translate3d(0,${-y0}px,${Z0 - RD}px)`, 'linear-gradient(#cfcfd1,#b9b9bc)'));
      world.append(plane(RD, RH, `translate3d(${-RW / 2}px,${-y0}px,${zc}px) rotateY(90deg)`, 'linear-gradient(90deg,#c4c4c7,#a9a9ad)'));
      world.append(plane(RD, RH, `translate3d(${RW / 2}px,${-y0}px,${zc}px) rotateY(-90deg)`, 'linear-gradient(90deg,#c9c9cc,#b0b0b4)'));
      p.exhibits.forEach(ex => {
        const key = ex.startsWith('tile:') ? 'tile' : ex, [x, z, h] = SPOTS[key], w = 230, top = RH / 2 - y0 - h;
        const g = E.el(`<div class="abs" style="left:0;top:0;transform-style:preserve-3d;transform:translate3d(${x}px,${top}px,${z}px)"></div>`);
        g.append(plane(w, h, `translate3d(0,${h / 2}px,${w / 2}px)`, 'linear-gradient(#fbfbfb,#e9e9ea)'));
        g.append(plane(w, h, `translate3d(${x < 0 ? w / 2 : -w / 2}px,${h / 2}px,0) rotateY(90deg)`, 'linear-gradient(#e2e2e4,#cfcfd2)'));
        g.append(plane(w, w, `translate3d(0,0,0) rotateX(90deg)`, '#ffffff'));
        const obj = make(ex); css(obj, { left: '0px', top: '0px', transform: `translate3d(-50%,-100%,0)` });
        const holder = E.el(`<div class="abs" style="left:0;top:-6px;transform-style:preserve-3d"></div>`); holder.append(obj); g.append(holder);
        world.append(g);
      });
    },
    render(t) {
      E.frame.sub = undefined;
      const u = E.eIO(P(t, T, N + 0.2));
      world.style.transform = `translate3d(${E.lerp(120, -40, u)}px,0,${E.lerp(-80, 820, u)}px) rotateY(${E.lerp(-10, 6, u)}deg)`;
      if (hl) hl.style.background = `linear-gradient(${S.YEL},${S.YEL}) no-repeat 0 0/${E.eOut(P(t, at.recolour, at.recolour + 0.3)) * 100}% 100%`;
    },
  };
  function make(ex) {
    if (ex === 'profit') {
      const el = E.el(`<div data-asset="profit-card" class="abs" style="width:300px;height:200px;background:#fff;border-radius:16px;box-shadow:0 6px 16px rgba(0,0,0,.2);padding:20px 22px;box-sizing:border-box">
        <div style="display:flex;align-items:center;gap:10px">${S.logo('logo-sun-pharma', 34, 34, '50% 50%')}<span style="font-weight:500;font-size:20px;color:${S.GREY}">Net profit</span></div>
        <div style="margin-top:16px;font-weight:600;font-size:64px;letter-spacing:-.04em;line-height:1;color:${S.RED}"><span class="h" style="padding:0 6px;border-radius:6px">${E.esc(S.pct0(S.chg(p.net)))}</span></div></div>`);
      hl = el.querySelector('.h'); return el;
    }
    if (ex === 'hold') return E.el(`<div data-asset="holding-card" class="abs" style="width:250px;height:150px;background:#fffdfb;border-radius:16px;box-shadow:0 6px 16px rgba(0,0,0,.2);padding:18px 20px;box-sizing:border-box">
        <div style="display:flex;align-items:center;gap:10px">${S.logo('logo-sun-pharma', 36, 36, '50% 50%')}<span style="font-weight:600;font-size:22px;color:${S.INK}">Sun Pharma</span></div><div style="margin-top:20px">${S.pill(p.price.pct, 24)}</div></div>`);
    if (ex === 'blocks') { const w = E.el(`<div class="abs" style="width:250px;height:150px"></div>`); [0, 1].forEach(i => { const b = S.block(240, 66, { label: '' }); css(b, { left: (i * 8) + 'px', top: (i ? 0 : 76) + 'px', transform: `rotate(${i ? -4 : 2}deg)` }); w.append(b) }); return w }
    if (ex === 'dash') return E.el(`<div data-asset="dash-card" class="abs" style="width:230px;height:250px;background:#fffdfb;border-radius:22px;box-shadow:0 6px 16px rgba(0,0,0,.2);padding:20px;box-sizing:border-box">${[0, 1, 2, 3].map(i => `<div style="margin-top:${i ? 12 : 0}px;height:42px;border-radius:10px;background:${i === 2 ? '#fde4e1' : '#f3eee9'}"></div>`).join('')}</div>`);
    if (ex === 'clock') return E.el(`<svg data-asset="year-ring" class="abs" width="170" height="170" viewBox="-85 -85 170 170"><circle r="70" fill="#111" stroke="#fff" stroke-width="6"/><circle cx="70" cy="0" r="11" fill="${S.OR}"/></svg>`);
    if (ex === 'mark') return E.el(`<div data-asset="up-mark" class="abs" style="width:150px;height:150px;clip-path:polygon(50% 8%,96% 88%,4% 88%);background:linear-gradient(160deg,#c9f7d9 0%,#3fcf7a 45%,#14864a 100%)"></div>`);
    if (ex.startsWith('tile:')) return S.tile(ex.slice(5), 150);
    return E.el(`<div class="abs"></div>`);
  }
});
