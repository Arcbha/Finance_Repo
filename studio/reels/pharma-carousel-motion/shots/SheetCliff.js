// @shot {"props": ["kicker", "head", "accent", "cols", "rowAll", "rowEx", "menu", "note", "rehook"], "anchors": ["in", "row", "hero", "cursor", "unhide", "note", "rehook"]}
// SheetCliff v2: carousel slide 4 (BODY 2 · explainer, film style "Spreadsheet Film": unhide a row and the answer flips).
// v2 (editor 2026-11-18: flat layouts, too many sizes, unclear English): the sheet is a lit screen tilted in 3D in a dark room —
// a warm desk lamp from the left, the screen's green glow spilling onto the desk, out-of-focus lights drifting behind. Dr Reddy's
// US generics: $264 million and −29% (the hero, lands whole). A cursor right-clicks the hidden-row marker, "Unhide row": without
// Revlimid the business grew by double digits. The note says in full sentences what was capped (the quantity) and until when.
// House type ladder only: tag 28 · body 44 · heading 96 · one hero 120.
'use strict';
E.shot('SheetCliff', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 6;
  const C = { panel: '#1D2024', grid: '#2C3138', type: '#EEF1F4', typeRGB: '238,241,244', red: '#FF5D5D', green: '#2FD58A', sel: '#4C8DFF' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), snap = E.bez(.34, 1.45, .64, 1), move = E.bez(.65, 0, .35, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  const PX = 72, PY = 440, PW = 936, GUT = 60, CW = [226, 290, 360], TB = 54, HDR = 44, R1 = 56, R2 = 140, R3 = 128;
  const colX = k => GUT + CW.slice(0, k).reduce((a, b) => a + b, 0);
  let els = {};

  const add = (html, css) => { const e = E.el(`<div class="abs" style="${css}">${html}</div>`); layer.appendChild(e); return e };
  const enter = (el, t, t0, dur = .45) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 8}px)` }) };

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .3, T0 + .5, at.row, at.hero, at.cursor, at.cursor + .5, at.unhide, at.unhide + .5, at.note, at.rehook],
    build() {
      // the room: dark, a warm lamp from the upper left, out-of-focus lights behind (drawn once, drifted in render)
      layer.appendChild(E.el(`<div class="abs" data-asset="dark-room" style="left:0;top:0;width:1080px;height:1920px;z-index:0;
        background:radial-gradient(ellipse 820px 700px at 180px ${sy(260)}px,rgba(255,176,96,.42),transparent 72%),
        radial-gradient(ellipse 900px 520px at 560px ${sy(980)}px,rgba(47,213,138,.20),transparent 70%),
        linear-gradient(180deg,#2A2C31,#1C1E22 40%,#121417 70%,#0C0D10)"></div>`));
      const bc = document.createElement('canvas'); bc.width = 1080; bc.height = 1350; const bx = bc.getContext('2d'), rnd = E.rng(2026);
      bx.filter = 'blur(14px)';
      for (let i = 0; i < 46; i++) { const r = 20 + rnd() * 70, warm = rnd() < .55; bx.fillStyle = warm ? `rgba(255,${150 + rnd() * 60 | 0},80,${(.18 + rnd() * .26).toFixed(2)})` : `rgba(80,${200 + rnd() * 40 | 0},150,${(.14 + rnd() * .22).toFixed(2)})`; bx.beginPath(); bx.arc(rnd() * 1080, 120 + rnd() * 1100, r, 0, Math.PI * 2); bx.fill() }
      els.bokeh = E.el(`<div class="abs" data-asset="room-bokeh" style="left:-30px;top:${BAND}px;width:1140px;height:1350px;z-index:0;background:url(${bc.toDataURL()}) center/1140px 1350px no-repeat"></div>`);
      layer.appendChild(els.bokeh);
      els.kick = add(E.esc(p.kicker), `left:72px;top:${sy(150)}px;z-index:6;opacity:0;font:600 28px ${BODY};color:rgba(${C.typeRGB},.78);white-space:nowrap`);
      const H = (txt, top) => add(E.esc(txt).replace(E.esc(p.accent), `<span style="color:${C.red}">${E.esc(p.accent)}</span>`), `left:72px;top:${sy(top)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:96px;line-height:1;color:${C.type}`);
      els.h1 = H(p.head[0], 204); els.h2 = H(p.head[1], 306);
      // the screen: a tilted panel in perspective, its glow on the desk
      els.stage = add('', `left:0;top:${BAND}px;width:1080px;height:1350px;z-index:2;perspective:1500px;perspective-origin:540px 640px`);
      els.glow = add('', `left:110px;top:${sy(880)}px;width:860px;height:120px;z-index:1;border-radius:50%;background:radial-gradient(closest-side,rgba(47,213,138,.32),rgba(47,213,138,0));filter:blur(8px)`);
      const P = E.el(`<div data-asset="spreadsheet" style="position:absolute;left:${PX}px;top:${PY}px;width:${PW}px;height:0;opacity:0;background:${C.panel};border:1.5px solid #3A4048;border-radius:18px;overflow:hidden;
        box-shadow:0 40px 80px rgba(0,0,0,.6), 0 0 60px rgba(47,213,138,.12);transform-origin:50% 50%"></div>`);
      els.stage.appendChild(P); els.panel = P;
      const cell = (html, css) => { const e = E.el(`<div class="abs" style="${css}">${html}</div>`); P.appendChild(e); return e };
      ['#FF5F57', '#FEBC2E', '#28C840'].forEach((c, k) => cell('', `left:${20 + k * 24}px;top:20px;width:14px;height:14px;border-radius:50%;background:${c}`));
      els.fx = cell(`<span data-ui style="color:rgba(${C.typeRGB},.45);font-style:italic;margin-right:14px">fx</span><span data-v></span><span data-caret style="display:inline-block;width:2px;height:26px;background:${C.type};vertical-align:middle;margin-left:3px"></span>`,
        `left:116px;right:16px;top:7px;height:40px;border-radius:8px;background:#15171A;border:1px solid ${C.grid};font:600 28px ${BODY};line-height:40px;color:${C.type};padding:0 14px;white-space:nowrap;overflow:hidden`);
      els.fx.dataset.ui = '1';                                              // the formula bar is interface, not copy
      ['A', 'B', 'C'].forEach((L, k) => cell(`<span data-ui>${L}</span>`, `left:${colX(k)}px;top:${TB}px;width:${CW[k]}px;height:${HDR}px;display:flex;align-items:center;justify-content:center;font:700 28px ${BODY};color:rgba(${C.typeRGB},.4);border-left:1px solid ${C.grid};background:#202328`));
      cell('', `left:0;top:${TB}px;width:${GUT}px;height:${HDR}px;background:#202328`);
      els.rows = [];
      const rowY = [TB + HDR, TB + HDR + R1, TB + HDR + R1 + R2], rowH = [R1, R2, R3];
      ['1', '2', '3'].forEach((n, r) => {
        const rw = cell(`<div style="position:absolute;left:0;top:0;width:${GUT}px;height:100%;display:flex;align-items:center;justify-content:center;font:700 28px ${BODY};color:rgba(${C.typeRGB},.4);background:#202328;border-top:1px solid ${C.grid}" data-ui>${n}</div>`,
          `left:0;top:${rowY[r]}px;width:${PW}px;height:${rowH[r]}px;border-top:1px solid ${C.grid};overflow:hidden`);
        for (let k = 0; k < 3; k++) rw.appendChild(E.el(`<div style="position:absolute;left:${colX(k)}px;top:0;width:${CW[k]}px;height:100%;border-left:1px solid ${C.grid}"></div>`));
        els.rows.push(rw);
      });
      const txt = (rw, k, html, css) => { const e = E.el(`<div style="position:absolute;left:${colX(k) + 20}px;top:0;width:${CW[k] - 30}px;height:100%;display:flex;align-items:center;${css}">${html}</div>`); rw.appendChild(e); return e };
      txt(els.rows[0], 1, E.esc(p.cols[0]), `font:600 28px ${BODY};color:rgba(${C.typeRGB},.62);white-space:nowrap`);
      txt(els.rows[0], 2, E.esc(p.cols[1]), `font:600 28px ${BODY};color:rgba(${C.typeRGB},.62);white-space:nowrap`);
      els.a2 = txt(els.rows[1], 0, E.esc(p.rowAll.label), `font:700 44px ${BODY};line-height:1.05;color:${C.type};opacity:0`);
      els.b2 = txt(els.rows[1], 1, E.esc(p.rowAll.sales), `font-family:${HEAD};${HVAR};font-weight:800;font-size:44px;line-height:1.05;color:${C.type};opacity:0`);
      els.c2 = txt(els.rows[1], 2, E.esc(p.rowAll.change), `font-family:${HEAD};${HVAR};font-weight:900;font-size:120px;color:${C.red};opacity:0;transform-origin:0 50%;white-space:nowrap`);
      els.c2.dataset.hero = '1';
      els.a3 = txt(els.rows[2], 0, E.esc(p.rowEx.label), `font:700 44px ${BODY};line-height:1.05;color:${C.type};opacity:0`);
      els.b3 = txt(els.rows[2], 1, '—', `font:600 44px ${BODY};color:rgba(${C.typeRGB},.4);opacity:0`);
      els.c3 = txt(els.rows[2], 2, E.esc(p.rowEx.change), `font-family:${HEAD};${HVAR};font-weight:900;font-size:44px;color:${C.green};opacity:0;line-height:1.05`);
      els.flash3 = E.el(`<div style="position:absolute;left:${GUT}px;top:0;right:0;height:100%;background:rgba(47,213,138,.16);opacity:0"></div>`); els.rows[2].appendChild(els.flash3);
      els.selBox = cell('', `left:${colX(2)}px;top:${rowY[1]}px;width:${CW[2]}px;height:${R2}px;border:3px solid ${C.sel};opacity:0;box-sizing:border-box`);
      els.hiddenMark = cell(`<div style="position:absolute;left:8px;right:8px;top:-4px;height:3px;background:${C.sel}"></div><div style="position:absolute;left:8px;right:8px;top:2px;height:3px;background:${C.sel}"></div>`, `left:0;top:${rowY[2]}px;width:${GUT}px;height:8px;opacity:0`);
      els.menu = cell(`<div data-m style="padding:12px 24px;font:600 28px ${BODY};color:${C.type};white-space:nowrap">${E.esc(p.menu)}</div>`,
        `left:${GUT + 14}px;top:${rowY[2] + 6}px;z-index:4;background:#2A2E34;border:1px solid #3A4048;border-radius:12px;box-shadow:0 18px 40px rgba(0,0,0,.5);opacity:0;transform-origin:0 0`);
      els.menuItem = els.menu.querySelector('[data-m]');
      els.cursor = E.el(`<div class="abs" style="left:0;top:0;z-index:8;opacity:0"><svg width="34" height="44" viewBox="0 0 34 44"><path d="M2 2 L2 36 L11 28 L17 42 L23 39 L17 26 L30 26 Z" fill="#fff" stroke="#111" stroke-width="2.5" stroke-linejoin="round"/></svg><div data-ring style="position:absolute;left:-16px;top:-16px;width:34px;height:34px;border-radius:50%;border:3px solid ${C.sel};opacity:0"></div></div>`);
      P.appendChild(els.cursor);
      els.note = add(E.esc(p.note), `left:72px;top:${sy(888)}px;width:900px;z-index:6;opacity:0;font:700 44px ${BODY};line-height:1.16;color:rgba(${C.typeRGB},.86);text-wrap:pretty`);
      els.re = add(E.esc(p.rehook), `left:72px;top:${sy(1112)}px;z-index:6;opacity:0;font:700 44px ${BODY};color:${C.green};white-space:nowrap`);
      els.rowY = rowY;
    },
    render(t) {
      E.css(els.bokeh, { transform: `translate(${(Math.sin(t * .3) * 12).toFixed(1)}px, ${(Math.cos(t * .23) * 8).toFixed(1)}px)` });
      enter(els.kick, t, T0); enter(els.h1, t, T0 + .15); enter(els.h2, t, T0 + .3);
      const pk = out(E.P(t, T0 + .45, T0 + 1.0)), open = out(E.P(t, at.unhide, at.unhide + .45)), drift = E.P(t, T0, N + 2);
      E.css(els.panel, { opacity: String(pk), height: (TB + HDR + R1 + R2 + R3 * open + 2).toFixed(1) + 'px',
        transform: `rotateY(${(-11 + 5 * drift - (1 - pk) * 8).toFixed(2)}deg) rotateX(${(7 - 2 * drift).toFixed(2)}deg) translateZ(${((1 - pk) * -120).toFixed(1)}px)` });
      els.glow.style.opacity = String(pk * (.8 + .2 * open));
      els.rows[2].style.height = (R3 * open).toFixed(1) + 'px';
      els.rows[2].style.borderTopWidth = open > .02 ? '1px' : '0';
      [els.a2, els.b2].forEach((e, k) => E.css(e, { opacity: String(out(E.P(t, at.row + k * .25, at.row + k * .25 + .35))) }));
      const hk = snap(E.P(t, at.hero, at.hero + .4));
      E.css(els.c2, { opacity: String(Math.min(1, hk * 1.5)), transform: `scale(${(.82 + .18 * hk).toFixed(4)})`, filter: `blur(${((1 - Math.min(1, hk)) * 6).toFixed(2)}px)` });
      els.selBox.style.opacity = String(t > at.hero && t < at.cursor + .3 ? 1 : 0);
      els.fx.querySelector('[data-v]').textContent = t < at.hero ? '' : t < at.unhide + .3 ? p.rowAll.change : p.rowEx.change;
      els.fx.querySelector('[data-caret]').style.opacity = String(Math.floor(t * 2.2) % 2 ? 0 : 1);
      els.hiddenMark.style.opacity = String(t > at.row && t < at.unhide + .05 ? 1 : 0);
      // the cursor (panel coordinates): in from the right, to the hidden-row marker, right-click, "Unhide row", click, away
      const mk = [GUT / 2, els.rowY[2] + 4], item = [GUT + 120, els.rowY[2] + 6 + 32], c0 = [PW - 40, els.rowY[2] + 160];
      const u1 = move(E.P(t, at.cursor, at.cursor + .6)), u2 = move(E.P(t, at.cursor + .95, at.unhide - .1));
      let cx = c0[0] + (mk[0] - c0[0]) * u1, cy = c0[1] + (mk[1] - c0[1]) * u1;
      cx += (item[0] - mk[0]) * u2; cy += (item[1] - mk[1]) * u2;
      if (t > at.unhide + .2) { const u3 = move(E.P(t, at.unhide + .2, at.unhide + 1)); cx += (c0[0] - item[0]) * u3; cy += (c0[1] - item[1]) * u3 }
      cy += Math.sin(t * 2.4) * 1.2;
      E.css(els.cursor, { opacity: String(E.P(t, at.cursor - .1, at.cursor + .1) * (1 - E.P(t, at.unhide + .8, at.unhide + 1.1))), transform: `translate(${cx.toFixed(1)}px, ${cy.toFixed(1)}px)` });
      const ring = els.cursor.querySelector('[data-ring]'), clicks = [at.cursor + .7, at.unhide - .05];
      let rv = 0, rs = 1; for (const c of clicks) if (t >= c && t < c + .35) { const q = (t - c) / .35; rv = 1 - q; rs = .6 + q }
      E.css(ring, { opacity: String(rv), transform: `scale(${rs.toFixed(3)})` });
      const mo = out(E.P(t, at.cursor + .72, at.cursor + .95)) * (1 - E.P(t, at.unhide, at.unhide + .15));
      E.css(els.menu, { opacity: String(mo), transform: `scale(${(.92 + .08 * mo).toFixed(3)})` });
      els.menuItem.style.background = t > at.cursor + 1.3 ? 'rgba(76,141,255,.35)' : 'transparent';
      [els.a3, els.b3, els.c3].forEach((e, k) => E.css(e, { opacity: String(out(E.P(t, at.unhide + .3 + k * .12, at.unhide + .65 + k * .12))) }));
      els.flash3.style.opacity = String(t > at.unhide + .5 ? .6 * Math.exp(-(t - at.unhide - .5) * 1.6) + .12 : 0);
      enter(els.note, t, at.note); enter(els.re, t, at.rehook);
    },
  };
});
