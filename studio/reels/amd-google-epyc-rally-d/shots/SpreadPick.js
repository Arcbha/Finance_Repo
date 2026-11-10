// @shot {"props": [], "anchors": ["in", "google", "makes", "own", "ai", "chips", "but", "still", "picked", "amd", "until"]}
// SpreadPick — second frames (~5.1 – 9.8 s) as an editorial spread on GridCover's two-column regrid.
// Left column GOOGLE: a line drawing of its own AI chip (TPU) draws pin by pin; caption "Its own AI chip".
// On "but" a gutter bar draws down and the left column steps back; the right column (AMD head + folio figure, handed
// over by GridCover) gets a plain CPU drawing, its tag and the AMD mark; a pull-quote line builds across the foot of
// the spread; a feed rule runs from the CPU into the TPU (sets up row 6). No charts, no tiles: drawings, type, rules.
'use strict';
E.shot('SpreadPick', ctx => {
  const { at, cam } = ctx, S = E.SW, L = S.L, CW = S.CW;
  const UNTIL = at.until || (at.amd + .9);
  const expo = E.bez(.16, 1, .3, 1), land = E.bez(.08, .55, .2, 1), std = E.bez(.4, 0, .2, 1), wipe = E.bez(.25, .8, .25, 1),
    op = E.bez(.4, 0, .2, 1), heavy = E.bez(.65, 0, .3, 1), exitIn = E.bez(.5, 0, .8, .4);
  const P = E.P, lerp = E.lerp;
  // chip drawing: outer square sides, inner die, pins (irregular reaction offsets, never an even stagger)
  const chip = (x, y, s, pins, name) => {
    const g = E.el(`<div class="abs" data-asset="${name}" style="left:${x}px;top:${y}px;width:${s}px;height:${s}px"></div>`);
    const parts = [];
    const add = (st, o) => { const d = E.el(`<div class="abs" style="${st};background:${S.type};transform-origin:${o}"></div>`); g.append(d); parts.push(d); return d };
    const side = [add('left:0;top:0;width:100%;height:2px', '0 50%'), add('right:0;top:0;width:2px;height:100%', '50% 0'),
      add('left:0;bottom:0;width:100%;height:2px', '100% 50%'), add('left:0;top:0;width:2px;height:100%', '50% 100%')];
    const die = E.el(`<div class="abs" style="left:${s * .27}px;top:${s * .27}px;width:${s * .46}px;height:${s * .46}px;border:1px solid rgba(${S.greyRGB},.9)"></div>`); g.append(die);
    const pinEls = [];
    for (let k = 0; k < pins; k++) {
      const f = (k + 1) / (pins + 1);
      [['left', f, 'top', -18, 2, 16], ['left', f, 'top', s + 2, 2, 16], ['top', f, 'left', -18, 16, 2], ['top', f, 'left', s + 2, 16, 2]].forEach(([a, ff, b, off, w, h]) => {
        const d = E.el(`<div class="abs" style="${a}:${ff * s - 1}px;${b}:${off}px;width:${w}px;height:${h}px;background:rgba(${S.typeRGB},.7)"></div>`); g.append(d); pinEls.push(d);
      });
    }
    return { g, side, die, pinEls };
  };
  let fol,gHead, gHeadIn, tpu, tpuTag, cap, cws = [], gut, cpu, cpuTag, logo, quote, qws = [], feed, feedHead;
  const rollY = (el, k) => el.style.transform = `translateY(${(1 - k) * 105}%)`;
  const drawChip = (c, t, t0, sideGaps, pinSpan) => {
    c.side.forEach((d, j) => { const a = t0 + sideGaps[j], k = std(P(t, a, a + .16)); d.style.transform = j % 2 ? `scaleY(${k})` : `scaleX(${k})` });
    E.css(c.die, { opacity: op(P(t, t0 + .3, t0 + .45)), transform: `scale(${lerp(.86, 1, land(P(t, t0 + .3, t0 + .55)))})` });
    c.pinEls.forEach((d, j) => { const h = ((j * 7919) % 97) / 97, a = t0 + .38 + h * pinSpan; d.style.opacity = op(P(t, a, a + .08)) });
  };
  return {
    z: 6,
    win: [at.in, UNTIL + .35],
    keys: [[at.in, 478, 860, 1.022], [UNTIL, 478, 860, 1.04]],
    fast: [],
    events: [at.google, at.makes, at.makes + .3, at.own, at.ai, at.chips, at.chips + .36, at.but, at.but + .34, at.still, at.picked, at.amd, at.amd + .72],
    build() {
      gHead = E.el(`<div class="abs" data-asset="google-head" style="left:${L - 4}px;top:316px;height:124px;overflow:hidden;white-space:nowrap"></div>`);
      gHeadIn = E.el(`<div style="font:700 120px/124px ${S.face};letter-spacing:-.045em;color:${S.type}">GOOGLE</div>`); gHead.append(gHeadIn);
      tpu = chip(118, 560, 300, 4, 'tpu-drawing');
      tpuTag = E.el(`<div class="abs" data-asset="tpu-tag" style="left:${118 + 150 - 60}px;top:${560 + 150 - 20}px;width:120px;height:40px;overflow:hidden;text-align:center"><div style="font:600 30px/40px ${S.face};letter-spacing:.08em;color:${S.type}">TPU</div></div>`);
      cap = E.el(`<div class="abs" data-asset="own-caption" style="left:${L}px;top:920px;white-space:nowrap;font:500 50px/62px ${S.face};color:${S.type};letter-spacing:-.01em"></div>`);
      ['Its own', 'AI', 'chip'].forEach((w, j) => { const m = E.el(`<span style="display:inline-block;overflow:hidden;height:64px;vertical-align:top;margin-right:.26em"><span style="display:inline-block;${j === 0 ? '' : ''}">${w}</span></span>`); cap.append(m); cws.push(m.firstChild) });
      gut = E.el(`<div class="abs" data-asset="gutter-bar" style="left:${540 - 2}px;top:300px;width:5px;height:740px;background:${S.type};transform-origin:50% 0"></div>`);
      cpu = chip(618, 600, 260, 3, 'cpu-drawing');
      cpuTag = E.el(`<div class="abs" data-asset="cpu-tag" style="left:${618 + 130 - 60}px;top:${600 + 130 - 20}px;width:120px;height:40px;overflow:hidden;text-align:center"><div style="font:600 30px/40px ${S.face};letter-spacing:.08em;color:${S.type}">CPU</div></div>`);
      logo = E.el(`<div class="abs" data-asset="logo-amd-plate" style="left:618px;top:930px;width:240px;height:58px;overflow:hidden"><img src="${E.asset('assets/logo-amd.png')}" style="width:240px;height:auto;filter:invert(1) brightness(.95);display:block"></div>`);
      quote = E.el(`<div class="abs" data-asset="pull-quote" style="left:${L}px;top:1150px;white-space:nowrap;font:600 84px/96px ${S.wide};font-stretch:108%;color:${S.type};letter-spacing:-.02em"></div>`);
      ['Still', 'picked', 'AMD.'].forEach(w => { const m = E.el(`<span style="display:inline-block;overflow:hidden;height:98px;vertical-align:top;margin-right:.24em"><span style="display:inline-block">${w}</span></span>`); quote.append(m); qws.push(m.firstChild) });
      feed = E.el(`<div class="abs" data-asset="feed-rule" style="left:${118 + 300 + 22}px;top:${730}px;width:${618 - 22 - (118 + 300 + 22)}px;height:2px;background:rgba(${S.typeRGB},.85);transform-origin:100% 50%"></div>`);
      feedHead = E.el(`<div class="abs" style="left:${118 + 300 + 18}px;top:${722}px;width:0;height:0;border-top:9px solid transparent;border-bottom:9px solid transparent;border-right:16px solid ${S.type}"></div>`);
      fol = E.el(`<div class="abs" data-asset="folio-rule" style="left:566px;top:572px;width:312px;height:2px;background:rgba(${S.typeRGB},.8);transform-origin:0 50%"></div>`);
      cam.append(fol, gHead, tpu.g, tpuTag, cap, gut, cpu.g, cpuTag, logo, quote, feed, feedHead);
    },
    render(t) {
      // GOOGLE head: mask wipe left → right while it slides exactly one column
      const gk = expo(P(t, at.google - .04, at.google + .3));
      E.css(gHeadIn, { clipPath: `inset(-10px ${(1 - gk) * 100}% -10px 0)`, transform: `translateX(${-(1 - gk) * CW}px)` });
      // TPU drawing on "makes"; tag inside on "own"
      drawChip(tpu, t, at.makes, [0, .07, .16, .2], .5);
      rollY(tpuTag.firstChild, wipe(P(t, at.own - .02, at.own + .2)));
      E.css(tpuTag.firstChild, { opacity: op(P(t, at.own - .02, at.own + .12)) });
      // caption words
      [at.own - .2, at.ai, at.chips].forEach((a, j) => rollY(cws[j], wipe(P(t, a - .03, a + .2))));
      // "but": gutter bar draws down, the left column steps back
      const bk = heavy(P(t, at.but, at.but + .34));
      E.css(gut, { transform: `scaleY(${bk})` });
      const dim = lerp(1, .38, op(P(t, at.but + .05, at.but + .35)));
      [gHead, tpu.g, tpuTag, cap].forEach(el => el.style.opacity = dim);
      E.css(cap, { opacity: dim * (1 - exitIn(P(t, at.picked - .1, at.picked + .12))) });
      // right column: CPU drawing on "still", tag on "picked", AMD mark on "AMD"
      drawChip(cpu, t, at.still - .06, [0, .09, .13, .22], .4);
      rollY(cpuTag.firstChild, wipe(P(t, at.picked - .02, at.picked + .2)));
      const lk = expo(P(t, at.amd - .02, at.amd + .3));
      E.css(logo, { clipPath: `inset(0 ${(1 - lk) * 100}% 0 0)` });
      E.css(logo.firstChild, { transform: `translateX(${-(1 - lk) * CW * .5}px)` });
      E.css(fol, { transform: `scaleX(${std(P(t, at.chips + .36, at.chips + .58))})` });
      // pull-quote line across the foot of the spread
      [at.still, at.picked, at.amd].forEach((a, j) => rollY(qws[j], wipe(P(t, a - .02, a + .22))));
      // feed rule: CPU → TPU, the hold stays alive
      const fk = std(P(t, at.amd + .3, at.amd + .75));
      E.css(feed, { transform: `scaleX(${fk})` });
      E.css(feedHead, { opacity: op(P(t, at.amd + .68, at.amd + .8)) });
    },
  };
});
