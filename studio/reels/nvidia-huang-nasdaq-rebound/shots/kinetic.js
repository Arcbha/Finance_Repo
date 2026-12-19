// kinetic.js — the kinetic A-roll opening of nvidia-huang-nasdaq-rebound (0 → "According", ≈ 12 s), editor 2026-11-10:
// "We had decided to have A-roll kinetic visuals … make aesthetic, cool kinetic motion for this story and then pull the
// tiles graphics in." The material is the market's own: a SPLIT-FLAP QUOTE BOARD at night. Big flap cells are the type
// (hero ≈ 220 px figure · 84 px price row · 46 px date flap · 26 px tags); every number arrives as flaps that fold over,
// so a count is a physical flicker burst, never a scramble (monotone counts only, PLAYBOOK T7).
//   FlapHook   (0 → "The")      pinned NVIDIA wordmark + the −8.8% board folding in cell by cell (a 2–3-frame flap
//                               burst, gaps 0.07 / 0.09 / 0.05 / 0.09 s, readable by 0.33 s); NVDA / DAY LOW / FRI→MON / ₹→$ / ▼ snap around it at uneven gaps; "hurt" bleeds
//                               the wordmark red and drops the board a notch.
//   GreenSlam  ("The" → "but")  the board collapses into one red chip; on "Nasdaq" a green field bursts out of a giant ▲
//                               that slams in, up-ticks flicker in around it, NASDAQ 100 / COMPOSITE chips; all lift on "rose".
//   PriceDrop  ("but" → "Even") Friday's close as flap type on a dashed level; on "fell" the row physically drops and its
//                               flaps count down to Monday's low while a red candle grows under it; the board returns as
//                               the hero on "almost 9%", DAY LOW on "one"; a ~1 s still read that stays alive (release).
//   RivalSnap  ("Even" → "According") the figure flips away and the red Nvidia tile of the market wall lands where it
//                               was; the rivals wake and flip green (world.js), the board returns small under the red tile,
//                               green ▲ under the rivals; on "went" the wall's tiles are pulled in from the camera around
//                               the trio and the green wave runs on "up" → WallCase continues the same world.
// Curves (studio/TRANSITIONS.md): land E.bez(.08,.55,.2,1) snaps/chips/text · heavy E.bez(.65,0,.3,1) slams/hero ·
// whip E.bez(.8,0,.2,1) wipes/collapse · opacity E.bez(.4,0,.2,1) · scale E.bez(.2,0,0,1) · exits E.bez(.5,0,.8,.4) ·
// fall E.bez(.32,0,.67,0) (a price that drops accelerates) · strike draws E.bez(.4,0,.2,1). Linear: none.
// The layer lives INSIDE the world (between the wall and the rail/caption UI), so the hand-off has no seam.
'use strict';
(() => {
  const { P, lerp, css } = E, B = E.bez;
  const land = B(.08, .55, .2, 1), heavy = B(.65, 0, .3, 1), whip = B(.8, 0, .2, 1), fade = B(.4, 0, .2, 1), soft = B(.2, 0, 0, 1),
    exitE = B(.5, 0, .8, .4), fall = B(.32, 0, .67, 0), strike = B(.4, 0, .2, 1), fold = B(.55, 0, 1, .45), ease = B(.25, .1, .25, 1);
  const G = () => E.T.gainRGB, L = () => E.T.lossRGB, I = () => E.T.inkRGB;
  const pulse = (t, t0, len = .6) => { const u = t - t0; return u <= 0 ? 0 : land(P(u, 0, .08)) * (1 - land(P(u, 0, len))) };
  const tri = (up, w, col) => `<div style="width:0;height:0;border-left:${w / 2}px solid transparent;border-right:${w / 2}px solid transparent;${up ? 'border-bottom' : 'border-top'}:${Math.round(w * .82)}px solid ${col}"></div>`;

  const kx = E.kx = { at: {}, fig: {}, built: false, lastT: null, camAt: null };
  const A = k => kx.at[k] ?? 1e9;
  kx.reg = (ctx, anchors) => {
    Object.assign(kx.at, anchors);
    if (ctx.props.low) kx.fig.low = ctx.props.low; if (ctx.props.prev) kx.fig.prev = ctx.props.prev;
  };
  const pct = () => ({ pct: (kx.fig.low.value / kx.fig.prev.value - 1) * 100 });

  // ---- split-flap cell: two static halves + two folding flaps (top folds down over the old value, bottom unfolds the new)
  const cellHTML = (w, h, fs, glyph) => {
    const r = Math.round(Math.min(w, h) * .11), ink = I();
    const top = `linear-gradient(180deg,rgba(255,255,255,.12),rgba(255,255,255,.045)),rgba(${ink},.97)`;
    const bot = `linear-gradient(180deg,rgba(255,255,255,.015),rgba(255,255,255,.07)),rgba(${ink},.97)`;
    const g = dy => `<div class="g" style="position:absolute;left:0;top:${dy}px;width:${w}px;height:${h}px;line-height:${h}px;text-align:center;font-size:${fs}px;font-weight:650;letter-spacing:-.02em;white-space:pre;${glyph}"></div>`;
    const half = (cls, y, bg, origin, rad) => `<div class="abs ${cls}" style="left:0;top:${y}px;width:${w}px;height:${h / 2}px;overflow:hidden;border-radius:${rad};background:${bg};${origin ? `transform-origin:${origin};backface-visibility:hidden;display:none;` : ''}">${g(-y)}${origin ? '<div class="abs sh" style="left:0;top:0;width:100%;height:100%;background:#000;opacity:0"></div>' : ''}</div>`;
    return `<div class="abs fc" style="top:0;width:${w}px;height:${h}px;perspective:${Math.round(h * 4)}px;border-radius:${r}px;box-shadow:0 ${Math.round(h * .07)}px ${Math.round(h * .22)}px rgba(0,0,0,.5),inset 0 0 0 1px rgba(255,255,255,.07)">
      ${half('hT', 0, top, '', `${r}px ${r}px 0 0`)}${half('hB', h / 2, bot, '', `0 0 ${r}px ${r}px`)}
      ${half('fT', 0, top, '50% 100%', `${r}px ${r}px 0 0`)}${half('fB', h / 2, bot, '50% 0', `0 0 ${r}px ${r}px`)}
      <div class="abs" style="left:0;top:${h / 2 - 1}px;width:${w}px;height:2px;background:rgba(0,0,0,.8)"></div></div>`;
  };
  const mkRow = (parent, widths, h, fs, glyph, gap) => {
    let x = 0;
    return widths.map(w => {
      const el = E.el(cellHTML(w, h, fs, glyph)); el.style.left = x + 'px'; x += w + gap; parent.append(el);
      const q = c => el.querySelector('.' + c), o = { el, cache: {} };
      for (const k of ['hT', 'hB', 'fT', 'fB']) { o[k] = q(k); o['g' + k] = o[k].firstChild }
      o.gfT.style.filter = o.gfB.style.filter = 'blur(2.4px)';           // a folding flap is mid-motion: soft, never a resting read
      o.shT = o.fT.lastChild; o.shB = o.fB.lastChild;
      return o;
    });
  };
  const setTxt = (o, k, s) => { if (o.cache[k] !== s) { o['g' + k].textContent = s; o.cache[k] = s } };
  // steps: [[t, char, dur], …] (first = [-1e9, initial]); the cell shows the flap between the last two at time t
  const drawCell = (o, steps, t) => {
    let i = 0; for (let j = 1; j < steps.length; j++) if (t >= steps[j][0]) i = j;
    const cur = steps[i][1], prev = i ? steps[i - 1][1] : cur, f = i ? (t - steps[i][0]) / (steps[i][2] || .1) : 1;
    setTxt(o, 'hT', cur);
    if (f >= 1 || prev === cur) { setTxt(o, 'hB', cur); o.fT.style.display = 'none'; o.fB.style.display = 'none'; return }
    setTxt(o, 'hB', prev); setTxt(o, 'fT', prev); setTxt(o, 'fB', cur);
    const a = P(f, 0, .5), b = P(f, .5, 1);
    o.fT.style.display = a < 1 ? 'block' : 'none'; o.fB.style.display = f >= .5 ? 'block' : 'none';
    o.fT.style.transform = `rotateX(${(-90 * fold(a)).toFixed(1)}deg)`; o.shT.style.opacity = (.6 * fold(a)).toFixed(3);
    o.fB.style.transform = `rotateX(${(90 * (1 - land(b))).toFixed(1)}deg)`; o.shB.style.opacity = (.5 * (1 - b)).toFixed(3);
  };
  // a sequence of whole strings → per-cell steps (only cells whose character changes fold); off(ci, k) = uneven offsets
  const cellSteps = (seq, n, off) => Array.from({ length: n }, (_, ci) => {
    const st = [[-1e9, seq[0][1][ci] ?? ' ']];
    seq.slice(1).forEach(([t0, s, d], k) => { const ch = s[ci] ?? ' '; if (ch !== st[st.length - 1][1]) st.push([t0 + off(ci, k + 1, seq[k + 1]), ch, d]) });
    return st;
  });

  let blk, kroot, kg, bdw, hk, mark, tkNv, tkLow, dRow, dCells, coin, coinF, coinB, ticks, bd, bdCells, chip, gs, flood, big, ups, idx, pd, line, pRow, pCells,
    ghost, tkFri, smLogo, candle, wick, ring, ringDot, tkMon, tkLow2, rvUps, steps = null;

  const tag = (id, text, extra = '') => `<div class="abs" data-asset="${id}" style="height:44px;padding:0 16px;border-radius:10px;display:flex;align-items:center;gap:10px;background:rgba(255,255,255,.08);box-shadow:inset 0 0 0 1px rgba(255,255,255,.22);font-size:26px;font-weight:600;letter-spacing:.12em;color:#fff;white-space:nowrap;opacity:0;${extra}">${text}</div>`;

  kx.ensure = () => {
    if (kx.built) return; kx.built = true;
    E.nv.ensure();
    const g = G(), l = L(), ink = I(), logo = E.asset('assets/logo-nvidia.png');
    kroot = E.el(`<div class="abs" id="kxlayer" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden"></div>`);
    const wr = $('nvworld'); wr.insertBefore(kroot, wr.lastChild);           // above the wall, under the rail + caption scrims
    kg = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`); kroot.append(kg);

    // ---- beat 1 · FlapHook
    hk = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:478px 880px"></div>`); kroot.append(hk);
    mark = E.el(`<div class="abs" data-asset="nv-wordmark" style="left:178px;top:598px;width:600px;height:110px;-webkit-mask:url('${logo}') center/contain no-repeat;mask:url('${logo}') center/contain no-repeat;background:#fff"></div>`);
    tkNv = E.el(tag('ticker-tag', 'NVDA', 'left:95px;top:1032px'));
    tkLow = E.el(tag('hook-meta', 'DAY LOW', `left:861px;top:1032px;background:rgba(${l},.2);box-shadow:inset 0 0 0 1px rgba(${l},.85)`));
    dRow = E.el(`<div class="abs" data-asset="date-flap" style="left:${478 - 72}px;top:1022px;width:144px;height:64px;opacity:0"></div>`);
    coin = E.el(`<div class="abs" data-asset="inr-usd" style="left:${478 - 52}px;top:1118px;width:104px;height:104px;perspective:520px;opacity:0">
      <div class="abs cf" style="left:0;top:0;width:104px;height:104px;border-radius:52px;background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.3),rgba(255,255,255,.05) 62%),rgba(${ink},.96);box-shadow:inset 0 0 0 3px rgba(255,255,255,.75),0 12px 30px rgba(0,0,0,.45);display:flex;align-items:center;justify-content:center;font-size:58px;font-weight:600;color:#fff;backface-visibility:hidden">₹</div>
      <div class="abs cb" style="left:0;top:0;width:104px;height:104px;border-radius:52px;background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.3),rgba(255,255,255,.05) 62%),rgba(${ink},.96);box-shadow:inset 0 0 0 3px rgba(${g},.95),0 12px 30px rgba(0,0,0,.45);display:flex;align-items:center;justify-content:center;font-size:58px;font-weight:600;color:#fff;backface-visibility:hidden;transform:rotateY(180deg)">$</div></div>`);
    coinF = coin.querySelector('.cf'); coinB = coin.querySelector('.cb');
    ticks = E.el(`<div class="abs" data-asset="sell-ticks" style="left:${478 - 40}px;top:1110px;width:80px;height:170px;opacity:0">${[0, 1, 2].map(i => `<div class="abs" style="left:17px;top:${i * 56}px;opacity:0">${tri(false, 46, `rgb(${l})`)}</div>`).join('')}</div>`);
    hk.append(mark, tkNv, tkLow, dRow, coin, ticks);
    dCells = mkRow(dRow, [44, 44, 44], 64, 46, 'color:#fff', 6);

    // the −8.8% board: the reel's repeatable asset (hook figure → hero again on "almost 9%" → a tag under the red tile)
    bdw = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:478px 880px"></div>`); kroot.append(bdw);
    bd = E.el(`<div class="abs" data-asset="flap-figure" style="left:${478 - 383}px;top:0;width:766px;height:250px;transform-origin:383px 125px;opacity:0"></div>`); bdw.append(bd);
    bdCells = mkRow(bd, [140, 150, 76, 150, 210], 250, 220, `color:var(--loss);text-shadow:0 0 34px rgba(${l},.45)`, 10);

    // ---- beat 2 · GreenSlam
    gs = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;display:none"></div>`); kroot.append(gs);
    flood = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:radial-gradient(640px 900px at 478px 850px,rgba(${g},1) 0%,rgba(${g},.78) 42%,rgba(${g},.34) 100%),rgba(${ink},1)"></div>`);
    big = E.el(`<div class="abs" data-asset="nasdaq-up" style="left:${478 - 200}px;top:${850 - 190}px;width:400px;height:340px;transform-origin:200px 220px"><svg width="400" height="340" style="overflow:visible"><polygon points="200,22 382,322 18,322" fill="#fff" stroke="#fff" stroke-width="36" stroke-linejoin="round"/></svg></div>`);
    const UPS = [[170, 640], [792, 676], [132, 902], [826, 938], [262, 1062], [706, 1046]];
    ups = E.el(`<div class="abs" data-asset="up-ticks" style="left:0;top:0;width:1080px;height:1300px;opacity:0">${UPS.map(([x, y]) => `<div class="abs" style="left:${x - 27}px;top:${y - 22}px;opacity:0">${tri(true, 54, 'rgba(255,255,255,.92)')}</div>`).join('')}</div>`);
    idx = E.el(`<div class="abs" style="left:0;top:1112px;width:956px;display:flex;justify-content:center;gap:16px">
      ${['NASDAQ 100', 'COMPOSITE'].map((s, i) => `<div data-asset="idx-${i ? 'comp' : 'ndx'}" style="height:44px;padding:0 16px;border-radius:10px;display:flex;align-items:center;gap:12px;background:rgba(0,0,0,.32);box-shadow:inset 0 0 0 1px rgba(255,255,255,.4);font-size:26px;font-weight:600;letter-spacing:.12em;color:#fff;white-space:nowrap;opacity:0">${s}${tri(true, 24, '#fff')}</div>`).join('')}</div>`);
    // SplatHook (2026-11-10) ends on a white flash → black: GreenSlam opens from that black, the green bursts out of it
    blk = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:#000;display:none"></div>`);
    gs.append(blk, flood, ups, big, idx);
    chip = E.el(`<div class="abs" data-asset="nv-chip" style="left:95px;top:586px;width:212px;height:78px;border-radius:14px;background:linear-gradient(160deg,rgba(0,0,0,0),rgba(0,0,0,.22)),rgb(${l});box-shadow:0 0 40px rgba(${l},.55),inset 0 0 0 2px rgba(255,255,255,.25);opacity:0;transform-origin:106px 39px">
      <img src="${logo}" class="abs" style="left:18px;top:27px;width:132px;filter:brightness(0) invert(1)"><div class="abs" style="left:168px;top:28px">${tri(false, 26, '#fff')}</div></div>`);
    kroot.append(chip);

    // ---- beat 3 · PriceDrop
    pd = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:478px 880px;display:none"></div>`); kroot.append(pd);
    line = E.el(`<svg class="abs" data-asset="fri-level" width="1080" height="20" style="left:0;top:680px;overflow:visible"><line x1="100" y1="10" x2="100" y2="10" stroke="rgba(255,255,255,.7)" stroke-width="3" stroke-dasharray="12 10"/></svg>`);
    ghost = E.el(`<div class="abs" style="left:100px;top:576px;height:104px;line-height:104px;font-size:84px;font-weight:650;letter-spacing:-.02em;color:#fff;opacity:0;white-space:nowrap"></div>`);
    pRow = E.el(`<div class="abs" data-asset="price-flap" style="left:100px;top:576px;width:456px;height:104px;transform-origin:0 100%;opacity:0"></div>`);
    tkFri = E.el(tag('fri-tag', 'FRI', 'left:604px;top:628px'));
    smLogo = E.el(`<img src="${logo}" class="abs" style="left:704px;top:636px;width:148px;filter:brightness(0) invert(1);opacity:0">`);
    candle = E.el(`<div class="abs" data-asset="red-candle" style="left:790px;top:690px;width:56px;height:0;border-radius:6px;background:linear-gradient(180deg,rgba(${l},1),rgba(${l},.72));box-shadow:0 0 44px rgba(${l},.5),inset 0 0 0 1px rgba(255,255,255,.18);transform-origin:50% 100%"><div class="abs wk" style="left:26px;bottom:-30px;width:4px;height:30px;border-radius:2px;background:rgb(${l});opacity:0"></div></div>`);
    wick = candle.querySelector('.wk');
    ring = E.el(`<div class="abs" data-asset="low-marker" style="left:${818 - 40}px;top:${930 - 40}px;width:80px;height:80px;opacity:0"><div class="abs rr" style="left:40px;top:40px;width:0;height:0;border-radius:50%;box-shadow:inset 0 0 0 3px rgb(${l})"></div><div class="abs" style="left:31px;top:31px;width:18px;height:18px;border-radius:9px;background:#fff;box-shadow:0 0 16px rgba(${l},.9)"></div></div>`);
    ringDot = ring.querySelector('.rr');
    tkMon = E.el(tag('mon-tag', 'MON', 'left:580px;top:834px'));
    tkLow2 = E.el(tag('low-tag', 'DAY LOW', `left:95px;top:1206px;background:rgba(${l},.2);box-shadow:inset 0 0 0 1px rgba(${l},.85)`));
    pd.append(line, ghost, candle, ring, pRow, tkFri, smLogo, tkMon, tkLow2);
    pCells = mkRow(pRow, [60, 60, 60, 60, 60, 60, 60], 104, 84, 'color:#fff', 6);

    // ---- beat 4 · RivalSnap: green ▲ under the two rivals (the red figure sits under the Nvidia tile)
    rvUps = [0, 1].map(() => { const e = E.el(`<div class="abs" data-asset="rival-up" style="width:64px;height:54px;opacity:0;filter:drop-shadow(0 0 18px rgba(${g},.8))">${tri(true, 64, `rgb(${g})`)}</div>`); kroot.append(e); return e });
  };

  // per-cell steps are pure functions of the anchors: built once on the first frame (all shots have registered by then)
  const buildSteps = () => {
    const f = k => E.fig(pct(), k), B5 = '     ';
    const tThe = A('the'), tVal = A('value'), tValE = A('valueEnd'), tEven = A('even'), tRun3 = tEven + .35;
    const seq = [[-1e9, B5], [-.1, f(1), .13],
      [tThe + .4, B5, .02],
      [tVal + .03, f(.2), .14], [tVal + .16, f(.45), .09], [tVal + .27, f(.66), .09], [tVal + .37, f(.82), .085], [tVal + .45, f(.93), .08], [tValE - .09, f(1), .09],
      [tEven, B5, .12], [tRun3, f(1), .14]];
    const offB = (ci, k, s) => s[0] === -.1 ? [0, .07, .16, .21, .3][ci] : s[0] === tVal + .03 ? [0, .03, .05, .08, .11][ci] : s[0] === tEven ? [0, .03, .06, .1, .12][ci] : s[0] === tRun3 ? [0, .04, .07, .09, .13][ci] : 0;
    const prev = kx.fig.prev.value, low = kx.fig.low.value, money = k => E.money(prev - (prev - low) * k, 'USD');
    const tNv2 = A('nvidia2'), tFell = A('fell');
    const pseq = [[-1e9, '       '], [tNv2, money(0), .14], ...[[.08, .04], [.22, .11], [.4, .18], [.6, .25], [.78, .31], [.92, .36], [1, .41]].map(([k, o]) => [tFell + o, money(k), .05])];
    const offP = (ci, k, s) => s[0] === tNv2 ? [0, .03, .05, .09, .1, .14, .16][ci] : 0;
    const tNv = A('nvidia1'), tMon = A('monday');
    const dseq = [[-1e9, '   '], [tNv, 'FRI', .13], [tMon, 'MON', .13]];
    const offD = (ci, k) => k === 1 ? [0, .04, .07][ci] : [0, .05, .09][ci];
    steps = { bd: cellSteps(seq, 5, offB), p: cellSteps(pseq, 7, offP), d: cellSteps(dseq, 3, offD) };
  };

  kx.render = t => {
    const on = t < A('kEnd') + .05; E.show(kroot, on); if (!on) return;
    if (!steps) buildSteps();
    const l = L(), g = G(), flap = !kx.noFlap;                  // noFlap: SplatHook owns the opening, the flap-board hook is off
    const tNv = A('nvidia1'), tIn = A('india'), tMon = A('monday'), tHurt = A('hurt');
    const tThe = A('the'), tNas = A('nasdaq'), tRose = A('rose');
    const tBut = A('but'), tNv2 = A('nvidia2'), tFell = A('fell'), tVal = A('value'), tValE = A('valueEnd'), tOne = A('one');
    const tEven = A('even'), tAmdUp = A('amdUp'), tAvgoUp = A('avgoUp'), tWent = A('went'), tRun3 = tEven + .35, tLand = tFell + .42;

    // ---- ground grade: a red bloom under the board (hook), gone under the green slam, back for the drop, out for the wall
    const kgA = (flap ? 1 : 0) * (1 - fade(P(t, tThe, tThe + .3))) * (.62 + .38 * pulse(t, tHurt, .9)) + fade(P(t, tBut, tBut + .4)) * (1 - fade(P(t, tEven, tEven + .7))) * (.5 + .3 * pulse(t, tValE, .9));
    kg.style.background = `radial-gradient(760px 620px at 478px 900px,rgba(${l},${(.26 * kgA).toFixed(3)}) 0%,rgba(${l},0) 100%)`;

    // ---- beat 1 · hook group: pinned wordmark, tags snapping around it; collapses into the red chip on "The" (whip)
    const col = whip(P(t, tThe, tThe + .3)), hkO = 1 - exitE(P(t, tThe + .06, tThe + .24)), push = 1 + .035 * heavy(P(t, tHurt, tHurt + .4));
    const hkOn = flap && t < tThe + .3; hk.style.display = hkOn ? 'block' : 'none';
    const colT = `translate(${((200 - 478) * col).toFixed(1)}px,${((625 - 880) * col).toFixed(1)}px) scale(${(push * lerp(1, .2, col)).toFixed(4)})`;
    if (hkOn) {
      css(hk, { transform: colT, opacity: hkO });
      const ms = lerp(1.05, 1, soft(P(t, -.35, .55))), sh = lerp(-20, 120, ease(P(t, tNv - .05, tNv + .5))), red = lerp(-8, 108, heavy(P(t, tHurt - .02, tHurt + .38)));
      css(mark, { transform: `scale(${ms.toFixed(4)})`, background: `linear-gradient(100deg,rgba(255,255,255,0) ${sh - 12}%,rgba(255,255,255,1) ${sh}%,rgba(255,255,255,0) ${sh + 12}%),linear-gradient(90deg,rgb(${l}) ${red - 5}%,rgba(255,255,255,.88) ${red + 5}%)` });
      const tagIn = (el, t0, dx, right) => { const k = land(P(t, t0, t0 + .22)); css(el, { opacity: fade(P(t, t0, t0 + .11)), transform: `${right ? 'translateX(-100%) ' : ''}translateX(${((1 - k) * dx).toFixed(1)}px)` }) };
      tagIn(tkNv, .3, -22); tagIn(tkLow, .62, 22, true);
      css(dRow, { opacity: fade(P(t, tNv - .03, tNv + .08)), transform: `translateY(${((1 - land(P(t, tNv - .03, tNv + .2))) * -12).toFixed(1)}px)` });
      dCells.forEach((c, i) => drawCell(c, steps.d[i], t));
      const ck = land(P(t, tIn, tIn + .22)), cf = heavy(P(t, tIn + .2, tIn + .52)), co = fade(P(t, tIn, tIn + .12)) * (1 - exitE(P(t, tMon + .26, tMon + .4)));
      css(coin, { opacity: co, transform: `translateX(${((1 - ck) * -26).toFixed(1)}px) scale(${(1 - .1 * exitE(P(t, tMon + .26, tMon + .4))).toFixed(3)})` });
      coinF.style.transform = `rotateY(${(180 * cf).toFixed(1)}deg)`; coinB.style.transform = `rotateY(${(180 * cf - 180).toFixed(1)}deg)`;
      ticks.style.opacity = fade(P(t, tHurt, tHurt + .1)).toFixed(3);
      [...ticks.children].forEach((e, i) => { const t0 = tHurt + [0, .21, .47][i], k = land(P(t, t0, t0 + .2));
        css(e, { opacity: fade(P(t, t0, t0 + .1)) * (t > t0 + .3 ? .62 + .38 * Math.abs(Math.cos((t - t0) * 4.6 + i)) : 1), transform: `translateY(${((1 - k) * -22).toFixed(1)}px)` }) });
    }

    // ---- the board (one element, three appearances)
    bdCells.forEach((c, i) => drawCell(c, steps.bd[i], t));
    let bo = 0, bx = 0, by = 885, bs = 1, bf = '';
    if (t < tThe + .3) {
      bo = flap ? hkO : 0; by = 885 + 20 * heavy(P(t, tHurt, tHurt + .3)); bs = 1 + .025 * pulse(t, .33, .3);
      bf = `brightness(${(1 + .4 * pulse(t, tHurt, .7)).toFixed(3)})`;
      bdw.style.transform = colT;
      css(bd, { transform: `translate(0px,${(by - 125).toFixed(1)}px) scale(${bs.toFixed(4)})` });
    } else if (t < tEven + .3) {
      const k = heavy(P(t, tVal, tVal + .42));
      bo = t >= tVal ? fade(P(t, tVal, tVal + .2)) * (1 - exitE(P(t, tEven + .04, tEven + .19))) : 0;
      by = 1060 - 70 * (1 - k); bs = lerp(1.1, 1, soft(P(t, tVal, tVal + .55))) * (1 + .02 * pulse(t, tValE, .35)) * (1 + .018 * ease(P(t, tValE, tEven)));
      bf = `brightness(${(1 + .3 * pulse(t, tValE, .7)).toFixed(3)})`;
      bdw.style.transform = 'none';
      css(bd, { transform: `translate(0px,${(by - 125).toFixed(1)}px) scale(${bs.toFixed(4)})` });
    } else {
      bdw.style.transform = 'none';
      const cam = kx.camAt(t), yb = E.toScr(cam, 478, 860 + 98)[1] + 22 + 125 * .36;
      const k = land(P(t, tRun3, tRun3 + .25)), e = exitE(P(t, tWent, tWent + .2));
      bo = t >= tRun3 ? fade(P(t, tRun3, tRun3 + .15)) * (1 - e) : 0;
      css(bd, { transform: `translate(0px,${(yb - 125 - 14 * (1 - k) - 46 * e).toFixed(1)}px) scale(${(.36 * (1 - .25 * e)).toFixed(4)})` });
    }
    css(bd, { opacity: bo.toFixed(3), filter: bf || 'none' });
    bd.style.display = bo > .002 ? 'block' : 'none';

    // ---- the red chip: the hook, folded (the one red among the green), unfolds into Friday's price on "Nvidia"
    const chO = fade(P(t, tThe + .16, tThe + .3)) * (1 - exitE(P(t, tNv2 - .1, tNv2 + .04)));
    chip.style.display = chO > .002 ? 'block' : 'none';
    if (chO > .002) css(chip, { opacity: chO, transform: `scale(${(lerp(1.3, 1, soft(P(t, tThe + .12, tThe + .5))) * (1 + .06 * pulse(t, tRose + .3, .5))).toFixed(4)})`,
      boxShadow: `0 0 ${Math.round(40 + 50 * pulse(t, tRose + .3, .6))}px rgba(${l},.6),inset 0 0 0 2px rgba(255,255,255,.25)` });

    // ---- beat 2 · the green slam
    const gsOn = t >= tThe && t < tBut + .32; gs.style.display = gsOn ? 'block' : 'none';
    if (gsOn) {
      const bk = kx.noFlap ? 1 - fade(P(t, tNas + .16, tNas + .4)) : 0;
      blk.style.display = bk > .002 ? 'block' : 'none'; blk.style.opacity = bk.toFixed(3);
      const R = 1700 * whip(P(t, tNas - .06, tNas + .28)) * (1 - exitE(P(t, tBut, tBut + .26)));
      flood.style.clipPath = `circle(${R.toFixed(0)}px at 478px 850px)`; flood.style.display = R > 1 ? 'block' : 'none';
      const k = heavy(P(t, tNas, tNas + .34)), e = exitE(P(t, tBut, tBut + .2));
      const s = (lerp(1.32, 1, soft(P(t, tNas, tNas + .44))) + .035 * pulse(t, tNas + .34, .26)) * (1 - .14 * e);
      css(big, { opacity: fade(P(t, tNas, tNas + .14)) * (1 - e), transform: `translateY(${(-90 * (1 - k) - 26 * land(P(t, tRose, tRose + .3)) + 30 * e).toFixed(1)}px) scale(${s.toFixed(4)})`,
        filter: `drop-shadow(0 18px 44px rgba(0,0,0,.28)) drop-shadow(0 0 ${Math.round(18 + 46 * pulse(t, tRose, .8))}px rgba(255,255,255,.55))` });
      ups.style.opacity = (fade(P(t, tNas + .06, tNas + .14)) * (1 - exitE(P(t, tBut + .1, tBut + .3)))).toFixed(3);
      [...ups.children].forEach((u, i) => {
        const t0 = tNas + [.06, .11, .2, .24, .33, .37][i], tr = tRose + [.08, .15, .19, .27, .36, .41][i], te = tBut + [0, .03, .07, .08, .12, .15][i];
        const kk = land(P(t, t0, t0 + .16)), ex = exitE(P(t, te, te + .14));
        css(u, { opacity: fade(P(t, t0, t0 + .08)) * (1 - ex), transform: `translateY(${(-14 * land(P(t, tr, tr + .26)) + 16 * ex).toFixed(1)}px) scale(${(lerp(.3, 1, kk) * (1 - .3 * ex)).toFixed(3)})` });
      });
      [...idx.children].forEach((c, i) => {
        const t0 = i ? tRose + .07 : tNas + .2, te = tBut + (i ? .09 : .04), kk = land(P(t, t0, t0 + .22)), ex = exitE(P(t, te, te + .15));
        css(c, { opacity: fade(P(t, t0, t0 + .11)) * (1 - ex), transform: `translateX(${((1 - kk) * (i ? 24 : -24)).toFixed(1)}px) translateY(${(ex * 14).toFixed(1)}px)` });
      });
    }

    // ---- beat 3 · Friday's close drops to Monday's low
    const pdOn = t >= tBut && t < tEven + .4; pd.style.display = pdOn ? 'block' : 'none';
    if (pdOn) {
      css(pd, { transform: `scale(${(1 + .02 * ease(P(t, tValE, tEven))).toFixed(4)})` });
      const out = o => exitE(P(t, tEven + o, tEven + o + .15));
      const lk = strike(P(t, tNv2 + .04, tNv2 + .32)); line.firstChild.setAttribute('x2', lerp(100, 870, lk).toFixed(1));
      line.style.opacity = (fade(P(t, tNv2 + .04, tNv2 + .12)) * (1 - .35 * fade(P(t, tLand, tLand + .3))) * (1 - out(.07))).toFixed(3);
      const fk = fall(P(t, tFell, tLand)), settle = t >= tLand ? .045 * (1 - soft(P(t, tLand, tLand + .14))) : 0;
      css(pRow, { opacity: fade(P(t, tNv2, tNv2 + .1)) * (1 - out(0)), transform: `translateY(${(224 * fk).toFixed(1)}px) scale(${(1 + settle).toFixed(4)},${(1 - settle).toFixed(4)})` });
      pCells.forEach((c, i) => drawCell(c, steps.p[i], t));
      ghost.textContent = E.money(kx.fig.prev.value, 'USD');
      ghost.style.opacity = (.34 * fade(P(t, tFell + .02, tFell + .22)) * (1 - out(.05))).toFixed(3);
      const tagIn = (el, t0, dx, o) => { const k = land(P(t, t0, t0 + .22)); css(el, { opacity: fade(P(t, t0, t0 + .11)) * (1 - out(o)), transform: `translateX(${((1 - k) * dx).toFixed(1)}px)` }) };
      tagIn(tkFri, tNv2 + .22, 18, .09); tagIn(tkMon, tLand + .05, 20, .03); tagIn(tkLow2, tOne, -20, .11);
      css(smLogo, { opacity: .9 * fade(P(t, tNv2 + .34, tNv2 + .48)) * (1 - out(.12)), transform: `translateX(${((1 - land(P(t, tNv2 + .34, tNv2 + .58))) * 16).toFixed(1)}px)` });
      const ch = 240 * fk, cOut = exitE(P(t, tEven + .02, tEven + .19));
      css(candle, { height: ch.toFixed(1) + 'px', opacity: (ch > .5 ? 1 : 0) * (1 - cOut), transform: `scaleY(${(1 - cOut).toFixed(3)})` });
      wick.style.opacity = fade(P(t, tLand, tLand + .12)).toFixed(3);
      const ru = t > tLand ? (((t - tLand) % .62) + .62) % .62 / .62 : 0;
      ring.style.opacity = (fade(P(t, tLand, tLand + .1)) * (1 - out(.08))).toFixed(3);
      const rr = lerp(8, 40, soft(ru)); css(ringDot, { left: (40 - rr) + 'px', top: (40 - rr) + 'px', width: 2 * rr + 'px', height: 2 * rr + 'px', opacity: (1 - ru).toFixed(3) });
    }

    // ---- beat 4 · green ▲ under the rivals (positions ride the world camera)
    if (t >= tEven) {
      const cam = kx.camAt(t), yb = E.toScr(cam, 478, 860 + 98)[1] + 40;
      [[266, tAmdUp + .12, .06], [690, tAvgoUp + .12, .11]].forEach(([wx, t0, eo], i) => {
        const x = E.toScr(cam, wx, 860)[0], k = land(P(t, t0, t0 + .22)), e = exitE(P(t, tWent + eo, tWent + eo + .18));
        css(rvUps[i], { left: (x - 32).toFixed(1) + 'px', top: yb.toFixed(1) + 'px', opacity: fade(P(t, t0, t0 + .11)) * (1 - e),
          transform: `translateY(${(-16 * (1 - k) - 44 * e).toFixed(1)}px) scale(${(lerp(.6, 1, soft(P(t, t0, t0 + .29))) * (1 - .2 * e)).toFixed(3)})` });
      });
    } else rvUps.forEach(e => e.style.opacity = 0);
  };
  kx.frame = t => { if (kx.lastT === t) return; kx.lastT = t; kx.render(t) };
})();
