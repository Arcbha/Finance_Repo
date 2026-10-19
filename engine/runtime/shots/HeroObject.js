// HeroObject — an object from the library appears inside the previous card, then lifts out to become the hero;
// a caption and digits typed on the spoken words. If the next shot is InsideObject (in:"dive"), the camera dives into it.
// props: object, caption, digits   anchors: in (object appears), hero (lift), digits[]
'use strict';
E.shot('HeroObject', ctx => {
  const { props: p, at, cam, scene } = ctx, A0 = at.in, H = at.hero;
  const pr = ctx.prev && ctx.prev.rect || { x: 98, y: 900, w: 760, h: 360 };
  const camY = ctx.prev && ctx.prev.camY || 860;
  const N = ctx.next ? ctx.next.at.in : A0 + 4, dive = ctx.next && ctx.next.in === 'dive', D = N - 0.25;
  const x0 = pr.x + pr.w - 136, y0 = pr.y + 160;
  // digits: one group per anchor, the first anchor carries the extra characters ("20" on "twenty")
  const dg = [...(p.digits || '')], na = (at.digits || []).length, extra = Math.max(0, dg.length - na);
  const times = []; (at.digits || []).forEach((a, i) => { const k = i === 0 ? extra + 1 : 1; for (let j = 0; j < k; j++) times.push(a + j * 0.06) });
  const obj = E.objects[p.object].hero(ctx.uid);
  let lbl, yr, ys;
  return {
    win: [A0, dive ? N + 0.21 : N + 0.5],
    keys: [[H - 0.05, 478, camY, 1.05], [H + 0.6, 478, 860, 1.0], [D, 478, 840, 1.1]],
    fast: [[H, H + 0.6], ...(dive ? [[D, D + 0.45]] : [])],
    events: [A0, H, ...times],
    build() {
      lbl = E.el(`<div class="abs" style="left:0;width:956px;top:1090px;text-align:center;font-size:30px;color:var(--sub);font-weight:500">${E.esc(p.caption || '')}</div>`);
      yr = E.el(`<div class="abs d" style="left:0;width:956px;top:1128px;text-align:center;font-weight:500;font-size:170px;letter-spacing:-.05em">${dg.map(c => `<span>${E.esc(c)}</span>`).join('')}</div>`);
      ys = [...yr.children];
      cam.append(obj.el, lbl, yr);
      if (dive) scene.camMods.push((t, c) => {     // exponential push into the object (×14), centred on it
        if (t <= D) return c;
        const k = E.eExpIn(E.P(t, D, D + 0.45)), m = E.eIO(E.P(t, D, D + 0.3)), [tx, ty] = obj.diveTarget;
        return [E.lerp(c[0], tx, m), E.lerp(c[1], ty, m), c[2] * E.lerp(1, 14, k)];
      });
    },
    render(t) {
      if (dive) ctx.layer.style.opacity = 1 - E.P(t, N + 0.07, N + 0.21);
      const ap = E.eOut(E.P(t, A0, A0 + 0.38)), hero = E.eIO(E.P(t, H, H + 0.6));
      const x = E.lerp(x0, 478, hero), y = E.lerp(y0, 800, hero) + E.lerp(30, 0, ap) + (hero > 0 ? 6 * Math.sin(t * 1.6) : 0), s = E.lerp(E.lerp(.85, 1, ap), 2.6, hero);
      E.css(obj.el, { opacity: ap, transform: `translate(${x}px,${y}px) scale(${s}) rotate(${E.lerp(-4, 0, hero)}deg)` });
      const sw = [[A0 + 0.1, A0 + 0.9], [H + 0.65, H + 1.45], [N - 0.65, N - 0.05]].map(([a, b]) => E.P(t, a, b)).find(v => v > 0 && v < 1);
      obj.sheen(sw === undefined ? -200 : E.lerp(-160, 260, E.eIO(sw)));
      // the cards before it go out of focus as the object takes the frame
      const fo = E.P(t, H, H + 0.55);
      for (const el of scene.fade) {
        if (el.dataset.resetOpacity) el.style.opacity = '1';
        if (el.dataset.resetFilter) el.style.filter = '';
        if (fo > 0) { el.style.filter = `blur(${fo * 16}px)`; el.style.opacity = String((1 - fo) * Number(el.style.opacity || 1)) }
      }
      E.blurIn(lbl, t, H + 0.15, .3, 10);
      ys.forEach((el, i) => E.blurIn(el, t, times[i], .22, 26));
      const yo = E.P(t, D - 0.25, D); if (yo > 0) { lbl.style.opacity = 1 - yo; yr.style.opacity = 1 - yo } else yr.style.opacity = 1;
    },
  };
});
