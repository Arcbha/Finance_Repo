// @shot {"props": ["trees", "rootLabel", "fruitLabel"], "anchors": ["in", "fruitKey", "focus", "roots", "rootsEnd", "fruits", "fruitsEnd", "plunge", "plungeEnd"]}
// Orchard — three lenders as three plants on one ground line. Above ground: profit (a stem + fruit). Below: the loan
// book (a root). Every plant starts as last year's dashed outline of the same size, so each one is read against itself.
// Trees take their turn on the voice: the root grows and its YoY figure counts in, then the fruit. The last tree is the
// signature: its root plunges far past the others, out through the bottom of the frame, while the camera pulls back to
// show the whole thing — and its fruit shrinks to a red stub. The last tree's labels land after the move (no counting
// under camera motion).
// props: trees [{name, root: "figures:KEY", fruit: "figures:KEY"}] ×3, rootLabel, fruitLabel
// anchors: in, fruitKey, focus[3] (tree becomes active), roots[2], rootsEnd[2], fruits[2], fruitsEnd[2], plunge, plungeEnd
'use strict';
E.shot('Orchard', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 12;
  const trees = p.trees, FO = E.arr(at.focus), RS = E.arr(at.roots), RE = E.arr(at.rootsEnd), FS = E.arr(at.fruits), FE = E.arr(at.fruitsEnd);
  const GY = 680, XS = [206, 478, 750], L0 = 300, S0 = 220;
  const fmt = (v, k) => { const n = Math.round(Math.abs(v) * k); return (n === 0 ? '' : v < 0 ? '−' : '+') + n + '%' };
  const h = n => { const x = Math.sin(n * 77.3 + 5.1) * 43758.5453; return x - Math.floor(x) };
  const last = trees.length - 1;
  let cv, g, ground, names = [], rv = [], fv = [], keyRoot, keyFruit, lyTag;
  const rootPath = (x0, len, w, rgb, al, dash, seed) => {
    g.save(); g.lineCap = 'round'; g.strokeStyle = `rgba(${rgb},${al})`; g.lineWidth = w; if (dash) g.setLineDash([8, 10]);
    const xa = y => x0 + Math.sin((y - GY) * .02 + seed) * 9 + Math.sin((y - GY) * .006 + seed * 2) * 14;
    g.beginPath(); g.moveTo(x0, GY); for (let y = GY; y <= GY + len; y += 6) g.lineTo(xa(y), y); g.stroke();
    if (!dash) for (let b = 0; b < 26; b++) {
      const by = GY + 36 + b * 46; if (by > GY + len - 16) break;
      const grow = E.clamp((GY + len - by) / 140, 0, 1), dir = (b + seed) % 2 ? 1 : -1, bl = (36 + h(b + seed * 9) * 70) * grow;
      g.lineWidth = Math.max(1.4, w * .3); g.beginPath(); g.moveTo(xa(by), by);
      g.quadraticCurveTo(xa(by) + dir * bl * .6, by + bl * .12, xa(by) + dir * bl, by + bl * .5); g.stroke();
    }
    g.restore();
  };
  // which tree is active at t (index) — inactive trees rest at a lower opacity
  const active = t => { let a = -1; FO.forEach((f, i) => { if (t >= f - 0.1) a = i }); return a };
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [at.plunge, 478, 840, 1.05], [at.plungeEnd, 478, 1040, 0.78], [N, 478, 1040, 0.77]],
    fast: [],
    events: [T, at.fruitKey, ...FO, ...RS, ...RE, ...FS, ...FE, at.plunge, at.plungeEnd],
    build() {
      cv = E.el('<canvas class="abs" width="1080" height="2400" style="left:0;top:0;width:1080px;height:2400px"></canvas>');
      g = cv.getContext('2d');
      ground = E.el(`<div class="abs" style="left:-200px;top:${GY - 2}px;width:1480px;height:4px;border-radius:2px;background:var(--ink);transform-origin:50% 50%"></div>`);
      cam.append(cv, ground);
      trees.forEach((tr, i) => {
        const nm = E.el(`<div class="abs" style="left:${XS[i] - 130}px;width:260px;top:258px;text-align:center;font-weight:600;font-size:40px;letter-spacing:-.02em;white-space:nowrap">${E.esc(tr.name)}</div>`);
        const r = E.el(`<div class="abs d" style="left:${i === last ? XS[i] - 34 : XS[i] + 22}px;top:0;${i === last ? 'transform:translateX(-100%);' : ''}font-weight:500;font-size:72px;white-space:nowrap;color:var(--accent)"></div>`);
        const f = E.el(`<div class="abs d" style="left:${XS[i] + 36}px;top:0;font-weight:500;font-size:72px;white-space:nowrap"></div>`);
        cam.append(nm, r, f); names.push(nm); rv.push(r); fv.push(f);
      });
      keyRoot = E.el(`<div class="abs" style="left:70px;top:${GY + 22}px;padding:8px 16px;border-radius:999px;background:var(--accent);color:var(--onAccent);font-weight:600;font-size:28px;white-space:nowrap">ROOT = ${E.esc(p.rootLabel)}</div>`);
      keyFruit = E.el(`<div class="abs" style="left:70px;top:${GY - 76}px;padding:8px 16px;border-radius:999px;border:2px solid var(--accent);color:var(--accent);font-weight:600;font-size:28px;white-space:nowrap">FRUIT = ${E.esc(p.fruitLabel)}</div>`);
      lyTag = E.el(`<div class="abs" style="left:${XS[0] + 26}px;top:${GY + L0 - 14}px;font-size:22px;font-weight:600;letter-spacing:.08em;color:var(--sub);white-space:nowrap">LAST YEAR</div>`);
      cam.append(keyRoot, keyFruit, lyTag);
    },
    render(t) {
      const out = E.P(t, N, N + 0.4), inn = E.eOut(E.P(t, T, T + 0.4));
      E.css(layer, { opacity: inn * (1 - out), filter: `blur(${(1 - inn) * 16 + out * 16}px)` });
      E.css(ground, { transform: `scaleX(${E.eOut(E.P(t, T, T + 0.5))})` });
      g.clearRect(0, 0, 1080, 2400);
      const acc = E.T.accentRGB, ink = E.T.inkRGB, loss = E.T.lossRGB, act = active(t);
      // the two legend keys leave once the first tree takes over
      const kOut = E.P(t, FO[0] + 0.6, FO[0] + 0.9);
      E.blurIn(keyRoot, t, T + 0.2, .3, 10); keyRoot.style.opacity = Math.min(+keyRoot.style.opacity, 1 - kOut);
      E.blurIn(keyFruit, t, at.fruitKey - 0.05, .3, 10); keyFruit.style.opacity = Math.min(+keyFruit.style.opacity, 1 - kOut);
      E.blurIn(lyTag, t, T + 0.5, .3, 8); lyTag.style.opacity = Math.min(+lyTag.style.opacity, 1 - E.P(t, FO[1] - 0.2, FO[1]));
      trees.forEach((tr, i) => {
        const x = XS[i], R = tr.root.value / 100, F = tr.fruit.value / 100;
        const dim = act === -1 ? 1 : act === i ? 1 : act > i ? .55 : .38, sig = i === last && t >= at.plunge - 0.05;
        const fade = (i === last || act !== last) ? dim : (sig ? .4 : dim);
        const shownDim = (act === last && i !== last) ? .4 : fade;
        E.blurIn(names[i], t, T + 0.1 + i * 0.12, .3, 10);
        names[i].style.opacity = Math.min(+names[i].style.opacity, shownDim);
        // growth progress for root and fruit
        let kr, kf;
        if (i < last) { kr = E.eOut(E.P(t, RS[i] + 0.05, RE[i])); kf = E.eOut(E.P(t, FS[i] + 0.05, FE[i])) }
        else { kr = E.eIO(E.P(t, at.plunge, at.plungeEnd)); kf = E.eIO(E.P(t, at.plunge + 0.1, at.plungeEnd)) }
        const al = Math.min(1, E.P(t, T + 0.15 + i * .12, T + 0.5 + i * .12)) * shownDim;
        // last year's outline: dashed root + dashed stem height tick
        rootPath(x, L0, 2.5, ink, .32 * al, true, i);
        g.save(); g.setLineDash([8, 10]); g.strokeStyle = `rgba(${ink},${.32 * al})`; g.lineWidth = 2.5;
        g.beginPath(); g.moveTo(x, GY); g.lineTo(x, GY - S0); g.moveTo(x - 30, GY - S0); g.lineTo(x + 30, GY - S0); g.stroke(); g.restore();
        // this year's root and stem grow from last year's size by the YoY change
        const started = t >= FO[i] - 0.1;
        if (started) {
          const len = L0 * (1 + R * kr), w = i === last ? 14 : 10;
          rootPath(x, len * Math.min(1, E.eOut(E.P(t, FO[i] - 0.1, FO[i] + 0.35)) + 0), w, acc, shownDim, false, i);
          const sh = S0 * (1 + F * kf), topY = GY - sh * E.eOut(E.P(t, FO[i] - 0.1, FO[i] + 0.35));
          g.strokeStyle = `rgba(${acc},${shownDim})`; g.lineWidth = 8; g.lineCap = 'round';
          g.beginPath(); g.moveTo(x, GY); g.lineTo(x, topY); g.stroke();
          const bad = F < 0 ? kf : 0;
          g.fillStyle = `rgba(${acc.split(',').map((c, j) => Math.round(+c + (+loss.split(',')[j] - +c) * bad)).join(',')},${shownDim})`;
          g.beginPath(); g.arc(x, topY - 22, 22, 0, 6.283); g.fill();
          // figures: root label rides the tip; fruit label sits beside the fruit
          const rOn = i < last ? E.P(t, RS[i] - 0.05, RS[i] + 0.2) : E.P(t, at.plungeEnd - 0.15, at.plungeEnd + 0.15);
          const fOn = i < last ? E.P(t, FS[i] - 0.05, FS[i] + 0.2) : E.P(t, at.plungeEnd - 0.1, at.plungeEnd + 0.2);
          E.css(rv[i], { top: (GY + len - 36) + 'px', opacity: rOn * shownDim, filter: `blur(${(1 - rOn) * 12}px)`, fontSize: (i === last ? 128 : 72) + 'px' });
          rv[i].textContent = i < last ? fmt(R * 100, kr) : fmt(R * 100, 1);
          E.css(fv[i], { top: (topY - 62) + 'px', opacity: fOn * shownDim, filter: `blur(${(1 - fOn) * 12}px)`, color: F < 0 ? 'var(--loss)' : 'var(--ink)' });
          fv[i].textContent = i < last ? fmt(F * 100, kf) : fmt(F * 100, 1);
        } else { rv[i].style.opacity = 0; fv[i].style.opacity = 0 }
      });
    },
  };
});
