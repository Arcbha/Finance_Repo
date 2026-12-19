// @shot {"props": ["exhibits"], "anchors": ["in", "recolour"]}
// The gallery room (reference 1:28–1:38): a grey room with a skylight, white plinths holding the reel's earlier
// objects, one slow dolly; the ₹ icon on the centre plinth recolours blue → orange (the reference's mail → Sol icon).
'use strict';
E.shot('SolGallery', ctx => {
  const { props: p, at, cam } = ctx, S = E.SOL, { P, css } = E;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
  let world, centreIcon;
  const RW = 1500, RH = 760, RD = 2600, Z0 = 300;          // room width, height, depth; front edge z
  const plane = (w, h, tf, bg, extra = '') => E.el(`<div class="abs" style="left:${-w / 2}px;top:${-h / 2}px;width:${w}px;height:${h}px;transform:${tf};background:${bg};backface-visibility:visible;${extra}"></div>`);
  return {
    win: [T, N],
    events: [T, at.recolour],
    build() {
      const scr = S.screen(cam, '#6d6d70');
      css(scr, { perspective: '900px', perspectiveOrigin: '50% 42%' });
      world = E.el(`<div class="abs" style="left:${S.W / 2}px;top:${S.H / 2}px;width:0;height:0;transform-style:preserve-3d"></div>`); scr.append(world);
      const zc = Z0 - RD / 2, y0 = 120;                     // eye sits 120 px above the room's mid-height
      world.append(plane(RW, RD, `translate3d(0,${RH / 2 - y0}px,${zc}px) rotateX(90deg)`, 'radial-gradient(80% 60% at 50% 40%,#9a9a9c,#6f6f72)'));
      world.append(plane(RW, RD, `translate3d(0,${-RH / 2 - y0}px,${zc}px) rotateX(-90deg)`, '#d4d4d6',
        ''));
      world.append(plane(RW * .55, RD * .62, `translate3d(0,${-RH / 2 - y0 + 1}px,${zc - 60}px) rotateX(-90deg)`, 'linear-gradient(#f6f8fb,#e9edf3)', `box-shadow:inset 0 0 0 4px ${S.OR}`));
      world.append(plane(RW, RH, `translate3d(0,${-y0}px,${Z0 - RD}px)`, 'linear-gradient(#cfcfd1,#b9b9bc)'));
      world.append(plane(RD, RH, `translate3d(${-RW / 2}px,${-y0}px,${zc}px) rotateY(90deg)`, 'linear-gradient(90deg,#c4c4c7,#a9a9ad)'));
      world.append(plane(RD, RH, `translate3d(${RW / 2}px,${-y0}px,${zc}px) rotateY(-90deg)`, 'linear-gradient(90deg,#c9c9cc,#b0b0b4)'));
      // plinths: [x, z] along two rows; exhibit billboards on top
      const spots = [[-470, -650], [430, -560], [-360, -1250], [330, -1180], [0, -1750], [-120, -2150]];
      p.exhibits.forEach((ex, i) => {
        const [x, z] = spots[i % spots.length], w = 190, h = 300, top = RH / 2 - y0 - h;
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
      world.style.transform = `translate3d(${E.lerp(140, -60, u)}px,0,${E.lerp(-60, 520, u)}px) rotateY(${E.lerp(-14, 7, u)}deg)`;
      if (centreIcon) centreIcon.style.background = S.iconBg(t >= at.recolour ? 'orange' : 'blue');
    },
  };
  function make(ex) {
    if (ex === 'icon') { const el = S.icon(120); centreIcon = el; el.style.position = 'relative'; return wrapEl(el, 120, 120) }
    if (ex === 'coins') { const w = E.el(`<div class="abs" style="width:150px;height:110px"></div>`); [0, 1, 2].forEach(i => { const s = S.stack(40); css(s, { left: (i * 52 + 4) + 'px', height: [70, 100, 84][i] + 'px' }); w.append(s) }); return w }
    if (ex === 'clock') return E.el(`<svg data-asset="clock-ring" class="abs" width="130" height="130" viewBox="-65 -65 130 130"><circle r="52" fill="#111" stroke="#fff" stroke-width="5"/><circle cx="0" cy="-52" r="8" fill="${S.OR}"/></svg>`);
    if (ex === 'doc') return E.el(`<div data-asset="tax-doc" class="abs" style="width:120px;height:150px;background:#fff;border-radius:4px;box-shadow:0 4px 10px rgba(0,0,0,.2);padding:14px"><div style="height:8px;width:70px;background:#333;border-radius:4px"></div>${[80, 90, 60].map((w, i) => `<div style="margin-top:12px;height:7px;width:${w}px;background:${i === 1 ? S.YEL : '#e5e5e5'};border-radius:4px"></div>`).join('')}</div>`);
    if (ex.startsWith('tile:')) return S.tile(ex.slice(5), 120);
    if (ex === 'nifty') return wrapEl(E.el(`<div class="abs" style="left:0;top:0;width:330px;height:200px;transform:scale(.5);transform-origin:0 0"></div>`), 165, 100, true);
    return E.el(`<div class="abs"></div>`);
  }
  function wrapEl(el, w, h, nifty) {
    const box = E.el(`<div class="abs" style="width:${w}px;height:${h}px"></div>`);
    if (nifty) { const n = S.nifty(p.closes, p.nifty); css(n, { left: 0, top: 0, transform: 'scale(.5)', transformOrigin: '0 0' }); box.append(n) } else { css(el, { left: 0, top: 0 }); box.append(el) }
    return box;
  }
});
