// @shot {"props": ["aroll", "kinetic"], "anchors": ["in", "google", "makes", "own", "ai", "chips", "but", "still", "picked", "amd"]}
// CutArgument — the second frames as a collage argument on a fresh zine spread (stop-motion on 2s).
// Google side: Sundar Pichai's riso cut-out, the Google mark on a torn scrap, a pile of Google's own teal paper chips
// growing beneath them and "own AI chips" pasted under the pile. On "but" a scissor cut runs down the gutter and the
// whole Google side is shoved left to make room; AMD's CPU (an ink-black paper chip) is slapped on the right, a
// ransom-note PICKED is pasted glyph by scrap across the gutter, a marker arrow runs from Google to the chip, and the
// vermilion AMD scrap from the hook returns, pasted onto the chip.
'use strict';
E.shot('CutArgument', ctx => {
  const Z = E.zine, { at, cam } = ctx;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 4.6;
  const land = E.bez(.08, .55, .2, 1);
  const GLY = [
    { c: 'P', bg: Z.RED, f: Z.ARCH(900, 125), col: Z.INK, dy: 0, r: -6 },
    { c: 'I', bg: null, f: Z.SERIF, col: Z.INK, dy: 10, r: 4 },
    { c: 'C', bg: Z.TEAL, f: Z.ITAL, col: Z.PAPER, dy: -6, r: -3 },
    { c: 'K', bg: null, f: Z.ARCH(900, 112), col: Z.INK, dy: 8, r: 7 },
    { c: 'E', bg: Z.INK, f: Z.SERIF, col: Z.PAPER, dy: -4, r: -5 },
    { c: 'D', bg: '#B8996A', f: Z.ARCH(800, 125), col: Z.INK, dy: 6, r: 3 },
  ];
  const gT = [0, .05, .12, .17, .25, .30].map(x => at.picked + x);
  let grp, sund, gScrap, tG, chips = [], own, scrib, scribP, cut, cutP, cpu, tC, word, glyphs = [], arrow, arrP, headP, amd, tA, under, underP;
  const chip = (w, bg, die, name, label) => {
    const el = E.el(`<div data-asset="${name}" class="abs" style="width:${w}px;height:${w}px;transform-origin:50% 50%;filter:drop-shadow(3px 8px 7px rgba(40,22,6,.36))"></div>`);
    const pins = (css) => `<div class="abs" style="${css};background:repeating-linear-gradient(90deg,${Z.INK} 0 9px,rgba(0,0,0,0) 9px 20px);opacity:.82"></div>`;
    el.innerHTML = pins(`left:12%;top:-14px;width:76%;height:16px`) + pins(`left:12%;bottom:-14px;width:76%;height:16px`)
      + pins(`left:-${w * .38 + 14}px;top:${w / 2 - 8}px;width:76%;height:16px;transform:rotate(90deg)`) + pins(`right:-${w * .38 + 14}px;top:${w / 2 - 8}px;width:76%;height:16px;transform:rotate(90deg)`)
      + `<div class="abs" style="inset:0;background:${bg};clip-path:${Z.torn(w, w, w + name.length * 7, 4, 30)}"></div>`
      + `<div class="abs" style="left:${w * .2}px;top:${w * .2}px;width:${w * .6}px;height:${w * .6}px;background:${die};clip-path:${Z.torn(w * .6, w * .6, w * 3 + name.length, 3, 22)}"></div>`
      + (label ? `<div class="abs" style="left:0;right:0;top:${w * .5 - 16}px;text-align:center;${Z.ARCH(800, 125)};font-size:28px;line-height:1;color:${Z.PAPER};letter-spacing:.06em">${label}</div>` : '');
    return el;
  };
  return {
    win: [T, N + .45],
    keys: [[T, 478, 860, 1.025], [N, 478, 860, 1.05]],
    fast: [],
    events: [T, at.google, at.google + .11, at.google + .24, at.makes + .05, at.own, at.ai, at.chips + .05, at.chips + .25,
      at.but, at.but + .07, at.but + .14, at.still, at.still + .13, ...gT, at.picked + .37, at.amd, at.amd + .12, at.amd + .4],
    build() {
      cam.append(Z.spread());
      grp = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:478px 860px"></div>`);
      sund = E.el(`<img data-asset="cut-sundar" src="${E.asset('assets/cut-sundar.png')}" class="abs" style="width:507px;height:637px;transform-origin:50% 100%;filter:drop-shadow(4px 10px 9px rgba(40,22,6,.38))">`);
      gScrap = Z.scrap(360, 150, 101, Z.paperBg(), `<img src="${E.asset('assets/logo-google.png')}" style="position:absolute;left:30px;top:24px;width:300px;height:auto">`, 'google-scrap');
      gScrap.style.transformOrigin = '50% 50%';
      tG = Z.tapeEl(170, 46, 'tape-google');
      chips = [chip(250, '#2B7E9C', 'rgba(16,52,66,.85)', 'tpu-chip-3'), chip(250, '#25789A', 'rgba(16,52,66,.85)', 'tpu-chip-2'), chip(270, Z.TEAL, 'rgba(12,44,58,.9)', 'tpu-chip-1', 'TPU')];
      own = Z.scrap(470, 122, 107, Z.paperBg(), `<div style="position:absolute;left:28px;top:6px;${Z.ITAL};font-size:86px;line-height:1.15;color:${Z.INK};white-space:nowrap">own AI chips</div>`, 'own-slip');
      own.style.transformOrigin = '50% 50%';
      scrib = E.el(`<svg data-asset="pile-scribble" class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1920"><path fill="none" stroke="${Z.INK}" stroke-width="6" stroke-linecap="round"/></svg>`);
      scribP = scrib.querySelector('path');
      const sp = []; for (let i = 0; i <= 22; i++) { const a = -1.9 + i / 22 * (Math.PI * 2 + .6); sp.push([680 + Math.cos(a) * (215 + i), 1060 + Math.sin(a) * (205 - i * 1.2)]) }
      scribP.setAttribute('d', Z.handPath(sp, 113, 10));
      grp.append(chips[0], chips[1], chips[2], sund, gScrap, tG, own, scrib);
      cut = E.el(`<svg data-asset="gutter-cut" class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1920"><path fill="none" stroke="${Z.INK}" stroke-width="5" stroke-dasharray="22 14" stroke-linecap="round"/></svg>`);
      cutP = cut.querySelector('path'); cutP.setAttribute('d', Z.handPath([[512, 240], [506, 640], [515, 1040], [508, 1500]], 117, 6));
      cpu = chip(330, '#2A211C', 'rgba(120,104,88,.55)', 'cpu-chip');
      tC = Z.tapeEl(180, 48, 'tape-cpu');
      word = E.el(`<div data-asset="ransom-picked" class="abs" style="left:0;top:0;width:1080px;height:1920px;pointer-events:none"></div>`);
      GLY.forEach((g, i) => {
        const bg = g.bg || Z.paperBg();
        const el = E.el(`<div class="abs" style="width:74px;height:112px;transform-origin:50% 60%;filter:drop-shadow(2px 6px 5px rgba(40,22,6,.34))">`
          + `<div class="abs" style="inset:0;background:${bg};clip-path:${Z.torn(74, 112, 131 + i * 5, 4, 18)}"></div>`
          + `<div class="abs" style="left:0;right:0;top:8px;text-align:center;${g.f};font-size:88px;line-height:1.05;color:${g.col}">${g.c}</div></div>`);
        glyphs.push(el); word.appendChild(el);
      });
      arrow = E.el(`<svg data-asset="marker-arrow" class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1920"><path class="a" fill="none" stroke="${Z.RED}" stroke-width="10" stroke-linecap="round"/><path class="h" fill="none" stroke="${Z.RED}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
      arrP = arrow.querySelector('.a'); headP = arrow.querySelector('.h');
      arrP.setAttribute('d', Z.handPath([[300, 420], [380, 330], [470, 330], [540, 420], [585, 520]], 121, 6));
      headP.setAttribute('d', 'M548 488 L587 526 L604 474');
      amd = Z.scrap(250, 104, 127, Z.RED, `<img src="${E.asset('assets/logo-amd.png')}" style="position:absolute;left:24px;top:26px;width:202px;height:auto">`, 'amd-scrap');
      amd.style.transformOrigin = '50% 50%';
      tA = Z.tapeEl(150, 42, 'tape-amd-3');
      under = E.el(`<svg data-asset="marker-underline" class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1920"><path fill="none" stroke="${Z.RED}" stroke-width="9" stroke-linecap="round"/></svg>`);
      underP = under.querySelector('path'); underP.setAttribute('d', Z.handPath([[452, 1094], [580, 1088], [720, 1098], [882, 1086]], 137, 8));
      cam.append(grp, cut, cpu, tC, amd, tA, word, arrow, under);
    },
    render(t) {
      const s = Z.st(t);
      // ---- Google side ----
      let k = Z.slap(s, at.google), b = Z.boil(21, s, .8);
      Z.pose(sund, 170, 285, -2 + k.r * .6, .5 + .5 * k.s, k.o, b);
      k = Z.slap(s, at.google + .11); b = Z.boil(22, s);
      Z.pose(gScrap, 118, 852, -6 + k.r, k.s, k.o, b);
      let g = Z.grow(s, at.google + .24, 3);
      Z.pose(tG, 96, 846, -28, 1, g ? .95 : 0); tG.style.transform += ` scaleX(${g})`;
      const CH = [[505, 995, 11, at.chips + .05], [600, 945, -8, at.ai], [540, 905, 5, at.makes + .05]];
      chips.forEach((c, i) => { const [x, y, r, t0] = CH[i]; const kk = Z.slap(s, t0), bb = Z.boil(23 + i, s); Z.pose(c, x, y, r + kk.r, kk.s, kk.o, bb) });
      k = Z.slap(s, at.own); b = Z.boil(27, s);
      Z.pose(own, 282, 1300, -2 + k.r, k.s, k.o, b);
      g = Z.grow(s, at.chips + .25, 3);
      scribP.style.strokeDasharray = '2600'; scribP.style.strokeDashoffset = String(2600 * (1 - g)); scrib.style.opacity = g ? .9 : 0;
      // ---- "but": the gutter is cut, the Google side is shoved left (poses on 2s along one ease-out) ----
      const gc = Z.grow(s, at.but, 3, 2 / 30);
      cutP.style.strokeDasharray = gc ? '22 14' : '0 2000';
      cut.style.clipPath = `inset(0 0 ${((1 - gc) * 100).toFixed(1)}% 0)`; cut.style.opacity = gc ? 1 : 0;
      const u = land(E.P(s, at.but + .03, at.but + .30));
      grp.style.transform = `translate(${(36 - 306 * u).toFixed(1)}px,${(18 * u).toFixed(1)}px) scale(${(1.08 - .30 * u).toFixed(4)})`;
      // ---- AMD side ----
      k = Z.slap(s, at.still); b = Z.boil(31, s);
      Z.pose(cpu, 560, 470, -3 + k.r, k.s, k.o, b);
      g = Z.grow(s, at.still + .13, 3);
      Z.pose(tC, 760, 452, 22, 1, g ? .95 : 0); tC.style.transform += ` scaleX(${g})`;
      glyphs.forEach((el, i) => { const G = GLY[i], kk = Z.slap(s, gT[i]), bb = Z.boil(40 + i, s, .7); Z.pose(el, 452 + i * 72, 960 + G.dy, G.r + kk.r, kk.s, kk.o, bb) });
      const ga = Z.grow(s, at.picked + .04, 4, 2 / 30);
      arrP.style.strokeDasharray = '900'; arrP.style.strokeDashoffset = String(900 * (1 - ga)); arrow.style.opacity = ga ? 1 : 0;
      headP.style.opacity = s >= at.picked + .37 ? 1 : 0;
      k = Z.slap(s, at.amd); b = Z.boil(33, s);
      Z.pose(amd, 600, 582, 4 + k.r, k.s, k.o, b);
      g = Z.grow(s, at.amd + .12, 3);
      Z.pose(tA, 586, 566, -34, 1, g ? .95 : 0); tA.style.transform += ` scaleX(${g})`;
      g = Z.grow(s, at.amd + .4, 3);
      underP.style.strokeDasharray = '1000'; underP.style.strokeDashoffset = String(1000 * (1 - g)); under.style.opacity = g ? 1 : 0;
    },
  };
});
