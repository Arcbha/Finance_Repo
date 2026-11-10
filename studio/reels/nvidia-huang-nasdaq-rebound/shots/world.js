// world.js — the A-roll world of nvidia-huang-nasdaq-rebound: ONE night market wall (a heatmap of green tiles, one red
// Nvidia tile = the host), ONE camera, a chapter rail under the headline caption. Every Wall* / MarketWall shot is a
// window on this same world: it registers its spoken-word anchors here and lends the world its camera keys, so the
// hand-offs between shots have no seams (same pixels on both sides). The world is a pure function of t + anchors.
// Curves are the house set from studio/TRANSITIONS.md (land / heavy / whip + per-property opacity and scale curves);
// linear time only for ambient drift (background haze, light sweep, grain).
'use strict';
(() => {
  const { P, lerp, css } = E;
  const B = E.bez;
  const land = B(.08, .55, .2, 1), heavy = B(.65, 0, .3, 1), fade = B(.4, 0, .2, 1), soft = B(.2, 0, 0, 1),
    exitE = B(.5, 0, .8, .4), drop = B(.32, 0, .67, 0), beadE = B(.5, 1, .89, 1), scroll = B(.25, .1, .25, 1),
    draw = B(.25, .1, .25, 1), runE = B(.25, 1, .5, 1);
  const H = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const PITCH = 212, SIZE = 196, CX = 478, CY = 860;                 // tile pitch / size; the Nvidia tile's centre
  const BLOCK = 2, BPITCH = 132, BSIZE = 120, BDROP = 110, RISE = 50;                        // the 5 × 5 "Nasdaq 100 fund" block
  const STX = [165, 327, 489, 650, 810], RAILY = 540;                // chapter stations on the rail (screen px)
  const CH = [['01', 'MONDAY', 'ch1'], ['02', 'RIVALS', 'ch2'], ['03', 'REPORTS', 'ch3'], ['04', 'BOARD', 'ch4'], ['05', 'FUND', 'ch5']];

  const nv = E.nv = { at: {}, shots: [], fig: {}, built: false, lastT: null };
  const A = k => nv.at[k] ?? 1e9;
  nv.reg = (ctx, mod, anchors) => {                                  // a shot lends its window + anchors to the world
    Object.assign(nv.at, anchors); nv.shots.push({ ctx, mod }); nv.shots.sort((a, b) => a.ctx.at.in - b.ctx.at.in);
    if (ctx.props.low) nv.fig.low = ctx.props.low; if (ctx.props.prev) nv.fig.prev = ctx.props.prev;
    if (ctx.next && ctx.next.type === 'EndBrand') nv.at.endIn = ctx.next.at.in;
  };
  const pulse = (t, t0, len = .6) => { const u = t - t0; return u <= 0 ? 0 : land(P(u, 0, .08)) * (1 - land(P(u, 0, len))) };
  const win = (t, a, b, ain = .35, bout = .25) => heavy(P(t, a, a + ain)) * (1 - heavy(P(t, b, b + bout)));
  const tri = (up, w, col) => `<div style="width:0;height:0;border-left:${w / 2}px solid transparent;border-right:${w / 2}px solid transparent;${up ? 'border-bottom' : 'border-top'}:${Math.round(w * .82)}px solid ${col}"></div>`;
  const G = () => E.T.gainRGB, L = () => E.T.lossRGB, I = () => E.T.inkRGB;

  let root, wcam, ui, tiles = [], nvt, nvLogo, nvScan, nvTri, rivals = {}, panel = {}, poster = {}, rail = {}, chips = [], bead,
    nasPill, cards = {}, ceo, tethers, fund = {}, recap = {}, slot, trail, cta = {}, scrimT, scrimB, ticks = [];

  // ---- build once (the first shot that joins calls it)
  nv.ensure = () => {
    if (nv.built) return; nv.built = true;
    const g = G(), l = L(), ink = I();
    root = E.el(`<div class="layer" id="nvworld" style="overflow:hidden"></div>`);
    $('scenes').insertBefore(root, $('scenes').firstChild);
    wcam = E.el(`<div class="cam"></div>`); ui = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
    root.append(wcam, ui);
    const wall = E.el(`<div class="abs" data-asset="nasdaq-wall" style="left:${CX - 4 * PITCH - SIZE / 2}px;top:${CY - 6 * PITCH - SIZE / 2}px;width:${8 * PITCH + SIZE}px;height:${12 * PITCH + SIZE}px"></div>`);
    wcam.append(wall); nv.wallEl = wall;
    for (let c = -4; c <= 4; c++) for (let r = -6; r <= 6; r++) {
      if (!c && !r) continue;
      const id = (c + 5) * 31 + (r + 7) * 7;
      const el = E.el(`<div class="abs" style="border-radius:18px;width:${SIZE}px;height:${SIZE}px"><div class="abs" style="left:20px;top:22px">${tri(true, 24, `rgba(${g},.95)`)}</div></div>`);
      wcam.append(el);
      tiles.push({ c, r, el, mk: el.firstChild, id, d: Math.hypot(c, r), per: 2.6 + 2.8 * H(id * 7.7), ph: H(id * 1.3) });
    }
    // rival overlays (AMD left, Broadcom right) — they wake, flip green and take their marks on their spoken names
    for (const [k, c, logo] of [['amd', -1, 'assets/logo-amd.png'], ['avgo', 1, 'assets/logo-broadcom.png']]) {
      const el = E.el(`<div class="abs" data-asset="${k}-tile" style="border-radius:18px;width:${SIZE}px;height:${SIZE}px;opacity:0">
        <img src="${E.asset(logo)}" class="abs" style="left:28px;top:${k === 'amd' ? 80 : 86}px;width:140px;filter:brightness(0) invert(1)">
        <div class="abs mk" style="left:20px;top:22px">${tri(true, 30, '#fff')}</div></div>`);
      wcam.append(el); rivals[k] = { el, logo: el.querySelector('img'), mk: el.querySelector('.mk'), c };
    }
    // the poster figure lives IN the world, under the tile: it slides down out from behind the tile (depth, T40)
    poster.num = E.el(`<div class="abs" data-asset="poster-figure" style="left:${CX - 100}px;width:200px;text-align:center;font-size:62px;line-height:1;font-weight:650;letter-spacing:-.045em;color:var(--loss);white-space:nowrap;text-shadow:0 0 6px rgba(${l},.55)"></div>`);
    wcam.append(poster.num);
    // the empty slot the tile leaves (the end answers frame 0)
    slot = E.el(`<div class="abs" data-asset="empty-slot" style="width:${SIZE}px;height:${SIZE}px;border-radius:18px;border:3px dashed rgba(${l},.9);opacity:0"></div>`);
    wcam.append(slot);
    // the host: the red Nvidia tile
    nvt = E.el(`<div class="abs" data-asset="nvda-tile" style="border-radius:20px;overflow:hidden;background:linear-gradient(160deg,rgba(0,0,0,0) 0%,rgba(0,0,0,.22) 100%),rgb(${l})">
      <div class="abs scan" style="left:0;width:100%;height:46%;background:linear-gradient(180deg,rgba(255,255,255,0),rgba(255,255,255,.28),rgba(255,255,255,0))"></div>
      <img src="${E.asset('assets/logo-nvidia.png')}" class="abs" style="left:50%;top:50%;width:76%;transform:translate(-50%,-50%);filter:brightness(0) invert(1)">
      <div class="abs tri" style="left:10%;top:10%">${tri(false, 26, '#fff')}</div></div>`);
    wcam.append(nvt); nvLogo = nvt.querySelector('img'); nvScan = nvt.querySelector('.scan'); nvTri = nvt.querySelector('.tri');
    // sell trail under the tile on "sold"
    trail = E.el(`<div class="abs" data-asset="sell-trail" style="width:${SIZE}px;height:120px;opacity:0">${[0, 1, 2].map(i => `<div class="abs" style="left:${54 + i * 36}px;top:${i % 2 ? 18 : 0}px">${tri(false, 30, `rgba(${l},.95)`)}</div>`).join('')}</div>`);
    wcam.append(trail);

    // ---- the price panel the tile unfolds into (row 4, explain)
    panel.el = E.el(`<div class="abs" data-asset="price-panel" style="border-radius:34px;overflow:hidden;opacity:0">
      <div class="abs red" style="inset:0;background:linear-gradient(160deg,rgba(0,0,0,0),rgba(0,0,0,.22)),rgb(${l})"></div>
      <div class="abs glass" style="inset:0;background:linear-gradient(180deg,rgba(${ink},.94),rgba(${ink},.86));box-shadow:inset 0 0 0 2px rgba(${l},.55),inset 0 -80px 120px rgba(${l},.16)"></div>
      <div class="abs body" style="left:0;top:0;width:740px;height:680px">
        <img src="${E.asset('assets/logo-nvidia.png')}" class="abs" style="right:44px;top:40px;width:150px;filter:brightness(0) invert(1);opacity:.9">
        <svg class="abs" width="740" height="680" style="left:0;top:0;overflow:visible">
          <defs><linearGradient id="nvfill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="rgb(${l})" stop-opacity=".34"/><stop offset="1" stop-color="rgb(${l})" stop-opacity="0"/></linearGradient></defs>
          <line class="base" x1="60" y1="140" x2="690" y2="140" stroke="rgba(255,255,255,.42)" stroke-width="2" stroke-dasharray="10 10"/>
          <path class="area" d="M100 140 L640 300 L640 370 L100 370 Z" fill="url(#nvfill)"/>
          <path class="line" d="M100 140 L640 300" stroke="rgb(${l})" stroke-width="7" stroke-linecap="round" fill="none"/>
          <circle class="fri" cx="100" cy="140" r="10" fill="#fff"/>
          <circle class="ring" cx="640" cy="300" r="12" fill="none" stroke="rgb(${l})" stroke-width="3"/>
          <circle class="mon" cx="640" cy="300" r="12" fill="rgb(${l})"/>
        </svg>
        <div class="abs friTag" style="left:76px;top:40px;font-size:26px;font-weight:600;letter-spacing:.12em;color:rgba(255,255,255,.7)">FRI</div>
        <div class="abs friVal" data-asset="fri-close" style="left:74px;top:72px;font-size:46px;font-weight:600;letter-spacing:-.02em;color:#fff"></div>
        <div class="abs monVal" data-asset="mon-low" style="right:110px;top:318px;font-size:46px;font-weight:600;letter-spacing:-.02em;color:#fff;text-align:right"></div>
        <div class="abs hero" data-asset="hero-figure" style="left:56px;top:404px;font-size:206px;line-height:1;font-weight:650;letter-spacing:-.045em;color:var(--loss);white-space:nowrap;text-shadow:0 0 30px rgba(${l},.35)"></div>
        <div class="abs dayLow" data-asset="day-low-tag" style="left:66px;top:622px;padding:4px 14px;border-radius:8px;background:rgba(${l},.2);box-shadow:inset 0 0 0 1px rgba(${l},.8);font-size:26px;font-weight:600;letter-spacing:.12em;color:#fff">DAY LOW</div>
      </div></div>`);
    wcam.append(panel.el);
    for (const k of ['red', 'glass', 'body', 'friTag', 'friVal', 'monVal', 'hero', 'dayLow']) panel[k] = panel.el.querySelector('.' + k);
    for (const k of ['base', 'area', 'line', 'fri', 'ring', 'mon']) panel[k] = panel.el.querySelector('svg .' + k);
    panel.len = Math.hypot(540, 160);

    // ---- case cards (rows 6–11): the tile gathers them on a tether
    tethers = E.el(`<svg class="abs" width="1080" height="1920" style="left:0;top:0;overflow:visible">${[0, 1, 2].map(i => `<line class="t${i}" stroke="rgba(255,255,255,.35)" stroke-width="2" stroke-dasharray="6 7"/>`).join('')}</svg>`);
    wcam.append(tethers);
    const card = (id, bar, inner) => E.el(`<div class="abs" data-asset="${id}" style="left:578px;width:430px;border-radius:22px;background:linear-gradient(180deg,rgba(${ink},.9),rgba(${ink},.82));box-shadow:inset 0 0 0 1px rgba(255,255,255,.14),0 30px 60px rgba(0,0,0,.45);overflow:hidden;opacity:0">
      <div class="abs" style="left:0;top:0;bottom:0;width:6px;background:${bar}"></div><div style="padding:22px 26px 24px 34px">${inner}</div></div>`);
    const tag = (s, cls = '') => `<div class="${cls}" style="font-size:26px;font-weight:600;letter-spacing:.12em;color:rgba(255,255,255,.66);line-height:1.2">${s}</div>`;
    const ttl = (s, cls = '') => `<div class="${cls}" style="font-size:46px;font-weight:600;letter-spacing:-.02em;color:#fff;line-height:1.12;margin-top:6px">${s}</div>`;
    cards.c1 = card('card-allegation', `rgb(${l})`, tag('REPORTED') + ttl('ALLEGATION') + `<div class="more" data-asset="info-line" style="overflow:hidden;height:0">${`<div style="font-size:44px;font-weight:600;letter-spacing:-.02em;color:#fff;line-height:1.12;margin-top:6px;white-space:nowrap">INFO → CHINA?</div>`}</div>`);
    cards.c2 = card('card-board', 'var(--accentHi)', `<div class="tg">${tag('BOARD · SUN 8 NOV')}</div>` + ttl('INVESTIGATION') + `<div class="more" data-asset="quote-line" style="overflow:hidden;height:0"><div style="font-size:46px;font-weight:500;letter-spacing:-.02em;color:#fff;line-height:1.12;margin-top:10px">“NO REASON<br>TO BELIEVE…”</div></div>`);
    cards.c3 = card('card-denial', 'var(--sub)', ttl('CHINA: DENIES'));
    for (const k of ['c1', 'c2', 'c3']) { wcam.append(cards[k]); cards[k + 'more'] = cards[k].querySelector('.more'); }
    cards.c2tg = cards.c2.querySelector('.tg');
    ceo = E.el(`<div class="abs" data-asset="ceo-tag" style="left:${CX - 190}px;top:${CY + 124}px;width:380px;text-align:center;opacity:0"><span style="display:inline-block;padding:6px 16px;border-radius:10px;background:rgba(${ink},.82);box-shadow:inset 0 0 0 1px rgba(255,255,255,.2);font-size:26px;font-weight:600;letter-spacing:.1em;color:#fff">CEO · JENSEN HUANG</span></div>`);
    wcam.append(ceo);

    // ---- the fund box (rows 13–14, explain)
    fund.box = E.el(`<svg class="abs" data-asset="fund-box" width="712" height="712" style="overflow:visible;opacity:0"><rect x="10" y="10" width="692" height="692" rx="30" fill="none" stroke="#fff" stroke-width="3"/></svg>`);
    fund.rect = fund.box.firstChild; fund.per = 4 * 692;
    fund.lbl = E.el(`<div class="abs" data-asset="fund-label" style="width:640px;text-align:center;font-size:46px;font-weight:600;letter-spacing:-.02em;color:#fff;opacity:0">NASDAQ 100 FUND</div>`);
    fund.idx = E.el(`<div class="abs" data-asset="index-pill" style="display:flex;align-items:center;gap:12px;padding:10px 20px;border-radius:14px;background:rgba(${g},.9);opacity:0">${tri(true, 30, '#fff')}<span style="font-size:26px;font-weight:600;letter-spacing:.12em;color:#fff">INDEX</span></div>`);
    wcam.append(fund.box, fund.lbl, fund.idx);
    // ---- recap labels (row 15)
    recap.stock = E.el(`<div class="abs" data-asset="recap-stock" style="width:400px;display:flex;justify-content:center;align-items:center;gap:14px;opacity:0"><span style="font-size:46px;font-weight:600;letter-spacing:-.02em;color:#fff">ONE STOCK</span>${tri(false, 30, `rgb(${l})`)}</div>`);
    recap.fund = E.el(`<div class="abs" data-asset="recap-fund" style="width:400px;display:flex;justify-content:center;align-items:center;gap:14px;opacity:0"><span style="font-size:46px;font-weight:600;letter-spacing:-.02em;color:#fff">THE FUND</span>${tri(true, 30, `rgb(${g})`)}</div>`);
    wcam.append(recap.stock, recap.fund);
    // ---- CTA (rows 17–18)
    cta.stock = E.el(`<div class="abs" data-asset="cta-stock" style="left:${250 - 110}px;top:${880 - 110}px;width:220px;height:220px;border-radius:24px;background:linear-gradient(160deg,rgba(0,0,0,0),rgba(0,0,0,.22)),rgb(${l});box-shadow:0 0 60px rgba(${l},.45);opacity:0"><div class="abs" style="left:24px;top:26px">${tri(false, 30, '#fff')}</div></div>`);
    cta.fund = E.el(`<div class="abs" data-asset="cta-fund" style="left:${706 - 110}px;top:${880 - 110}px;width:220px;height:220px;border-radius:24px;background:rgba(${ink},.96);box-shadow:inset 0 0 0 3px rgba(255,255,255,.9),0 0 60px rgba(${g},.35);opacity:0">${Array.from({ length: 9 }, (_, i) => `<div class="abs" style="left:${22 + (i % 3) * 62}px;top:${22 + Math.floor(i / 3) * 62}px;width:52px;height:52px;border-radius:8px;background:${i === 4 ? `rgba(${l},.95)` : `rgba(${g},.85)`}"></div>`).join('')}</div>`);
    cta.q = E.el(`<div class="abs" data-asset="cta-question" style="left:${478 - 100}px;top:${880 - 125}px;width:200px;text-align:center;font-size:230px;line-height:1;font-weight:650;color:#fff;opacity:0">?</div>`);
    cta.ls = E.el(`<div class="abs" style="left:${250 - 150}px;top:1012px;width:300px;text-align:center;font-size:46px;font-weight:600;color:#fff;opacity:0">STOCK</div>`);
    cta.lf = E.el(`<div class="abs" style="left:${706 - 150}px;top:1012px;width:300px;text-align:center;font-size:46px;font-weight:600;color:#fff;opacity:0">FUND</div>`);
    wcam.append(cta.stock, cta.fund, cta.q, cta.ls, cta.lf);

    // ---- screen-space UI: scrims, poster metadata, NASDAQ pill, chapter rail, comment pill
    scrimT = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:640px;background:linear-gradient(180deg,rgba(0,0,0,.82) 0%,rgba(0,0,0,.62) 45%,rgba(0,0,0,0) 100%)"></div>`);
    scrimB = E.el(`<div class="abs" style="left:0;top:1480px;width:1080px;height:440px;background:linear-gradient(0deg,rgba(0,0,0,.7),rgba(0,0,0,0))"></div>`);
    ui.append(scrimT, scrimB);
    const cross = () => `<div class="abs" style="width:26px;height:26px"><div class="abs" style="left:12px;top:0;width:2px;height:26px;background:rgba(255,255,255,.8)"></div><div class="abs" style="left:0;top:12px;width:26px;height:2px;background:rgba(255,255,255,.8)"></div></div>`;
    poster.tk = E.el(`<div class="abs" data-asset="poster-ticker" style="font-size:26px;font-weight:600;letter-spacing:.14em;color:#fff;opacity:0">NVDA</div>`);
    poster.meta = E.el(`<div class="abs" data-asset="poster-meta" style="font-size:26px;font-weight:600;letter-spacing:.14em;color:#fff;opacity:0;white-space:nowrap">DAY LOW · MON</div>`);
    poster.x = [0, 1, 2, 3].map(() => E.el(cross()));
    ui.append(poster.tk, poster.meta, ...poster.x);
    nasPill = E.el(`<div class="abs" data-asset="nasdaq-pill" style="left:0;top:604px;width:1080px;display:flex;justify-content:center;opacity:0"><div style="display:flex;align-items:center;gap:18px;padding:12px 28px;border-radius:18px;background:rgba(0,0,0,.6);box-shadow:inset 0 0 0 2px rgba(${g},.85),0 0 40px rgba(${g},.3)"><span style="font-size:46px;font-weight:650;letter-spacing:-.01em;color:#fff">NASDAQ</span><div class="up">${tri(true, 40, `rgb(${g})`)}</div></div></div>`);
    nasPill.up = nasPill.querySelector('.up');
    ui.append(nasPill);
    rail.el = E.el(`<div class="abs" data-asset="spine" style="left:${STX[0]}px;top:${RAILY - 1}px;width:${STX[4] - STX[0]}px;height:3px;border-radius:2px;background:rgba(255,255,255,.2);transform-origin:0 50%;opacity:0"><div class="abs fill" style="left:0;top:0;height:3px;border-radius:2px;background:rgba(255,255,255,.85)"></div></div>`);
    rail.fill = rail.el.firstChild; ui.append(rail.el);
    CH.forEach(([n, lbl], i) => {
      const w = Math.round(lbl.length * 18 + 22);
      const el = E.el(`<div class="abs" data-asset="chapter-${i + 1}" style="top:466px;height:42px;border-radius:21px;overflow:hidden;white-space:nowrap;opacity:0">
        <span class="n" style="position:absolute;left:0;top:0;width:56px;line-height:42px;text-align:center;font-size:24px;font-weight:650;letter-spacing:.02em"> ${n}</span>
        <span class="l" style="position:absolute;left:52px;top:0;line-height:42px;font-size:26px;font-weight:600;letter-spacing:.1em">${lbl}</span>
        <span class="k abs" style="left:21px;top:11px;width:10px;height:18px;border-right:3px solid #fff;border-bottom:3px solid #fff;transform:rotate(40deg);opacity:0"></span></div>`);
      const dot = E.el(`<div class="abs" style="left:${STX[i] - 6}px;top:${RAILY - 6}px;width:12px;height:12px;border-radius:6px;background:rgba(255,255,255,.35);opacity:0"></div>`);
      ui.append(dot, el); chips.push({ el, dot, n: el.querySelector('.n'), l: el.querySelector('.l'), k: el.querySelector('.k'), w: 56 + w });
    });
    bead = E.el(`<div class="abs" data-asset="host-bead" style="left:0;top:${RAILY - 17}px;width:34px;height:34px;border-radius:9px;background:linear-gradient(160deg,rgba(${l},1),rgba(${l},.8));box-shadow:0 0 18px rgba(${l},.6);opacity:0"><div class="abs" style="left:9px;top:11px">${tri(false, 16, '#fff')}</div></div>`);
    ui.append(bead);
    cta.pill = E.el(`<div class="abs" data-asset="cta-pill" style="left:0;top:1236px;width:1080px;display:flex;flex-direction:column;align-items:center;gap:10px;opacity:0"><span style="padding:10px 24px;border-radius:14px;background:rgba(255,255,255,.92);font-size:26px;font-weight:650;letter-spacing:.12em;color:var(--ink)">COMMENT BELOW</span><div class="chev" style="width:22px;height:22px;border-right:3px solid #fff;border-bottom:3px solid #fff;transform:rotate(45deg)"></div></div>`);
    cta.chev = cta.pill.querySelector('.chev'); ui.append(cta.pill);
    // recap tick times: the bead's run over the stations (decelerating), ticks follow the bead
    nv.tickT = null;
  };

  // ---- the world's own state, as functions of t
  const gatherK = t => heavy(P(t, A('n100') - .05, A('n100') + .65)) * (1 - heavy(P(t, A('aloneIn') - .1, A('aloneIn') + .5)));
  const riseK = t => heavy(P(t, A('but2'), A('but2') + .9)) * (1 - heavy(P(t, A('aloneIn') - .1, A('aloneIn') + .5)));
  const recapK = t => heavy(P(t, A('recapIn'), A('recapIn') + .6)) * (1 - heavy(P(t, A('aloneIn') - .1, A('aloneIn') + .5)));
  const notch = t => 38 * heavy(P(t, A('sold'), A('sold') + .45)) + 12 * heavy(P(t, A('anyway'), A('anyway') + .35));
  // one tile's pose: wall slot → fund block (gather, rise) → recap card (shrink right) → back to the wall
  const pose = (c, r, t) => {
    const g = gatherK(t), rc = recapK(t), inB = Math.abs(c) <= BLOCK && Math.abs(r) <= BLOCK;
    if (!inB) {
      const d = Math.hypot(c, r), h = H((c + 9) * 13 + r * 5);
      const out = exitE(P(t, A('n100') - .1 + d * .04 + h * .1, A('n100') + .22 + d * .04 + h * .1));
      const back = land(P(t, A('aloneIn') - .15 + d * .05 + h * .1, A('aloneIn') + .3 + d * .05 + h * .1));
      const k = out * (1 - back);
      return { x: CX + c * PITCH, y: CY + r * PITCH + 34 * k, sz: SIZE, o: 1 - k };
    }
    const bs = lerp(1, .42, rc), bx = lerp(CX, 690, rc), by = lerp(CY + BDROP * g - RISE * riseK(t), 880, rc), pitch = lerp(PITCH, BPITCH, g);
    return { x: bx + c * pitch * bs, y: by + r * pitch * bs, sz: lerp(SIZE, BSIZE, g) * bs, o: 1 };
  };
  // kinetic opener (nv.at.kin): the wall isn't there until "went" — each tile lands from the camera (scale 1.8 → 1 on the
  // heavy curve, a short drop, opacity on its own faster curve), rippling out from the trio with uneven hashed delays
  const asm = (T, t) => {
    const w0 = A('wallIn'), dl = .035 * T.d + .11 * H(T.id * 5.3), du = .46 + .05 * T.d, a = w0 + dl;
    const k = heavy(P(t, a, a + du));
    return { k, o: fade(P(t, a, a + du * .45)), s: lerp(1.8, 1, k), dy: -46 * (1 - k) };
  };
  const place = (el, p, extra = '') => css(el, { left: (p.x - p.sz / 2) + 'px', top: (p.y - p.sz / 2) + 'px', width: p.sz + 'px', height: p.sz + 'px', transform: extra });

  // the Nvidia tile: notch drops, leaves the fund for the recap, glides home, falls out on "can't"
  const nvPose = t => {
    const p = pose(0, 0, t), bs = lerp(1, .42, recapK(t));
    p.y += notch(t) * bs * lerp(1, .4, gatherK(t));
    const al = heavy(P(t, A('aloneIn'), A('aloneIn') + .55)), rl = heavy(P(t, A('company') - .05, A('company') + .55)) * (1 - al);
    p.x = lerp(p.x, 270, rl); p.y = lerp(p.y, 890, rl); p.sz = lerp(p.sz, 230, rl);
    const f = drop(P(t, A('cant') - .02, A('cant') + .7));
    p.y += 1300 * f; p.rot = 9 * f; p.o = 1 - P(t, A('cant') + .45, A('cant') + .7);
    return p;
  };

  nv.render = t => {
    const g = G(), l = L();
    const vis = t < (nv.at.endIn ?? 1e9) + 1.0; E.show(root, vis); if (!vis) return;
    // camera: the shot whose window holds t lends its keys
    const act = nv.shots.filter(s => s.ctx.at.in <= t + 1e-6).pop() || nv.shots[0];
    const cam = act.ctx.camAt(t); E.setCam(wcam, cam);
    const toS = (x, y) => E.toScr(cam, x, y);

    // ---- wall tiles: heat shade on its own quote clock (alive under every hold), green wave on "rose"
    if (nv.at.kin) nv.wallEl.style.opacity = t >= A('wallIn') ? 1 : 0;   // the wall is only there once it's pulled in
    const dimP = win(t, A('lineIn') + .2, A('ch2') + .12, .4, .35), dimC = win(t, A('ch3') + .3, A('soldIn') + .15, .5, .4), dimE = heavy(P(t, A('ctaIn'), A('ctaIn') + .5));
    const dim = 1 - .55 * Math.max(dimP, dimC) - .68 * dimE;
    const flares = [[A('up'), 1], [A('monday'), .9], [A('but2'), 1], [A('single'), .7]];
    for (const T of tiles) {
      const p = pose(T.c, T.r, t);
      if (nv.at.kin && t < A('wallIn') + 1.4) { const a = asm(T, t); p.y += a.dy; p.o *= a.o; place(T.el, p, `scale(${a.s.toFixed(4)})`) } else place(T.el, p);
      if (p.o < .01) { T.el.style.opacity = 0; continue }
      const k = Math.floor((t + T.ph * T.per) / T.per), u = (t + T.ph * T.per) / T.per - k;
      const s0 = H(T.id * 3.1 + k - 1), s1 = H(T.id * 3.1 + k), s = lerp(s0, s1, land(P(u * T.per, 0, .32)));
      const flash = .22 * (1 - land(P(u * T.per, 0, .4)));
      const wave = land(P(t, A('rose') - .2 + T.d * .055 + H(T.id) * .12, A('rose') + .12 + T.d * .055 + H(T.id) * .12));
      let bump = 0; for (const [t0, a] of flares) bump = Math.max(bump, a * pulse(t, t0 + T.d * .05 + H(T.id + 3) * .08, .7));
      const inB = Math.abs(T.c) <= BLOCK && Math.abs(T.r) <= BLOCK;
      const lift = inB ? .25 * riseK(t) : 0;
      const a = Math.min(.95, (.14 + .5 * s + flash * .6) * lerp(.58, 1, wave) * dim + .3 * bump + lift);
      css(T.el, { opacity: p.o, background: `rgba(${g},${a.toFixed(3)})`, boxShadow: `0 0 ${Math.round(14 + 40 * a)}px rgba(${g},${(a * .5).toFixed(3)}),inset 0 1px 0 rgba(255,255,255,${(.05 + .12 * a).toFixed(3)})` });
      T.mk.style.opacity = (.25 + .7 * wave) * Math.min(1, dim + .2) * (p.sz > 160 ? 1 : 0);
    }

    // ---- rivals (row 5, kinetic): wake on "rivals", flip green on their names, ▲ on the next syllable, pulse on "up"
    for (const [k, t0, tUp, tWake] of [['amd', A('amd'), A('amdUp'), A('rivals')], ['avgo', A('avgo'), A('avgoUp'), A('rivals') + .22]]) {
      const R = rivals[k], p = pose(R.c, 0, t), wake = land(P(t, tWake, tWake + .3)), f = heavy(P(t, t0 - .04, t0 + .3));
      const on = t >= tWake - .02;
      R.el.style.opacity = on ? Math.min(1, wake * 1.4) * p.o : 0; if (!on) continue;
      const flipS = Math.abs(Math.cos(Math.PI * f)), green = f >= .5;
      const up = pulse(t, A('up'), .5), sc = 1 + .06 * wake * (1 - f) + .05 * E.eBack(P(t, A('up'), A('up') + .35)) * (1 - P(t, A('up') + .35, A('up') + .8));
      place(R.el, p, `scaleX(${(flipS * sc).toFixed(3)}) scaleY(${sc.toFixed(3)})`);
      const a = green ? (.9 * dim + .1) : .5;
      css(R.el, { background: green ? `rgba(${g},${a.toFixed(3)})` : `rgba(255,255,255,${(.1 + .06 * wake).toFixed(3)})`,
        boxShadow: green ? `0 0 ${Math.round(40 + 40 * up)}px rgba(${g},${(.55 * dim + .3 * up).toFixed(3)}),inset 0 0 0 2px rgba(255,255,255,.35)` : `inset 0 0 0 2px rgba(255,255,255,${(.5 * wake).toFixed(3)})` });
      const lg = soft(P(t, t0 + .14, t0 + .38)), lo = fade(P(t, t0 + .14, t0 + .28));
      css(R.logo, { opacity: green ? lo : 0, transform: `scale(${lerp(1.18, 1, lg) * p.sz / SIZE})`, transformOrigin: '0 0', filter: `brightness(0) invert(1) blur(${(1 - lo) * 8}px)` });
      const m = land(P(t, tUp, tUp + .22));
      css(R.mk, { opacity: fade(P(t, tUp, tUp + .12)), transform: `translateY(${(1 - m) * -10}px) scale(${lerp(.6, 1, m) * p.sz / SIZE})`, transformOrigin: '0 0' });
    }

    // ---- the host tile
    const np = nvPose(t);
    const scanK = Math.max(P(t, .26, .62) * (t < .62 ? 1 : 0), P(t, A('hurt') - .02, A('hurt') + .34) * (t < A('hurt') + .34 ? 1 : 0));
    const fl = pulse(t, A('hurt'), .7) + .7 * pulse(t, A('went'), .55) + .8 * pulse(t, A('sold'), .6) + .6 * pulse(t, A('anyway'), .5) + .6 * pulse(t, A('nvInside'), .6);
    const hostK = nv.at.kin ? fade(P(t, A('hostIn'), A('hostIn') + .2)) : 1, hostS = nv.at.kin ? lerp(1.3, 1, soft(P(t, A('hostIn'), A('hostIn') + .5))) : 1;
    place(nvt, np, `rotate(${(np.rot || 0).toFixed(2)}deg) scale(${hostS.toFixed(4)})`);
    css(nvt, { opacity: np.o * hostK, borderRadius: Math.max(8, np.sz * .1) + 'px', boxShadow: `0 0 ${Math.round(50 + 70 * fl)}px rgba(${l},${(.5 + .35 * fl).toFixed(3)}),inset 0 0 0 2px rgba(255,255,255,${(.18 + .4 * fl).toFixed(3)})`,
      filter: `brightness(${(1 + .3 * fl).toFixed(3)}) saturate(${(1 - .25 * (notch(t) / 50)).toFixed(3)})` });
    css(nvScan, { top: `${lerp(-50, 110, land(scanK))}%`, opacity: scanK > 0 && scanK < 1 ? 1 : 0 });
    // sell trail: three red ▼ step out under the tile on "sold" (an uneven lead + reactions), then hold, alive
    const trK = [0, .2, .46].map(o => land(P(t, A('sold') + o, A('sold') + o + .25)));
    const trOut = exitE(P(t, A('ch5') - .05, A('ch5') + .2));
    css(trail, { left: (np.x - SIZE / 2) + 'px', top: (np.y + np.sz / 2 + 18) + 'px', opacity: (trK[0] > 0 ? 1 : 0) * (1 - trOut) });
    [...trail.children].forEach((e, i) => css(e, { opacity: trK[i] * (.55 + .45 * Math.abs(Math.sin((t - A('sold')) * 4 + i))), transform: `translateY(${(1 - trK[i]) * -14}px)` }));
    // empty slot after the fall
    const sl = fade(P(t, A('cant') + .3, A('cant') + .5));
    css(slot, { left: (CX - SIZE / 2) + 'px', top: (CY + notch(t) - SIZE / 2) + 'px', opacity: sl * (.55 + .45 * Math.abs(Math.sin((t - A('cant')) * 3.2))) });

    // ---- poster (rows 1–2): the figure slides down out from behind the tile; falls away under the reveal
    if (nv.at.kin) { for (const e of [poster.num, poster.tk, poster.meta, ...poster.x]) e.style.display = 'none' } else {
    const tile0 = CY + SIZE / 2, fs = 62;
    const slide = land(P(t, -.25, .55)), creep = P(t, .55, A('hurt')), hurtK = land(P(t, A('hurt'), A('hurt') + .3)), fall = drop(P(t, A('reveal'), A('reveal') + .34));
    const topY = tile0 - fs * (lerp(.8, .34, slide) - .06 * creep - .04 * hurtK) + 260 * fall;
    poster.num.textContent = E.fig(nv.figPct(), 1);
    css(poster.num, { top: topY + 'px', opacity: 1 - fade(P(t, A('reveal') + .08, A('reveal') + .3)), textShadow: `0 0 ${Math.round(6 + 16 * pulse(t, A('hurt'), .8))}px rgba(${l},.6)` });
    const [tx0, ty0] = toS(CX - SIZE / 2, CY - SIZE / 2), [tx1, ty1] = toS(CX + SIZE / 2, CY + SIZE / 2);
    const pOut = exitE(P(t, A('reveal'), A('reveal') + .18));
    css(poster.tk, { left: tx0 + 30 + 'px', top: ty0 + 26 + 'px', opacity: fade(P(t, .14, .3)) * (1 - pOut), transform: `translateX(${(1 - land(P(t, .14, .4))) * -18}px)` });
    css(poster.meta, { left: tx1 - 30 + 'px', top: ty1 - 58 + 'px', opacity: fade(P(t, 1.3, 1.46)) * (1 - pOut), transform: `translateX(-100%) translateX(${(1 - land(P(t, 1.3, 1.58))) * 18}px)`,
      color: t > A('hurt') + .12 ? `rgb(255,${Math.round(lerp(255, 200, pulse(t, A('hurt') + .12, .9)))},${Math.round(lerp(255, 190, pulse(t, A('hurt') + .12, .9)))})` : '#fff' });
    const xs = [[tx0 - 34, ty0 - 34], [tx1 + 8, ty0 - 34], [tx0 - 34, ty1 + 8], [tx1 + 8, ty1 + 8]], xT = [.84, .98, 1.12, .9];
    poster.x.forEach((e, i) => css(e, { left: xs[i][0] + 'px', top: xs[i][1] + 'px', opacity: fade(P(t, xT[i], xT[i] + .16)) * (1 - pOut), transform: `rotate(${(1 - land(P(t, xT[i], xT[i] + .4))) * 45}deg)` }));
    }

    // ---- NASDAQ pill (row 3): lands on "Nasdaq", its ▲ grows on "rose", leaves on "but"
    const nIn = land(P(t, A('nasdaq'), A('nasdaq') + .3)), nOut = exitE(P(t, A('lineIn'), A('lineIn') + .2)), nUp = land(P(t, A('rose'), A('rose') + .26));
    css(nasPill, { opacity: fade(P(t, A('nasdaq'), A('nasdaq') + .15)) * (1 - nOut), transform: `translateX(${(1 - nIn) * 36}px) scale(${lerp(.96, 1, soft(P(t, A('nasdaq'), A('nasdaq') + .4)))})` });
    css(nasPill.up, { transform: `scale(${lerp(.5, 1, nUp) + .1 * pulse(t, A('rose') + .26, .5)})`, opacity: .4 + .6 * nUp });

    // ---- the chapter rail: draws under the reveal, the host bead rides it, chips expand on their chapter
    const rIn = scroll(P(t, A('ch1') - .2, A('ch1') + .3));
    css(rail.el, { opacity: fade(P(t, A('ch1') - .2, A('ch1') - .05)), transform: `scaleX(${rIn})` });
    const cts = CH.map(c => A(c[2])), cur = cts.reduce((m, x, i) => t >= x - .05 ? i : m, -1);
    const recIn = A('recapIn');
    // bead x: hops station to station (bead curve 0.27 s); in the recap it runs back to 01 and sweeps to 05
    let bx = STX[0] - 60;
    for (let i = 0; i < 5; i++) if (t >= cts[i] - .05) bx = lerp(i ? STX[i - 1] : STX[0] - 60, STX[i], beadE(P(t, cts[i] - .05, cts[i] + .22)));
    const run = runE(P(t, recIn + .4, recIn + 2.0)), back = scroll(P(t, recIn, recIn + .35));
    if (t >= recIn) bx = run > 0 ? lerp(STX[0], STX[4], run) : lerp(STX[4], STX[0], back);
    css(bead, { left: bx - 17 + 'px', opacity: fade(P(t, A('ch1') - .05, A('ch1') + .1)), transform: `scale(${1 + .18 * pulse(t, A('ch1') + .2, .4) + .15 * pulse(t, A('ch2') + .2, .4)})` });
    rail.fill.style.width = Math.max(0, bx - STX[0]) + 'px';
    if (!nv.tickT && isFinite(recIn) && recIn < 1e8) {      // when the run passes each station (pure: depends only on anchors)
      nv.tickT = STX.map(x => { const f = (x - STX[0]) / (STX[4] - STX[0]); let lo = 0, hi = 1; for (let j = 0; j < 30; j++) { const m = (lo + hi) / 2; if (runE(m) < f) lo = m; else hi = m } return recIn + .4 + 1.6 * hi + .12 });
    }
    chips.forEach((ch, i) => {
      const reached = t >= cts[i] - .05, act = i === cur && t < recIn, a0 = cts[i] + .2;
      const ex = act ? land(P(t, a0, a0 + .27)) : (reached ? 1 - exitE(P(t, (cts[i + 1] ?? recIn) - .05, (cts[i + 1] ?? recIn) + .13)) : 0);
      const w = lerp(56, ch.w, ex);
      const tk = nv.tickT && t >= nv.tickT[i] ? 1 : 0;
      css(ch.el, { left: STX[i] - w / 2 + 'px', width: w + 'px', opacity: rIn > 0 ? (reached ? 1 : .3) * fade(P(t, A('ch1') - .1 + i * .07, A('ch1') + .1 + i * .07)) : 0,
        background: act ? `rgba(255,255,255,${(.92 * ex + .14 * (1 - ex)).toFixed(3)})` : tk ? `rgba(${g},.9)` : 'rgba(255,255,255,.14)' });
      css(ch.n, { color: act && ex > .5 ? 'var(--ink)' : '#fff', opacity: tk ? 0 : 1 });
      css(ch.l, { color: 'var(--ink)', opacity: fade(P(ex, .45, 1)) });
      css(ch.k, { opacity: tk ? fade(P(t, nv.tickT[i], nv.tickT[i] + .12)) : 0 });
      css(ch.dot, { opacity: rIn > .5 ? (reached ? .9 : .35) : 0, transform: `scale(${1 + .6 * pulse(t, cts[i], .5)})` });
    });

    // ---- the price panel (row 4, explain): the tile unfolds, the line draws on "fell", the figure lands at its end
    const pu = heavy(P(t, A('lineIn') - .02, A('lineIn') + .53)), pv = heavy(P(t, A('ch2') - .02, A('ch2') + .34)), pk = pu * (1 - pv);
    if (pk > .002) {
      const x0 = lerp(np.x - SIZE / 2, 108, pk), y0 = lerp(np.y - SIZE / 2, 640, pk), w = lerp(SIZE, 740, pk), h = lerp(SIZE, 680, pk);
      css(panel.el, { opacity: 1, left: x0 + 'px', top: y0 + 'px', width: w + 'px', height: h + 'px', borderRadius: lerp(20, 34, pk) + 'px' });
      panel.red.style.opacity = 1 - fade(P(pk, .1, .7)); panel.glass.style.opacity = fade(P(pk, .1, .7));
      const co = fade(P(t, A('lineIn') + .25, A('lineIn') + .45)) * (1 - fade(P(t, A('ch2') - .06, A('ch2') + .12)));
      css(panel.body, { opacity: co, transform: `scale(${lerp(.97, 1, soft(P(t, A('lineIn') + .25, A('lineIn') + .6)))})`, transformOrigin: '50% 40%' });
      const nT = A('nvidia2'), fell = A('fell');
      const bK = draw(P(t, nT, nT + .3)); panel.base.setAttribute('stroke-dashoffset', 0); panel.base.style.opacity = bK; panel.base.setAttribute('x2', lerp(100, 690, bK));
      const lK = draw(P(t, fell, fell + .75));
      panel.line.setAttribute('stroke-dasharray', `${panel.len} ${panel.len}`); panel.line.setAttribute('stroke-dashoffset', panel.len * (1 - lK));
      panel.area.style.opacity = .9 * fade(P(t, fell + .5, fell + .9));
      panel.fri.style.opacity = fade(P(t, nT + .05, nT + .17));
      const mK = land(P(t, fell + .72, fell + .9)); panel.mon.setAttribute('r', 12 * mK);
      const ru = ((t - fell - .9) % .55 + .55) % .55 / .55;
      panel.ring.setAttribute('r', t > fell + .9 ? lerp(12, 38, soft(ru)) : 12); panel.ring.style.opacity = t > fell + .9 ? .7 * (1 - ru) : 0;
      const dimOld = 1 - .6 * fade(P(t, A('valueEnd') + .1, A('valueEnd') + .35));
      css(panel.friTag, { opacity: fade(P(t, nT + .2, nT + .32)) * dimOld });
      panel.friVal.textContent = E.money(nv.fig.prev.value, 'USD');
      css(panel.friVal, { opacity: fade(P(t, nT, nT + .14)) * dimOld, transform: `translateX(${(1 - land(P(t, nT, nT + .3))) * -24}px)` });
      panel.monVal.textContent = '$' + Math.round(nv.fig.low.value);
      css(panel.monVal, { opacity: fade(P(t, fell + .8, fell + .92)), transform: `translateY(${(1 - land(P(t, fell + .8, fell + 1.05))) * -16}px)` });
      const v0 = A('value'), v1 = A('valueEnd');
      panel.hero.textContent = E.fig(nv.figPct(), land(P(t, v0 + .09, v1)));
      css(panel.hero, { opacity: fade(P(t, v0, v0 + .2)), transform: `translateX(${(1 - land(P(t, v0, v0 + .4))) * -30}px) scale(${lerp(.94, 1, soft(P(t, v0, v0 + .52)))})`, transformOrigin: '0 50%',
        textShadow: `0 0 ${Math.round(30 + 30 * pulse(t, v1, .7))}px rgba(${l},.4)` });
      css(panel.dayLow, { opacity: fade(P(t, A('dayLow'), A('dayLow') + .14)), transform: `translateX(${(1 - land(P(t, A('dayLow'), A('dayLow') + .27))) * -20}px)` });
    } else panel.el.style.opacity = 0;

    // ---- case cards (rows 6–11)
    const out3 = k => exitE(P(t, A('soldIn') + k, A('soldIn') + k + .24));
    const cardAt = (el, t0, y, dimT, undimT, exitK) => {
      const i = land(P(t, t0, t0 + .36)), o = fade(P(t, t0, t0 + .18));
      const dimK = (dimT ? fade(P(t, dimT, dimT + .25)) : 0) * (undimT ? 1 - fade(P(t, undimT, undimT + .25)) : 1);
      css(el, { top: y + 'px', opacity: o * (1 - .55 * dimK) * (1 - exitK), transform: `translateX(${(1 - i) * 60 + exitK * 40}px) scale(${lerp(.96, 1, soft(P(t, t0, t0 + .47)))})` });
      return o * (1 - exitK);
    };
    const c1 = cardAt(cards.c1, A('reports'), 680, A('ch4'), 0, out3(.07));
    const c1m = land(P(t, A('china'), A('china') + .3)); css(cards.c1more, { height: (60 * c1m) + 'px', opacity: fade(P(t, A('china'), A('china') + .2)) });
    const c2 = cardAt(cards.c2, A('investigation'), 912, A('denies'), A('boardWords'), out3(.16));
    const qK = land(P(t, A('reason'), A('reason') + .34)); css(cards.c2more, { height: (120 * qK) + 'px', opacity: fade(P(t, A('reason'), A('reason') + .2)) });
    cards.c2tg.style.opacity = 1 - fade(P(t, A('boardWords') - .1, A('boardWords') + .1));
    const c3 = cardAt(cards.c3, A('denies'), 1190, A('boardWords'), 0, out3(0));
    const ceoK = land(P(t, A('jensen'), A('jensen') + .3));
    css(ceo, { top: (np.y + np.sz / 2 + 22) + 'px', opacity: fade(P(t, A('jensen'), A('jensen') + .15)) * (1 - exitE(P(t, A('china') - .4, A('china') - .2))), transform: `translateY(${(1 - ceoK) * -12}px)` });
    [[c1, 680 + 60, A('reports') - .14], [c2, 912 + 60, A('investigation') - .14], [c3, 1190 + 50, A('denies') - .14]].forEach(([o, y, t0], i) => {
      const ln = tethers.querySelector('.t' + i), k = draw(P(t, t0, t0 + .13)), x0 = np.x + np.sz / 2 + 4, y0 = np.y;
      ln.setAttribute('x1', x0); ln.setAttribute('y1', y0); ln.setAttribute('x2', lerp(x0, 578, k)); ln.setAttribute('y2', lerp(y0, y, k)); ln.style.opacity = Math.min(o, k) * .9;
    });

    // ---- the fund box (rows 13–14)
    const fb = draw(P(t, A('fund'), A('fund') + .45)), rc = recapK(t), rise = riseK(t), fOut = exitE(P(t, A('recapIn'), A('recapIn') + .25));
    const fby = CY + BDROP * gatherK(t) - RISE * rise;
    css(fund.box, { left: (CX - 356) + 'px', top: (fby - 356) + 'px', opacity: (fb > 0 ? 1 : 0) * (1 - fOut) });
    fund.rect.setAttribute('stroke-dasharray', `${fund.per} ${fund.per}`); fund.rect.setAttribute('stroke-dashoffset', fund.per * (1 - fb));
    fund.rect.setAttribute('stroke', A('up2') < t ? `rgb(${g})` : '#fff');
    fund.box.style.filter = t > A('up2') ? `drop-shadow(0 0 ${Math.round(10 + 20 * pulse(t, A('up2'), .8))}px rgba(${g},.8))` : 'none';
    css(fund.lbl, { left: (CX - 320) + 'px', top: (fby + 372) + 'px', opacity: fade(P(t, A('fund') + .2, A('fund') + .34)) * (1 - fOut), transform: `translateY(${(1 - land(P(t, A('fund') + .2, A('fund') + .5))) * 14}px)` });
    const ix = land(P(t, A('index'), A('index') + .27));
    css(fund.idx, { left: (CX + 176) + 'px', top: (fby + 298) + 'px', opacity: fade(P(t, A('index'), A('index') + .13)) * (1 - fOut), transform: `scale(${lerp(.85, 1, ix) + .06 * pulse(t, A('up2'), .5)})` });
    // ---- recap labels (row 15)
    const rcOut = exitE(P(t, A('aloneIn'), A('aloneIn') + .2));
    css(recap.fund, { left: (690 - 200) + 'px', top: '1060px', opacity: fade(P(t, A('absorb'), A('absorb') + .15)) * (1 - rcOut), transform: `translateY(${(1 - land(P(t, A('absorb'), A('absorb') + .3))) * 14}px)` });
    css(recap.stock, { left: (270 - 200) + 'px', top: '1060px', opacity: fade(P(t, A('company') + .45, A('company') + .6)) * (1 - rcOut), transform: `translateY(${(1 - land(P(t, A('company') + .45, A('company') + .75))) * 14}px)` });
    // ---- CTA (rows 17–18)
    const ci = (el, t0) => { const k = land(P(t, t0, t0 + .36)); css(el, { opacity: fade(P(t, t0, t0 + .16)), transform: `translateY(${(1 - k) * 22}px) scale(${lerp(.92, 1, soft(P(t, t0, t0 + .47)))})` }) };
    ci(cta.stock, A('ctaIn')); ci(cta.q, A('or')); ci(cta.fund, A('fundQ')); ci(cta.ls, A('ctaIn') + .2); ci(cta.lf, A('fundQ') + .14);
    cta.q.style.textShadow = `0 0 ${Math.round(20 + 20 * Math.abs(Math.sin((t - A('or')) * 3)))}px rgba(255,255,255,.35)`;
    const cp = land(P(t, A('comment'), A('comment') + .3));
    css(cta.pill, { opacity: fade(P(t, A('comment'), A('comment') + .15)), transform: `translateY(${(1 - cp) * 18}px)` });
    cta.chev.style.transform = `translateY(${6 * Math.abs(Math.sin((t - A('comment')) * 4.2))}px) rotate(45deg)`;
    // scrims follow the light: lighter in the poster (the tile fills the frame), full once the rail is up
    const scr = A(nv.at.kin ? 'ch1' : 'reveal'); scrimT.style.opacity = lerp(.35, 1, fade(P(t, scr, scr + .4)));
  };
  nv.figPct = () => ({ pct: (nv.fig.low.value / nv.fig.prev.value - 1) * 100 });
  nv.frame = t => { if (nv.lastT === t) return; nv.lastT = t; nv.render(t) };

  // ---- background: the night behind the wall — graded deep green-black, drifting haze, a slow light sweep, grain
  E.background('wall-night', {
    build(el) {
      const g = G(), ink = I();
      el.style.background = `radial-gradient(90% 60% at 50% 52%,rgba(${g},.26) 0%,rgba(${ink},1) 62%),linear-gradient(rgba(0,0,0,.6),rgba(0,0,0,.6))`;
      el.style.backgroundBlendMode = 'normal';
      el.innerHTML = `<div class="abs hz1" style="left:-300px;top:500px;width:1700px;height:700px;border-radius:50%;background:radial-gradient(closest-side,rgba(${g},.22),rgba(${g},0))"></div>
        <div class="abs hz2" style="left:-200px;top:1300px;width:1500px;height:600px;border-radius:50%;background:radial-gradient(closest-side,rgba(${E.T.lossRGB},.10),rgba(${E.T.lossRGB},0))"></div>
        <div class="abs vig" style="inset:0;background:radial-gradient(120% 90% at 50% 48%,rgba(0,0,0,0) 55%,rgba(0,0,0,.65) 100%)"></div>
        <canvas class="abs gr" width="270" height="480" style="left:0;top:0;width:1080px;height:1920px;opacity:.07;image-rendering:pixelated"></canvas>`;
      const gr = el.querySelector('.gr').getContext('2d');
      el._grain = gr; el._img = gr.createImageData(270, 480);
    },
    render(el, t) {
      css(el.querySelector('.hz1'), { transform: `translateX(${(-80 + 26 * t) % 160}px)` });   // ambient drift: linear by design
      css(el.querySelector('.hz2'), { transform: `translateX(${60 - 14 * t}px)` });
      const f = Math.floor(t * 25), d = el._img.data;
      for (let i = 0; i < d.length; i += 4) { const v = H(i * .37 + f * 91.7) * 255; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255 }
      el._grain.putImageData(el._img, 0, 0);
    },
  });
})();
