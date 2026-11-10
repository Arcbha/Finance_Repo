// @shot {"props": ["fig", "aroll", "kinetic"], "anchors": ["in", "amd", "your", "nasdaq", "fund", "it", "jumped", "thirteen", "percent"]}
// TearHook — collage-zine hook (0 → "Google"). A paste-up on kraft stock, animated in stop-motion on 2s:
// AMD on a vermilion scrap and a riso cut-out of Lisa Su are already pasted at frame 0; "in your" / NASDAQ-100 / fund
// are pasted onto the lower half of the sheet. On "It just" the sheet starts to tear from the left edge in four
// accelerating steps (the gap shows vermilion underneath); on "jumped" the lower half rips away and takes the fund
// labels with it, revealing the word that was under the paper all along; the figure is slapped on as a paper tag.
// Exit: the whole page peels off from the bottom-right corner (curl + its kraft back) onto the next spread.
'use strict';
E.shot('TearHook', ctx => {
  const Z = E.zine, { props: p, at, cam } = ctx;
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 5.2;
  const tIt = at.it, tJ = at.jumped, tF = at.thirteen, tP = at.percent;
  const tears = [tIt, tIt + .14, tIt + .27, tIt + .39];          // accelerating gaps .14 / .13 / .12 → the rip
  const tips = [170, 390, 610, 830], angs = [-.6, -1.2, -1.9, -2.7];
  const FL = [[12, 70, -4], [36, 210, -7.5], [70, 450, -11], [110, 790, -15], [150, 1200, -19]];
  const HOP = [[-52, -2.2], [-30, 1.0], [-40, -.4], [-34, 0]];
  const peel0 = N - .36, peel1 = N - .03;
  const heavy = E.bez(.65, 0, .3, 1);
  // tear line in world coords (seeded jag), page-local = world + (60, 100)
  const tearY = x => 960 + (x / 1080) * 45;
  const TL = []; for (let i = 0; i <= 54; i++) { const x = -60 + i * (1200 / 54); TL.push([x, tearY(x) + (Z.hash(41, i) - .5) * 18 + (Z.hash(43, i) > .86 ? (Z.hash(47, i) - .5) * 30 : 0)]) }
  const L = q => [q[0] + 60, q[1] + 100];
  const upPoly = Z.poly([[0, 0], [1200, 0], ...TL.slice().reverse().map(L)]);
  const lowPoly = Z.poly([...TL.map(L), [1200, 2120], [0, 2120]]);
  const upBand = Z.poly([...TL.map(L), ...TL.slice().reverse().map((q, i) => L([q[0], q[1] - 7 - Z.hash(51, i) * 7]))]);
  const lowBand = Z.poly([...TL.map(L), ...TL.slice().reverse().map((q, i) => L([q[0], q[1] + 6 + Z.hash(53, i) * 9]))]);
  // peel geometry (page-local)
  const PW = 1200, PH = 2120, C = [PW, PH], dl = Math.hypot(.5, 1), D = [-.5 / dl, -1 / dl];
  const Dfull = (0 - C[0]) * D[0] + (0 - C[1]) * D[1];
  let pocket, light, back, page, flapWrap, flap, under, jumped, figTag, dayTag, loop, loopPath, kUp, bUp, low, kLow, bLow, your, nasdaq, nasIn, fund, lisa, amd, tA1, tA2, tFig;
  const figTxt = p.fig.pct !== undefined ? E.figAny(p.fig, 1) : E.fig({ pct: p.fig.value }, 1);   // computed from prices.json, never typed
  return {
    win: [T, N],
    keys: [[T, 478, 860, 1.0], [tP + .4, 478, 860, 1.025], [N, 478, 860, 1.025]],
    fast: [],
    events: [T, T + .27, T + .40, at.your, at.nasdaq, at.fund, ...tears, tJ, tJ + .07, tJ + .2, tF, tF + .14, tF + .42, tP + .05, peel0, peel0 + .2, peel1],
    build() {
      cam.append(Z.spread());
      const pageWrap = E.el(`<div class="abs" style="left:-60px;top:-100px;width:${PW}px;height:${PH}px;filter:drop-shadow(10px 16px 18px rgba(30,18,6,.42))"></div>`);
      page = E.el(`<div class="abs" style="left:0;top:0;width:${PW}px;height:${PH}px"></div>`);
      const inner = E.el(`<div class="abs" style="left:60px;top:100px;width:1080px;height:1920px"></div>`);
      under = E.el(`<div data-asset="kraft-under" class="abs" style="left:-60px;top:-100px;width:${PW}px;height:${PH}px;background:radial-gradient(70% 42% at 42% 62%,rgba(255,246,226,.22),rgba(255,246,226,0) 60%),radial-gradient(120% 70% at 45% 60%,rgba(0,0,0,0) 45%,rgba(50,28,8,.5)),url('${E.asset('assets/zine-kraft.jpg')}') center/${PW}px ${PH}px"></div>`);
      jumped = E.el(`<div data-asset="jumped-word" class="abs" style="left:64px;top:1002px;${Z.SERIF};font-size:220px;line-height:1;letter-spacing:-.02em;white-space:nowrap;transform-origin:30% 60%">
        <span style="position:absolute;left:0;top:0;color:${Z.PAPER};-webkit-text-stroke:22px ${Z.PAPER};text-shadow:8px 10px 0 rgba(27,21,18,.55)" aria-hidden="true">jumped</span><span style="position:relative;color:${Z.RED}">jumped</span></div>`);
      kUp = E.el(`<div data-asset="riso-sheet" class="abs" style="left:-60px;top:-100px;width:${PW}px;height:${PH}px;background:url('${E.asset('assets/zine-ink.jpg')}') center/${PW}px ${PH}px;clip-path:${upPoly}"></div>`);
      bUp = E.el(`<div data-asset="tear-edge" class="abs" style="left:-60px;top:-100px;width:${PW}px;height:${PH}px;background:#EADCC2;clip-path:${upBand};opacity:0"></div>`);
      low = E.el(`<div class="abs" style="left:-60px;top:-100px;width:${PW}px;height:${PH}px"></div>`);
      kLow = E.el(`<div data-asset="riso-sheet" class="abs" style="left:0;top:0;width:${PW}px;height:${PH}px;background:url('${E.asset('assets/zine-ink.jpg')}') center/${PW}px ${PH}px;clip-path:${lowPoly}"></div>`);
      bLow = E.el(`<div class="abs" style="left:0;top:0;width:${PW}px;height:${PH}px;background:#EADCC2;clip-path:${lowBand};opacity:0"></div>`);
      your = Z.scrap(330, 124, 61, Z.paperBg(), `<div style="position:absolute;left:30px;top:6px;${Z.ITAL};font-size:86px;line-height:1.15;color:${Z.INK};white-space:nowrap">in your</div>`, 'your-slip');
      nasdaq = E.el(`<div data-asset="nasdaq-tape" class="abs" style="width:690px;height:118px"></div>`);
      nasIn = E.el(`<div class="abs" style="inset:0;background:rgba(236,224,190,.94);clip-path:polygon(0 6%,3% 0,97% 0,100% 12%,98% 30%,100% 50%,98% 70%,100% 88%,97% 100%,3% 100%,0 90%,2% 70%,0 50%,2% 30%);box-shadow:inset 0 0 22px rgba(255,255,255,.4)">
          <div style="position:absolute;left:34px;top:14px;${Z.ARCH(900, 112)};font-size:86px;line-height:1;color:${Z.INK};letter-spacing:.005em;white-space:nowrap">NASDAQ-100</div></div>`);
      nasdaq.appendChild(nasIn);
      fund = Z.scrap(250, 120, 67, Z.paperBg(), `<div style="position:absolute;left:34px;top:4px;${Z.ITAL};font-size:86px;line-height:1.15;color:${Z.INK}">fund</div>`, 'fund-slip');
      pocket = Z.scrap(860, 470, 59, '#E8E2D6', `<svg style="position:absolute;left:0;top:0" width="860" height="470"><path d="M6 8 L430 250 L854 8" fill="rgba(60,50,40,.10)" stroke="rgba(60,50,40,.35)" stroke-width="3"/></svg>`, 'fund-envelope');
      pocket.style.transformOrigin = '50% 0';
      low.append(kLow, bLow, pocket, your, nasdaq, fund);
      [your, nasdaq, fund].forEach(el => { el.style.transformOrigin = '50% 50%' });
      back = Z.scrap(900, 590, 73, '#E4DFD4', ``, 'newsprint-scrap');
      back.style.transformOrigin = '50% 50%';
      lisa = E.el(`<img data-asset="cut-lisa" src="${E.asset('assets/cut-lisa.png')}" class="abs" style="width:860px;height:616px;transform-origin:50% 100%;filter:drop-shadow(4px 10px 9px rgba(40,22,6,.38))">`);
      amd = Z.scrap(610, 232, 71, Z.RED, `<div style="position:absolute;left:34px;top:4px;${Z.ARCH(900, 125)};font-size:210px;line-height:1.05;color:${Z.INK};letter-spacing:-.01em">AMD</div>`, 'amd-scrap');
      amd.style.transformOrigin = '40% 55%';
      tA1 = Z.tapeEl(190, 50, 'tape-amd-1'); tA2 = Z.tapeEl(170, 48, 'tape-amd-2'); tFig = Z.tapeEl(200, 52, 'tape-fig');
      figTag = Z.scrap(790, 236, 79, Z.paperBg(), `<div style="position:absolute;left:0;right:0;top:-2px;text-align:center;${Z.SERIF};font-size:210px;line-height:1.1;color:${Z.INK};letter-spacing:-.015em;white-space:nowrap">${E.esc(figTxt)}</div>`, 'fig-tag');
      figTag.style.transformOrigin = '50% 50%';
      dayTag = Z.scrap(250, 58, 83, Z.TEAL, `<div style="position:absolute;left:0;right:0;top:12px;text-align:center;${Z.ARCH(800, 125)};font-size:28px;line-height:1;color:${Z.PAPER};letter-spacing:.04em">IN A DAY</div>`, 'day-tag');
      loop = E.el(`<svg data-asset="marker-loop" class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1920" viewBox="0 0 1080 1920"><path fill="none" stroke="${Z.RED}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
      loopPath = loop.querySelector('path');
      const lp = []; for (let i = 0; i <= 26; i++) { const a = -2.6 + i / 26 * (Math.PI * 2 + .5); lp.push([478 + Math.cos(a) * (440 + i * 1.5), 1382 + Math.sin(a) * (150 - i * .8)]) }
      loopPath.setAttribute('d', Z.handPath(lp, 91, 9));
      light = E.el(`<div data-asset="desk-light" class="abs" style="left:-60px;top:-100px;width:1200px;height:2120px;pointer-events:none;mix-blend-mode:multiply;background:radial-gradient(70% 50% at 45% 44%,rgba(255,255,255,1) 40%,rgba(200,180,160,1) 72%,rgba(120,100,84,1) 100%)"></div>`);
      const sheetW = E.el(`<div class="abs" style="left:-60px;top:-100px;width:${PW}px;height:${PH}px;transform-origin:600px 1000px;transform:rotate(-5deg);filter:drop-shadow(6px 12px 14px rgba(30,16,4,.45))"></div>`);
      const sheet = E.el(`<div data-asset="riso-sheet-edge" class="abs" style="left:0;top:0;width:${PW}px;height:${PH}px;clip-path:${Z.torn(1000, 1720, 141, 7, 28).replace(/(-?\d+(\.\d+)?)px (-?\d+(\.\d+)?)px/g, (m, x, _, y) => `${(+x + 100).toFixed(1)}px ${(+y + 220).toFixed(1)}px`)}"></div>`);
      sheet.append(kUp, bUp, low); sheetW.appendChild(sheet);
      inner.append(under, jumped, sheetW, back, lisa, amd, tA1, tA2, figTag, tFig, dayTag, loop, light);
      page.appendChild(inner); pageWrap.appendChild(page);
      flapWrap = E.el(`<div class="abs" style="left:-60px;top:-100px;width:${PW}px;height:${PH}px;filter:drop-shadow(-12px -8px 16px rgba(30,18,6,.42))"></div>`);
      flap = E.el(`<div data-asset="page-curl" class="abs" style="left:0;top:0;width:${PW}px;height:${PH}px;background:linear-gradient(333deg,rgba(80,70,55,.34),rgba(255,252,244,.5) 46%,rgba(80,70,55,.2)),url('${E.asset('assets/zine-paper.jpg')}') center/700px 700px;clip-path:polygon(0 0,0 0,0 0)"></div>`);
      flapWrap.appendChild(flap);
      cam.append(pageWrap, flapWrap);
    },
    render(t) {
      const s = Z.st(t);                                         // the stop-motion clock (poses on 2s)
      // ---- AMD scrap: already mid-slap at frame 0, two tape strips pressed on ----
      let k = Z.slap(s, T - 2 / 30), b = Z.boil(1, s);
      let jy = 0, jr = 0;
      if (s >= tJ) { const i = Math.min(2, Math.floor((s - tJ) * 15 + 1e-6)); jy = [-20, 6, 0][i]; jr = [-2.5, 1, 0][i] }
      Z.pose(amd, 62, 298 + jy, -9 + jr, k.s, k.o, b);
      const g1 = Z.grow(s, T + .27, 3), g2 = Z.grow(s, T + .40, 3);
      Z.pose(tA1, 28 + b.x, 286 + jy, -31, 1, g1 ? .95 : 0); tA1.style.transform += ` scaleX(${g1})`;
      Z.pose(tA2, 560 + b.x, 468 + jy, -24, 1, g2 ? .95 : 0); tA2.style.transform += ` scaleX(${g2})`;
      // ---- newsprint backing scrap behind her (pasted first, frame 0) ----
      k = Z.slap(s, T - 4 / 30); b = Z.boil(9, s, .5);
      Z.pose(back, 150, 338 + jy * .4, -3 + k.r * .4, .5 + .5 * k.s, 1, b);
      // ---- Lisa Su cut-out: pressed down at frame 0, hops on "jumped" ----
      k = Z.slap(s, T - 3 / 30); b = Z.boil(2, s, .8);
      let hy = 0, hr = 0;
      if (s >= tJ) { const i = Math.min(3, Math.floor((s - tJ) * 15 + 1e-6)); hy = HOP[i][0]; hr = HOP[i][1] }
      Z.pose(lisa, 250, 372 + hy, 1.5 + hr, .5 + .5 * k.s, 1, b);
      // ---- labels pasted on the lower half of the sheet ----
      k = Z.slap(s, at.your - .1); b = Z.boil(10, s, .4);
      Z.pose(pocket, 50, 1100, -6 + k.r * .3, .6 + .4 * k.s, k.o, b);
      k = Z.slap(s, at.your); b = Z.boil(3, s);
      Z.pose(your, 140, 1150, -9 + k.r, k.s, k.o, b);
      const gN = Z.grow(s, at.nasdaq, 4, 2 / 30); b = Z.boil(4, s, .7);
      Z.pose(nasdaq, 110, 1290, -5, 1, gN ? 1 : 0, b); nasIn.style.clipPath = `inset(0 ${((1 - gN) * 100).toFixed(1)}% 0 0)`;
      nasIn.style.webkitClipPath = nasIn.style.clipPath;
      k = Z.slap(s, at.fund); b = Z.boil(5, s);
      Z.pose(fund, 640, 1392, 4 + k.r, k.s, k.o, b);
      // ---- the tear: four accelerating steps from the left edge, then the rip on "jumped" ----
      let step = -1; tears.forEach((tt, i) => { if (s >= tt) step = i });
      const torn = step >= 0;
      bUp.style.opacity = torn ? 1 : 0; bLow.style.opacity = torn ? 1 : 0;
      if (s >= tJ) {
        const i = Math.floor((s - tJ) * 15 + 1e-6);
        if (i >= FL.length) low.style.opacity = 0;
        else {
          const [dx, dy, r] = FL[i], px = 1200, py = tearY(1140) + 100;
          low.style.opacity = 1; low.style.transformOrigin = `${px}px ${py}px`;
          low.style.transform = `translate(${dx}px,${dy}px) rotate(${r}deg)`;
        }
      } else if (torn) {
        const px = tips[step] + 60, py = tearY(tips[step]) + 100;
        low.style.opacity = 1; low.style.transformOrigin = `${px}px ${py}px`; low.style.transform = `rotate(${angs[step]}deg)`;
      } else { low.style.opacity = 1; low.style.transform = 'none' }
      // the word under the paper settles as the paper leaves
      k = Z.slap(s, tJ + 1 / 30); b = Z.boil(6, s, .6);
      Z.pose(jumped, 64, 1002, -7, s >= tJ ? k.s * .5 + .5 : 1, 1, b);
      // ---- the figure: a paper tag slapped on, taped, a teal tag, a marker loop ----
      k = Z.slap(s, tF); b = Z.boil(7, s);
      Z.pose(figTag, 84, 1262, -6 + k.r, k.s, k.o, b);
      const gT = Z.grow(s, tF + .14, 3);
      Z.pose(tFig, 60 + b.x, 1252, -38, 1, gT ? .95 : 0); tFig.style.transform += ` scaleX(${gT})`;
      k = Z.slap(s, tF + .42); b = Z.boil(8, s);
      Z.pose(dayTag, 600, 1236, 5 + k.r, k.s, k.o, b);
      const gL = Z.grow(s, tP + .05, 4, 2 / 30);
      loopPath.style.strokeDasharray = '4200'; loopPath.style.strokeDashoffset = String(4200 * (1 - gL));
      loop.style.opacity = gL ? 1 : 0;
      // ---- exit: the page peels off from the bottom-right corner, in poses on 2s ----
      const u = E.P(s, peel0, peel1), dist = u <= 0 ? -1 : Dfull * 1.02 * heavy(u);
      if (u <= 0) { page.style.clipPath = 'none'; flap.style.clipPath = 'polygon(0 0,0 0,0 0)' }
      else {
        const keep = Z.clipRect(PW, PH, C, D, dist, true), gone = Z.clipRect(PW, PH, C, D, dist, false);
        page.style.clipPath = Z.poly(keep);
        flap.style.clipPath = Z.poly(Z.reflect(gone, C, D, dist));
      }
    },
  };
});
