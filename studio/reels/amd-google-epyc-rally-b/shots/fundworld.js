// fundworld.js — the shared A-roll world of amd-google-epyc-rally-b (design language: ui-world).
// One light-mode phone in a daylight studio carries both PingHook (0–4.8 s) and HostSlot (4.8–9.8 s): the DOM is built
// once and re-parented into whichever shot's layer owns the moment, so the hand-over has no seam.
// Generic app chrome (no broker brand); only AMD's and Google's marks appear, on their own rows/cards.
// Every frame is a pure function of t. Figures come from props (prices.json figures), never typed here.
'use strict';
(() => {
  const FW = E.FW = { a1: null, a2: null, built: false };
  const MONO = 'fw-mono', INK = '#11161C', SUB = '#5B6573', GAIN = '#00A870';
  // the phone, in rig coordinates (the rig is a full 1080×1920 plane, rotated about the phone's centre)
  const PH = { x: 180, y: 210, w: 760, h: 1580 }, SC = { x: 200, y: 230, w: 720, h: 1540 };
  const OX = 560, OY = 1000, PERSP = 2600;
  const ROWH = 124, LIST = 320, AMDI = 4;
  const hash = n => { const x = Math.sin(n * 91.7 + 13.1) * 43758.5453; return x - Math.floor(x) };
  let C;   // curves, made once E is ready
  const curves = () => C || (C = {
    land: E.bez(.08, .55, .2, 1), heavy: E.bez(.65, 0, .3, 1), whip: E.bez(.8, 0, .2, 1), std: E.bez(.4, 0, .2, 1),
    soft: E.bez(.2, 0, 0, 1), line: E.bez(.25, .8, .25, 1), exit: E.bez(.5, 0, .8, .4), sym: E.bez(.54, 0, .44, 1),
    glide: E.bez(.16, 1, .3, 1), scroll: E.bez(.16, .8, .3, 1), word: E.bez(.5, 1, .89, 1), lin: x => x,
  });
  // piecewise keyframes: K = [[t, v, ease?]], the ease belongs to the segment that ends at that key
  const kf = (t, K, log) => {
    const f = v => log ? Math.log(v) : v, g = v => log ? Math.exp(v) : v;
    if (t <= K[0][0]) return K[0][1];
    for (let i = 1; i < K.length; i++) if (t < K[i][0]) {
      const a = K[i - 1], b = K[i], u = (b[2] || E.eIO)((t - a[0]) / (b[0] - a[0]));
      return g(E.lerp(f(a[1]), f(b[1]), u));
    }
    return K[K.length - 1][1];
  };
  const box = (x, y, w, h, extra = '') => `position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;${extra}`;
  // AMD's arrow mark, cropped from the wordmark asset, white on an ink app-icon tile
  const amdTile = (sz, r) => {
    const a = Math.round(sz * .56), w = a * 1600 / 382, off = a * 1218 / 382;
    return `<div style="${box(0, 0, sz, sz, `border-radius:${r}px;background:${INK};overflow:hidden`)}"><div style="${box((sz - a) / 2, (sz - a) / 2, a, a, 'overflow:hidden')}">` +
      `<img src="${E.asset('assets/logo-amd.png')}" style="position:absolute;left:${-off}px;top:0;width:${w}px;height:${a}px;filter:invert(1)"></div></div>`;
  };
  const tri = (sz, col) => `<svg width="${sz}" height="${sz}" viewBox="0 0 20 20" style="display:block"><path d="M10 3 L18 16 H2 Z" fill="${col}"/></svg>`;
  // the gain chip (the reel's repeatable asset): built at the hero size, scaled down where it sits in the UI
  const chipHTML = (txt, asset = 'gain-chip') => `<div data-asset="${asset}" style="${box(0, 0, 372, 104, `display:flex;align-items:center;justify-content:center;gap:14px;border-radius:999px;background:#FFFFFF;box-shadow:0 0 0 2px rgba(0,168,112,.28) inset`)}">` +
    `${tri(40, GAIN)}<span class="${MONO}" style="font-size:64px;font-weight:700;color:${GAIN};line-height:1">${E.esc(txt)}</span></div>`;

  FW.build = (fig) => {
    if (FW.built) return FW; FW.built = true;
    const pct = fig.change ?? fig.value;
    const gain = (pct >= 0 ? '+' : '−') + Math.abs(pct).toFixed(1) + '%';
    const prev = E.money(fig.prev, fig.currency || 'USD'), last = E.money(fig.value, fig.currency || 'USD');
    // other holdings: dimmed rows, no names, no numbers (nothing on screen that isn't verified)
    const rows = [...Array(9)].map((_, i) => {
      if (i === AMDI) return `<div data-row="${i}" style="${box(0, i * ROWH, 688, ROWH)}"></div>`;
      const w1 = 120 + Math.round(hash(i) * 90), w2 = 70 + Math.round(hash(i + 20) * 70), tone = ['#E3E7ED', '#DADFE6', '#E8EBF0', '#D5DBE3'][i % 4];
      const pts = [...Array(9)].map((_, j) => `${j * 13.5},${(22 + Math.sin(j * (0.8 + hash(i) * 1.3) + i) * 13 + (hash(i * 9 + j) - .5) * 10).toFixed(1)}`).join(' ');
      return `<div data-row="${i}" style="${box(0, i * ROWH, 688, ROWH)}">
<div style="${box(16, 30, 64, 64, `border-radius:50%;background:${tone}`)}"></div>
<div class="fw-sk" style="left:100px;top:40px;width:${w1}px;height:20px"></div>
<div class="fw-sk" style="left:100px;top:74px;width:${w2}px;height:14px;background:#EDF0F3"></div>
<svg style="${box(452, 36, 110, 46)}" viewBox="0 0 110 46"><polyline points="${pts}" fill="none" stroke="#C9D0D8" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>
<div class="fw-sk" style="left:588px;top:50px;width:76px;height:18px"></div>
${i < 8 ? `<div style="${box(100, ROWH - 1, 588, 1, 'background:#ECEFF3')}"></div>` : ''}</div>`;
    }).join('');
    const tabbar = `<div style="${box(0, 1418, 720, 122, 'background:#FFFFFF;box-shadow:0 -1px 0 #E6E9EE')}">
${[0, 1, 2, 3].map(j => `<div style="${box(78 + j * 170, 30, 44, 36, `border-radius:12px;background:${j === 1 ? INK : '#D9DEE5'}`)}"></div>`).join('')}
<div style="${box(260, 100, 200, 8, `border-radius:4px;background:${INK}`)}"></div></div>`;
    const chevron = `<svg style="${box(26, 84, 30, 30)}" viewBox="0 0 30 30"><path d="M19 5 L9 15 L19 25" fill="none" stroke="${INK}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
    // the CPU and the AI chip, drawn (no stock art)
    const cores = [...Array(16)].map((_, j) => `<div data-core="${j}" style="${box(14 + (j % 4) * 30, 14 + Math.floor(j / 4) * 30, 24, 24, 'border-radius:5px;background:#2A3542')}"></div>`).join('');
    const pkg = (k) => `<div data-pkg="${k}" data-asset="${k ? 'tpu-stack' : 'tpu-die'}" style="${box(206, 92, 260, 260, `border-radius:28px;background:#EEF1F5;box-shadow:0 0 0 2px #D3D9E1 inset,0 10px 24px rgba(17,22,28,.10)`)}">
<div data-pins style="${box(-10, 30, 280, 200, 'background:repeating-linear-gradient(180deg,#C5CCD5 0 6px,transparent 6px 18px);clip-path:polygon(0 0,10px 0,10px 100%,0 100%,0 0,270px 0,280px 0,280px 100%,270px 100%,270px 0)')}"></div>
<div style="${box(64, 64, 132, 132, 'border-radius:16px;background:#1A222C;overflow:hidden')}">${k ? '' : cores}</div></div>`;
    const cpu = `<div style="${box(262, 22, 60, 56, 'border-radius:10px;background:#EEF1F5;box-shadow:0 0 0 2px #D3D9E1 inset')}">
${[0, 1, 2, 3].map(j => `<div style="${box(8 + (j % 2) * 30, 8 + Math.floor(j / 2) * 24, 14, 16, 'border-radius:3px;background:#2A3542')}"></div>`).join('')}
<div style="${box(25, 19, 10, 18, 'border-radius:2px;background:#7C8796')}"></div></div>`;

    const root = E.el(`<div class="abs" data-fw style="left:0;top:0;width:1080px;height:1920px">
<div data-z class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:0 0">
  <div data-floor class="abs" style="${box(250, 1700, 720, 150, 'border-radius:50%;background:radial-gradient(closest-side,rgba(17,22,28,.26),rgba(17,22,28,0));filter:blur(18px)')}"></div>
  <div class="abs" style="left:0;top:0;width:1080px;height:1920px;perspective:${PERSP}px;perspective-origin:${OX}px ${OY}px">
   <div data-rig class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-style:preserve-3d;transform-origin:${OX}px ${OY}px">
    <div data-body data-asset="phone" style="${box(PH.x, PH.y, PH.w, PH.h, 'border-radius:106px;background:linear-gradient(135deg,#4A525C 0%,#1A1F25 30%,#2C333B 58%,#0E1115 100%);box-shadow:44px 64px 120px rgba(17,22,28,.30),12px 18px 34px rgba(17,22,28,.16),inset 0 0 0 2px rgba(255,255,255,.22),inset 0 0 0 7px rgba(0,0,0,.35)')}">
     <div data-screen style="${box(20, 20, SC.w, SC.h, 'border-radius:86px;overflow:hidden;background:#EEF2F6')}">
      <div style="${box(0, 0, 720, 1540, 'background:linear-gradient(165deg,#FFD3B8 0%,#F7C9D6 34%,#DCCDF3 64%,#C9DDF8 100%)')}"></div>
      <div style="${box(-200, 900, 1100, 800, 'border-radius:50%;background:radial-gradient(closest-side,rgba(255,170,110,.45),rgba(255,170,110,0))')}"></div>
      <div style="${box(32, 1080, 316, 150, 'border-radius:36px;background:rgba(255,255,255,.32)')}"></div>
      <div style="${box(372, 1080, 316, 150, 'border-radius:36px;background:rgba(255,255,255,.32)')}"></div>
      <div style="${box(286, 1300, 148, 148, 'border-radius:50%;background:rgba(255,255,255,.36)')}"></div>
     </div>
    </div>
    <div data-sheet data-asset="fund-screen" style="${box(SC.x + 16, SC.y + 66, 688, 184, 'overflow:hidden;transform-origin:50% 0')}">
     <div data-bn style="${box(0, 0, 688, 184)}">
      <div data-bnav style="${box(24, 46, 92, 92)}">${amdTile(92, 24)}</div>
      <div class="${MONO}" style="${box(136, 26, 220, 80, `font-size:64px;font-weight:700;color:${INK};line-height:80px`)}">AMD</div>
      <div data-bnfig data-asset="gain-chip" style="${box(400, 38, 264, 60, 'overflow:hidden')}"><div data-bnin style="${box(0, 0, 264, 60, 'display:flex;align-items:center;justify-content:flex-end;gap:10px')}">${tri(26, GAIN)}<span class="${MONO}" style="font-size:44px;font-weight:700;color:${GAIN};line-height:60px">${E.esc(gain)}</span></div></div>
      <div data-bnbody class="fw-sans" style="${box(136, 112, 520, 40, `font-size:30px;font-weight:500;color:${SUB};line-height:40px;white-space:nowrap`)}">Your Nasdaq 100 fund</div>
     </div>
     <div data-fund style="${box(0, 0, 720, 1540)}">
      <div data-fin style="${box(0, 0, 720, 1540)}">
       <div data-scroll style="${box(0, 0, 720, 1540)}">
        <div data-chev>${chevron}</div>
        <div data-ficon style="${box(32, 118, 84, 84, 'border-radius:22px;background:linear-gradient(135deg,#E6F6EF,#DCE7F6);overflow:hidden')}"><svg style="${box(18, 20, 48, 44)}" viewBox="0 0 48 44"><rect x="2" y="26" width="10" height="16" rx="3" fill="#9AA6B4"/><rect x="19" y="14" width="10" height="28" rx="3" fill="#7D8999"/><rect x="36" y="2" width="10" height="40" rx="3" fill="${INK}"/></svg></div>
        <div data-ftitle class="fw-sans" style="${box(136, 120, 560, 56, `font-size:44px;font-weight:650;color:${INK};letter-spacing:-.02em;line-height:56px;white-space:nowrap`)}">Your Nasdaq 100 fund</div>
        <div data-fnav class="fw-sk" style="left:136px;top:184px;width:190px;height:18px"></div>
        <div data-tabs style="${box(0, 236, 720, 70)}">
         <div class="fw-sans" style="${box(32, 10, 200, 40, `font-size:30px;font-weight:620;color:${INK};line-height:40px`)}">Holdings</div>
         <div data-uline style="${box(32, 58, 128, 4, `border-radius:2px;background:${INK};transform-origin:0 0`)}"></div>
         <div class="fw-sk" style="left:216px;top:22px;width:110px;height:16px"></div>
         <div class="fw-sk" style="left:366px;top:22px;width:86px;height:16px"></div>
        </div>
        <div data-list data-asset="holdings-rows" style="${box(16, LIST, 688, 9 * ROWH, 'border-radius:28px;background:#FFFFFF;box-shadow:0 1px 0 rgba(17,22,28,.04)')}">${rows}</div>
       </div>
       <div data-tabbar>${tabbar}</div>
       <div data-fdim style="${box(0, 0, 720, 1540, 'background:#11161C;opacity:0')}"></div>
      </div>
     </div>
    </div>
    <div data-row4 data-asset="amd-row" style="${box(SC.x + 16, 0, 688, ROWH, 'border-radius:22px;background:#FFFFFF;transform-origin:50% 50%')}">
     <div data-tint style="${box(0, 0, 688, ROWH, 'border-radius:22px;background:rgba(0,168,112,.07);opacity:0')}"></div>
     <div style="${box(16, 30, 64, 64)}">${amdTile(64, 18)}</div>
     <div class="${MONO}" style="${box(100, 18, 120, 52, `font-size:44px;font-weight:700;color:${INK};line-height:52px`)}">AMD</div>
     <div data-rtri style="${box(196, 32, 24, 24)}">${tri(24, GAIN)}</div>
     <div data-p449 class="${MONO}" style="${box(100, 70, 150, 40, `font-size:30px;font-weight:500;color:${SUB};line-height:40px`)}">${E.esc(prev)}</div>
     <svg data-arrow style="${box(240, 82, 40, 18)};transform-origin:0 50%" viewBox="0 0 40 18"><path d="M2 9 H34 M27 3 L35 9 L27 15" fill="none" stroke="${SUB}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>
     <div data-asset="price-step" style="${box(288, 70, 160, 40, 'overflow:hidden')}"><div data-p508 class="${MONO}" style="${box(0, 0, 160, 40, `font-size:30px;font-weight:650;color:${INK};line-height:40px`)}">${E.esc(last)}</div></div>
    </div>
    <div data-detail data-asset="amd-screen" style="${box(SC.x, SC.y, SC.w, SC.h, 'border-radius:86px;overflow:hidden')}">
     <div data-din style="${box(0, 0, 720, 1540, 'background:#F4F6F9;box-shadow:-24px 0 48px rgba(17,22,28,.12)')}">
      ${chevron}
      <div style="${box(72, 92, 72, 72)}">${amdTile(72, 20)}</div>
      <div class="${MONO}" style="${box(160, 98, 120, 60, `font-size:44px;font-weight:700;color:${INK};line-height:60px`)}">AMD</div>
      <div class="fw-sk" style="left:40px;top:830px;width:300px;height:22px"></div>
      <div class="fw-sk" style="left:40px;top:874px;width:420px;height:16px;background:#ECEFF3"></div>
      <div style="${box(24, 920, 672, 420, 'border-radius:32px;background:rgba(255,255,255,.75)')}"></div>
      ${tabbar}
     </div>
    </div>
    <div data-gcard data-asset="spec-card" style="${box(SC.x + 24, SC.y + 220, 672, 580, 'border-radius:34px;background:#FFFFFF;transform-style:preserve-3d;transform-origin:50% 50%')}">
     <img data-glogo src="${E.asset('assets/logo-google.png')}" style="${box(32, 34, 145, 44)}">
     <div data-inhouse data-asset="inhouse-pill" class="fw-sans" style="${box(400, 30, 244, 52, `border-radius:999px;background:#EEF1F5;font-size:30px;font-weight:600;color:${INK};line-height:52px;text-align:center`)}">Made in-house</div>
     <div data-pkg2wrap>${pkg(2)}</div><div data-pkg1wrap>${pkg(1)}</div><div data-pkg0wrap>${pkg(0)}</div>
     <div data-tpu class="fw-sans" style="${box(236, 372, 200, 30, `font-size:22px;font-weight:650;letter-spacing:.14em;color:${SUB};text-align:center;line-height:30px`)}">TPU 8tx</div>
     <div data-div style="${box(32, 430, 608, 2, 'background:#ECEFF3;transform-origin:0 50%')}"></div>
     <div data-hostl class="fw-sans" style="${box(32, 490, 240, 40, `font-size:30px;font-weight:500;color:${SUB};line-height:40px`)}">Host CPU</div>
     <div data-slot data-asset="host-slot" style="${box(300, 462, 340, 100, 'border-radius:22px;box-shadow:inset 0 0 0 3px #C3CAD3;background:repeating-linear-gradient(135deg,rgba(17,22,28,.025) 0 10px,transparent 10px 20px)')}"></div>
     <svg data-link data-asset="link-line" style="${box(300, 380, 200, 90)}" viewBox="0 0 200 90"><path d="M36 30 V50 H170 V82" fill="none" stroke="${INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1"/></svg>
     <div data-acard data-asset="epyc-card" style="${box(300, 462, 340, 100, `border-radius:22px;background:#FFFFFF;box-shadow:0 0 0 2px ${INK} inset,0 16px 34px rgba(17,22,28,.16);transform-style:preserve-3d`)}">
      <div style="${box(18, 18, 64, 64)}">${amdTile(64, 18)}</div>
      <div class="${MONO}" style="${box(98, 22, 150, 56, `font-size:44px;font-weight:700;color:${INK};line-height:56px`)}">EPYC</div>
      ${cpu}
      <div data-badge2 style="${box(218, -62, 372, 104, 'transform-origin:0 50%')}">${chipHTML(gain)}</div>
     </div>
     <div data-touch2 style="${box(424, 466, 92, 92)}"><div data-ring2 style="${box(0, 0, 92, 92, 'border-radius:50%;box-shadow:0 0 0 3px rgba(17,22,28,.28)')}"></div><div style="${box(0, 0, 92, 92, 'border-radius:50%;background:rgba(17,22,28,.16);box-shadow:inset 0 0 0 3px rgba(255,255,255,.85),0 6px 18px rgba(17,22,28,.16)')}"></div></div>
    </div>
    <div data-status style="${box(SC.x, SC.y, SC.w, 70)}">
     <div style="${box(292, 16, 136, 40, 'border-radius:20px;background:#0B0E12')}"></div>
     <div style="${box(560, 30, 6, 10, `background:${INK};border-radius:2px`)}"></div><div style="${box(569, 26, 6, 14, `background:${INK};border-radius:2px`)}"></div><div style="${box(578, 22, 6, 18, `background:${INK};border-radius:2px`)}"></div>
     <div style="${box(600, 22, 40, 19, `border-radius:6px;box-shadow:inset 0 0 0 2px ${INK}`)}"><div style="${box(4, 4, 26, 11, `border-radius:3px;background:${INK}`)}"></div></div>
    </div>
    <div data-touch data-asset="thumb" style="${box(0, 0, 92, 92)}"><div data-ring style="${box(0, 0, 92, 92, 'border-radius:50%;box-shadow:0 0 0 3px rgba(17,22,28,.28)')}"></div><div style="${box(0, 0, 92, 92, 'border-radius:50%;background:rgba(17,22,28,.16);box-shadow:inset 0 0 0 3px rgba(255,255,255,.85),0 6px 18px rgba(17,22,28,.16)')}"></div></div>
    <div data-chip style="${box(0, 0, 372, 104, 'transform-origin:50% 50%')}">
     ${chipHTML(gain)}
     <div data-ctag data-asset="close-tag" class="fw-sans" style="${box(36, 120, 300, 30, `font-size:22px;font-weight:650;letter-spacing:.16em;color:${SUB};text-align:center;line-height:30px`)}">MONDAY CLOSE</div>
     <div data-cline style="${box(126, 156, 120, 3, `background:${GAIN};border-radius:2px;transform-origin:50% 50%`)}"></div>
    </div>
   </div>
  </div>
 </div>
</div>`);
    const q = s => root.querySelector(`[data-${s}]`);
    Object.assign(FW, { root, q, rowsEls: [...root.querySelectorAll('[data-list] > [data-row]')], cores: [...root.querySelectorAll('[data-core]')] });
    FW.el = {};
    ['z', 'floor', 'rig', 'body', 'sheet', 'bn', 'bnav', 'bnin', 'bnbody', 'fund', 'fin', 'scroll', 'chev', 'ficon', 'ftitle', 'fnav', 'tabs', 'uline', 'list', 'tabbar', 'fdim',
      'row4', 'tint', 'rtri', 'p449', 'arrow', 'p508', 'detail', 'din', 'gcard', 'glogo', 'inhouse', 'pkg0wrap', 'pkg1wrap', 'pkg2wrap', 'tpu', 'div', 'hostl', 'slot', 'link',
      'acard', 'badge2', 'touch2', 'ring2', 'status', 'touch', 'ring', 'chip', 'ctag', 'cline'].forEach(k => FW.el[k] = q(k));
    FW.el.pins = [...root.querySelectorAll('[data-pins]')];
    FW.el.sicons = [...FW.el.status.children].slice(1);
    FW.el.linkPath = FW.el.link.querySelector('path');
    // core light-up order: uneven, seeded (never an even stagger)
    FW.coreOff = FW.cores.map((_, j) => +(hash(j * 3.7) * .2).toFixed(3));
    return FW;
  };

  FW.attach = cam => { if (FW.root.parentNode !== cam) cam.appendChild(FW.root) };

  // where the shot hands over (PingHook → HostSlot): the second shot's in-anchor
  FW.render = (t) => {
    const c = curves(), a = FW.a1, b = FW.a2 || { in: 1e9 }, el = FW.el, P = E.P, L = E.lerp;
    // ── rig: the phone turns in from frame 0, breathes, and turns away as the cards escape ──
    const rx = 5 + .6 * Math.sin(t * .5), rz = -2.5 + .4 * Math.sin(t * .31);
    const ry = 12 + 6 * (1 - c.land(P(t, 0, .9))) + 1.1 * Math.sin(t * .37) + 7 * c.heavy(P(t, b.but, b.but + .68));
    E.css(el.rig, { transform: `rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg)` });
    // ── zoom: a slow push, the dive into the AMD row, the pull back to the whole phone (ln-space, curve per segment) ──
    const tz = a.thirteen - .18;
    const z = kf(t, [[0, 1.2], [a.it, 1.15, E.eIO], [tz, 1.30, c.heavy], [b.in, 1.35, c.lin], [b.in + .65, .98, c.sym], [b.in + 6, 1.02, c.lin]], true);
    const fx = kf(t, [[0, 528], [a.it, 548, E.eIO], [tz, 524, c.heavy], [b.in, 524, c.lin], [b.in + .65, 520, c.sym]]);
    const fy = kf(t, [[0, 640], [a.it, 800, E.eIO], [tz, 904, c.heavy], [b.in, 898, c.lin], [b.in + .65, 905, c.sym]]);
    E.css(el.z, { transform: `translate(478px,860px) scale(${z}) translate(${-fx}px,${-fy}px)` });
    // depth of field: the phone softens behind the hero chip, and again behind the escaping cards
    const dof = 4.5 * c.std(P(t, a.thirteen + .02, a.thirteen + .34)) * (1 - c.std(P(t, b.in, b.in + .26))) + 3 * c.std(P(t, b.but + .05, b.but + .5));
    const blur = dof > .05 ? `blur(${dof.toFixed(2)}px)` : 'none';
    el.body.style.filter = blur; el.sheet.style.filter = blur; el.detail.style.filter = blur; el.status.style.filter = blur;

    // ── the notification drops (frame 0 is mid-drop, bigger than the phone) and becomes the fund screen on the tap ──
    const dk = c.land(P(t, -.1, .42)), ds = c.soft(P(t, -.1, .55));
    const ex = c.std(P(t, a.your + .04, a.your + .42));
    const r0 = [SC.x + 16, SC.y + 66, 688, 184], r1 = [SC.x, SC.y, SC.w, SC.h];
    const R = r0.map((v, i) => L(v, r1[i], ex));
    E.css(el.sheet, {
      left: R[0] + 'px', top: R[1] + 'px', width: R[2] + 'px', height: R[3] + 'px', borderRadius: L(40, 86, ex) + 'px',
      background: ex > 0 ? `rgb(${[255, 255, 255].map((v, i) => Math.round(L(v, [244, 246, 249][i], ex))).join(',')})` : 'rgba(255,255,255,.97)',
      boxShadow: `0 ${L(22, 0, ex)}px ${L(60, 0, ex)}px rgba(17,22,28,${L(.18, 0, ex)})`,
      transform: `translateY(${L(-300, 0, dk)}px) scale(${L(L(1.42, 1.1, ds), 1, ex)})`,
    });
    const bnOut = c.std(P(t, a.your + .1, a.your + .2));
    E.css(el.bn, { opacity: 1 - bnOut, filter: bnOut > 0 ? `blur(${bnOut * 6}px)` : 'none' });
    const av = c.soft(P(t, .04, .3));
    E.css(el.bnav, { opacity: av, transform: `scale(${L(.7, 1, av)})` });
    E.css(el.bnin, { transform: `translateY(${L(60, 0, c.line(P(t, .26, .5)))}px)` });
    const bb = c.word(P(t, .56, .7));
    E.css(el.bnbody, { opacity: bb, filter: `blur(${(1 - bb) * 12}px)`, transform: `translateX(${(1 - c.land(P(t, .56, .83))) * 18}px)` });
    // fund screen: content pinned to the screen while the sheet grows
    E.css(el.fund, { left: (SC.x - R[0]) + 'px', top: (SC.y - R[1]) + 'px', opacity: t >= a.your ? 1 : 0 });
    const S = 210 * c.scroll(P(t, a.it + .05, a.it + .62));
    el.scroll.style.transform = `translateY(${-S}px)`;
    const inE = (e, t0, dx = -12, d = .22) => { const k = c.land(P(t, t0, t0 + d)); E.css(e, { opacity: c.std(P(t, t0, t0 + d * .55)), transform: `translateX(${(1 - k) * dx}px)` }) };
    inE(el.chev, a.your + .08);
    const fi = c.soft(P(t, a.your + .13, a.your + .4)); E.css(el.ficon, { opacity: c.std(P(t, a.your + .13, a.your + .27)), transform: `scale(${L(.8, 1, fi)})` });
    const ft = c.word(P(t, a.nasdaq, a.nasdaq + .13)), titleY = 120 - S;
    E.css(el.ftitle, { opacity: ft * E.clamp((titleY - 30) / 70), filter: `blur(${(1 - ft) * 12}px)`, transform: `translateX(${(1 - c.land(P(t, a.nasdaq, a.nasdaq + .27))) * 18}px)` });
    inE(el.fnav, a.nasdaq + .14, 14);
    E.css(el.tabs, { opacity: c.std(P(t, a.nasdaq + .27, a.nasdaq + .4)) * E.clamp((236 - S - 30) / 60) });
    el.uline.style.transform = `scaleX(${c.std(P(t, a.nasdaq + .31, a.nasdaq + .45))})`;
    E.css(el.tabbar, { opacity: c.std(P(t, a.your + .18, a.your + .32)) });
    el.list.style.opacity = c.std(P(t, a.fund - .12, a.fund + .02)).toFixed(3);
    // rows: the AMD row leads, the others react outward at uneven delays
    const OFF = { 3: .07, 5: .10, 2: .16, 6: .21, 1: .24, 7: .33, 0: .37, 8: .44 };
    const dim = 1 - .62 * c.std(P(t, a.it + .3, a.it + .62));
    FW.rowsEls.forEach((r, i) => {
      if (i === AMDI) return;
      const s0 = a.fund + OFF[i], k = c.land(P(t, s0, s0 + .27));
      const part = i === 3 ? -12 * c.land(P(t, a.jumped + .05, a.jumped + .3)) : i === 5 ? 12 * c.land(P(t, a.jumped + .1, a.jumped + .36)) : 0;
      E.css(r, { opacity: c.std(P(t, s0, s0 + .16)) * dim, transform: `translate(${(1 - k) * 36}px,${part}px)` });
    });
    // the push navigation out of the fund screen (HostSlot's exit move)
    const nav = c.whip(P(t, b.in + .04, b.in + .46));
    E.css(el.fin, { transform: `translateX(${-216 * nav}px)` });
    // haptic-focus dim: the app darkens behind the lifted row and the chip (the phone's own focus view), lifts on the exit
    const focusDim = .38 * c.std(P(t, a.thirteen + .04, a.thirteen + .4)) * (1 - c.std(P(t, b.in, b.in + .3)));
    el.fdim.style.opacity = Math.max(.26 * nav, focusDim).toFixed(3);
    E.css(el.sheet, { display: t < b.in + .5 ? 'block' : 'none' });

    // ── the AMD row: lands first, lifts off the list on "jumped", the price steps once ──
    const rowY = SC.y + LIST + AMDI * ROWH - S;
    const rk = c.land(P(t, a.fund, a.fund + .27));
    const lz = 90 * c.land(P(t, a.jumped, a.jumped + .26)), rs = 1 + .03 * c.soft(P(t, a.jumped, a.jumped + .34)), sh = c.std(P(t, a.jumped, a.jumped + .14));
    const rOut = c.std(P(t, b.in, b.in + .18));
    E.css(el.row4, {
      top: rowY + 'px', opacity: (c.std(P(t, a.fund, a.fund + .16)) * (1 - rOut)).toFixed(3),
      transform: `translate3d(${(1 - rk) * 36 - 216 * nav}px,0,${lz}px) scale(${rs})`,
      boxShadow: `0 ${30 * sh}px ${70 * sh}px rgba(17,22,28,${.2 * sh}),0 ${6 * sh}px ${14 * sh}px rgba(17,22,28,${.08 * sh})`,
      filter: dof > .05 && t > b.in ? blur : 'none',
    });
    el.tint.style.opacity = c.std(P(t, a.jumped + .3, a.jumped + .5)).toFixed(3);
    E.css(el.p449, { opacity: c.std(P(t, a.fund + .17, a.fund + .3)) });
    el.arrow.style.transform = `scaleX(${c.std(P(t, a.jumped + .08, a.jumped + .18))})`;
    el.arrow.style.opacity = t > a.jumped + .07 ? 1 : 0;
    el.p508.style.transform = `translateY(${L(42, 0, c.line(P(t, a.jumped + .16, a.jumped + .4)))}px)`;
    const tr = c.soft(P(t, a.jumped + .27, a.jumped + .47)); E.css(el.rtri, { opacity: tr, transform: `scale(${L(.5, 1, tr)})` });
    if (t < a.fund) el.row4.style.opacity = 0;

    // ── the gain chip: sits in the row, leaves the phone on "thirteen", docks back as the AMD screen's badge ──
    const s0 = a.thirteen - .16, bk = P(t, a.thirteen, a.thirteen + .46), dock = c.heavy(P(t, b.in, b.in + .45));
    const pRow = { x: SC.x + 16 + 582 - 216 * nav, y: rowY + 62, z: lz + 2, s: .46 * L(.78, 1, c.soft(P(t, s0, s0 + .2))), r: 0 };
    const fl = Math.sin((t - a.thirteen) * 1.7) * 6 * c.std(bk);
    const pHero = { x: 446, y: 716 + fl, z: 400, s: 1.22, r: 1 };
    const pDock = { x: SC.x + 452 + 720 * (1 - nav), y: SC.y + 128, z: 2, s: .42, r: 0 };
    const kp = c.glide(bk), kz = c.soft(bk), ks = E.eBack(bk), kr = c.std(bk);
    let x = L(pRow.x, pHero.x, kp), y = L(pRow.y, pHero.y, kp), zz = L(pRow.z, pHero.z, kz), sc = L(pRow.s, pHero.s, ks), rr = L(0, 1, kr);
    x = L(x, pDock.x, dock); y = L(y, pDock.y, dock); zz = L(zz, pDock.z, dock); sc = L(sc, pDock.s, dock); rr = L(rr, 0, dock);
    sc *= 1 - c.std(P(t, b.amd, b.amd + .14));
    const ca = rr * (1 + .02 * Math.sin(t * 1.3));
    E.css(el.chip, {
      opacity: (c.std(P(t, s0, s0 + .1)) * (t < b.amd + .14 ? 1 : 0)).toFixed(3),
      transform: `translate3d(${x - 186}px,${y - 52}px,${zz}px) rotateZ(${-rz * ca}deg) rotateY(${-ry * ca - 2 * Math.sin(t * .9) * rr}deg) rotateX(${-rx * ca}deg) scale(${sc})`,
      filter: `drop-shadow(0 ${L(4, 34, kr * (1 - dock))}px ${L(8, 44, kr * (1 - dock))}px rgba(0,120,80,${L(.10, .22, kr * (1 - dock))}))`,
      display: t < s0 - .05 ? 'none' : 'block',
    });
    const tg = c.word(P(t, a.thirteen + .22, a.thirteen + .36)), tgOut = c.exit(P(t, b.in, b.in + .14));
    E.css(el.ctag, { opacity: tg * (1 - tgOut), filter: `blur(${(1 - tg) * 10}px)` });
    E.css(el.cline, { opacity: 1 - tgOut, transform: `scaleX(${c.std(P(t, a.percent + .03, a.percent + .16))})` });

    // ── the thumb: one tap on the notification, one scroll ──
    const tp = c.land(P(t, a.your - .27, a.your - .02)), press = c.std(P(t, a.your, a.your + .08)) * (1 - c.std(P(t, a.your + .1, a.your + .2)));
    const t1 = c.std(P(t, a.your - .27, a.your - .16)) * (1 - c.exit(P(t, a.your + .16, a.your + .3)));
    const sk = P(t, a.it + .05, a.it + .62);
    const t2 = c.std(P(t, a.it - .07, a.it + .04)) * (1 - c.exit(P(t, a.it + .58, a.it + .72)));
    let tx, ty, ts, ring = -1;
    if (t < a.it - .1) { tx = L(SC.x + 500, SC.x + 360, tp); ty = L(SC.y + 430, SC.y + 158, tp); ts = L(1.2, 1, tp) * (1 - .18 * press); ring = P(t, a.your, a.your + .36) }
    else { tx = SC.x + 440; ty = SC.y + 1250 - 190 * c.scroll(sk); ts = 1 - .14 * c.std(P(t, a.it, a.it + .06)) }
    E.css(el.touch, { opacity: Math.max(t1, t2).toFixed(3), transform: `translate3d(${tx - 46}px,${ty - 46}px,140px) scale(${ts})`, display: (t1 > 0 || t2 > 0) ? 'block' : 'none' });
    E.css(el.ring, { opacity: ring > 0 && ring < 1 ? (.55 * (1 - ring)).toFixed(3) : 0, transform: `scale(${1 + 1.6 * c.soft(Math.max(0, ring))})` });

    const lockK = c.std(P(t, a.your + .1, a.your + .3));
    
    // ── the AMD screen pushes in from the right ──
    E.css(el.detail, { display: t >= b.in ? 'block' : 'none' });
    el.din.style.transform = `translateX(${720 * (1 - nav)}px)`;

    // ── HostSlot: Google's own chip, then the CPU slot AMD fills — the card escapes the phone ──
    const g = b.google, gk = c.land(P(t, g, g + .32)), gs = c.soft(P(t, g, g + .42));
    const lift = c.heavy(P(t, b.but, b.but + .7)), lift2 = c.soft(P(t, b.amd, b.amd + .3));
    const gfl = Math.sin((t - b.but) * 1.3) * 5 * lift;
    E.css(el.gcard, {
      display: t >= g - .02 ? 'block' : 'none', opacity: t < g + .16 ? c.std(P(t, g, g + .16)).toFixed(3) : '',
      transform: `translate3d(${(1 - gk) * 60 - 170 * lift}px,${-30 * lift + gfl}px,${230 * lift + 30 * lift2}px) rotateY(${-15 * lift}deg) rotateX(${-3 * lift}deg) scale(${L(.96, 1, gs)})`,
      boxShadow: `0 ${L(8, 50, lift)}px ${L(24, 90, lift)}px rgba(17,22,28,${L(.08, .22, lift)})`,
    });
    const p0 = c.land(P(t, g + .21, g + .51));
    E.css(el.pkg0wrap, { opacity: c.std(P(t, g + .21, g + .37)), transform: `scale(${L(.9, 1, p0)})`, transformOrigin: '336px 222px', position: 'absolute', left: 0, top: 0 });
    el.pins.forEach(p => p.style.opacity = c.std(P(t, b.makes + .3, b.makes + .45)).toFixed(3));
    FW.cores.forEach((e, j) => { const k = c.std(P(t, b.ai + FW.coreOff[j], b.ai + FW.coreOff[j] + .1)); e.style.background = `rgb(${[42, 53, 66].map((v, i) => Math.round(L(v, [214, 226, 240][i], k))).join(',')})` });
    [[el.pkg1wrap, b.chips, 24], [el.pkg2wrap, b.chips + .11, 48]].forEach(([e, t0, d]) => {
      const k = c.land(P(t, t0, t0 + .3));
      E.css(e, { opacity: (c.std(P(t, t0, t0 + .14)) * (d > 30 ? .7 : .86)).toFixed(3), transform: `translate(${d * k}px,${-d * k}px)`, position: 'absolute', left: 0, top: 0 });
    });
    const ih = c.word(P(t, b.own, b.own + .13)), ihOut = c.exit(P(t, b.but - .07, b.but + .06));
    E.css(el.inhouse, { opacity: ih * (1 - ihOut), filter: `blur(${(1 - ih) * 12}px)`, transform: `translateX(${(1 - c.land(P(t, b.own, b.own + .27))) * 16}px)` });
    const tpu = c.word(P(t, b.chips + .2, b.chips + .33)); E.css(el.tpu, { opacity: tpu, filter: `blur(${(1 - tpu) * 10}px)` });
    el.div.style.transform = `scaleX(${c.std(P(t, b.but, b.but + .12))})`;
    inE(el.hostl, b.but + .08, -14, .25);
    const sl = c.land(P(t, b.but + .16, b.but + .43)); E.css(el.slot, { opacity: c.std(P(t, b.but + .16, b.but + .3)), transform: `scale(${L(.94, 1, sl)})` });
    // the thumb picks the slot
    const u2 = c.std(P(t, b.still, b.still + .13)) * (1 - c.exit(P(t, b.picked + .16, b.picked + .3)));
    const pr2 = c.std(P(t, b.picked, b.picked + .08)) * (1 - c.std(P(t, b.picked + .1, b.picked + .2))), rg2 = P(t, b.picked, b.picked + .38);
    E.css(el.touch2, { display: u2 > 0 ? 'block' : 'none', opacity: u2.toFixed(3), transform: `translateZ(60px) scale(${L(1.25, 1, c.soft(P(t, b.still, b.still + .25))) * (1 - .16 * pr2)})` });
    E.css(el.ring2, { opacity: rg2 > 0 && rg2 < 1 ? (.55 * (1 - rg2)).toFixed(3) : 0, transform: `scale(${1 + 1.6 * c.soft(rg2)})` });
    // AMD's CPU drops into the slot; the gain chip hops onto it on "AMD"
    const ak = c.land(P(t, b.picked + .04, b.picked + .36));
    E.css(el.acard, {
      display: t >= b.picked + .02 ? 'block' : 'none', opacity: t < b.picked + .16 ? c.std(P(t, b.picked + .04, b.picked + .16)).toFixed(3) : '',
      transform: `translate3d(${(1 - ak) * 220}px,${(1 - ak) * -40}px,${L(170, 8, ak) + 34 * lift2}px)`,
    });
    const b2 = c.soft(P(t, b.amd + .05, b.amd + .3));
    E.css(el.badge2, { opacity: c.std(P(t, b.amd + .05, b.amd + .15)), transform: `translateZ(20px) scale(${.42 * L(.6, 1, b2)})` });
    el.linkPath.style.strokeDashoffset = (1 - c.std(P(t, b.amd + .38, b.amd + .52))).toFixed(3);
    el.link.style.opacity = t > b.amd + .37 ? 1 : 0;
    el.floor.style.transform = `translateX(${-60 * lift}px) scaleX(${1 + .1 * lift})`;
  };
})();
