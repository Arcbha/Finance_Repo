// @shot {"props": ["kicker", "head", "accent", "cols", "rowAll", "rowEx", "menu", "note", "rehook"], "anchors": ["in", "row", "hero", "cursor", "unhide", "note", "rehook"]}
// SheetCliff: carousel slide 4 (BODY 2 · explainer, film style "Spreadsheet Film": unhide a column and the answer flips).
// A dark spreadsheet, alive: Dr Reddy's US generics, Jul–Sep: $264 million and −29% (the hero, landing whole). A cursor
// right-clicks the hidden-row marker, "Unhide row", and row 3 opens: without Revlimid the business is up double digits.
// One drug did the damage. Charcoal + cool white + red/green cells: a new world after the navy poster slide.
'use strict';
E.shot('SheetCliff', ctx => {
  const { props: p, at, layer } = ctx;
  const T0 = at.in, N = ctx.next ? ctx.next.at.in : T0 + 6;
  const C = { ground: '#16181B', panel: '#1D2024', grid: '#2C3138', type: '#EEF1F4', typeRGB: '238,241,244', red: '#FF5D5D', green: '#2FD58A', sel: '#4C8DFF' };
  const BAND = 285, sy = y => BAND + y;
  const out = E.bez(.16, 1, .3, 1), snap = E.bez(.34, 1.45, .64, 1), move = E.bez(.65, 0, .35, 1);
  const HEAD = "Fraunces, 'DM Serif Display', serif", HVAR = "font-variation-settings:'opsz' 144, 'SOFT' 100, 'WONK' 0", BODY = "Satoshi, Inter, sans-serif";
  const PX = 72, PY = 440, PW = 936, GUT = 56, CW = [250, 300, 330], TB = 52, HDR = 40, R1 = 56, R2 = 128, R3 = 128;
  const colX = k => PX + GUT + CW.slice(0, k).reduce((a, b) => a + b, 0);
  let els = {};

  const add = (html, css) => { const e = E.el(`<div class="abs" style="${css}">${html}</div>`); layer.appendChild(e); return e };
  const enter = (el, t, t0, dur = .45) => { const k = out(E.P(t, t0, t0 + dur)); E.css(el, { opacity: String(k), transform: `translateX(${(1 - k) * -40}px)`, filter: `blur(${(1 - k) * 8}px)` }) };

  return {
    z: 4,
    win: [T0 - .01, N + .02],
    keys: [[T0, 478, 860, 1], [N, 478, 860, 1]],
    events: [T0, T0 + .3, T0 + .5, at.row, at.hero, at.cursor, at.cursor + .5, at.unhide, at.unhide + .5, at.note, at.rehook],
    build() {
      layer.appendChild(E.el(`<div class="abs" data-asset="charcoal-ground" style="left:0;top:0;width:1080px;height:1920px;z-index:0;background:radial-gradient(ellipse 900px 700px at 540px ${sy(640)}px,#1C1F23,#16181B 60%,#111316)"></div>`));
      els.kick = add(E.esc(p.kicker), `left:72px;top:${sy(150)}px;z-index:6;opacity:0;font:600 30px ${BODY};color:rgba(${C.typeRGB},.75);white-space:nowrap`);
      const H = (txt, top) => add(E.esc(txt).replace(E.esc(p.accent), `<span style="color:${C.red}">${E.esc(p.accent)}</span>`), `left:72px;top:${sy(top)}px;z-index:6;opacity:0;white-space:nowrap;font-family:${HEAD};${HVAR};font-weight:900;font-size:96px;line-height:1;color:${C.type}`);
      els.h1 = H(p.head[0], 206); els.h2 = H(p.head[1], 310);
      // the sheet
      els.panel = add('', `left:${PX}px;top:${sy(PY)}px;width:${PW}px;height:0;z-index:2;opacity:0;background:${C.panel};border:1.5px solid ${C.grid};border-radius:18px;overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.45)`);
      els.panel.dataset.asset = 'spreadsheet';
      const P = els.panel;
      const cell = (html, css) => { const e = E.el(`<div class="abs" style="${css}">${html}</div>`); P.appendChild(e); return e };
      // toolbar: three dots, the formula bar with a blinking caret
      ['#FF5F57', '#FEBC2E', '#28C840'].forEach((c, k) => cell('', `left:${18 + k * 22}px;top:19px;width:13px;height:13px;border-radius:50%;background:${c}`));
      els.fx = cell(`<span style="color:rgba(${C.typeRGB},.45);font-style:italic;margin-right:14px">fx</span><span data-v></span><span data-caret style="display:inline-block;width:2px;height:22px;background:${C.type};vertical-align:middle;margin-left:3px"></span>`,
        `left:110px;right:16px;top:10px;height:32px;border-radius:8px;background:#15171A;border:1px solid ${C.grid};font:600 20px ${BODY};color:${C.type};padding:4px 14px;white-space:nowrap`);
      // column letters + gridlines
      ['A', 'B', 'C'].forEach((L, k) => cell(L, `left:${colX(k) - PX}px;top:${TB}px;width:${CW[k]}px;height:${HDR}px;display:flex;align-items:center;justify-content:center;font:700 18px ${BODY};color:rgba(${C.typeRGB},.4);border-left:1px solid ${C.grid};background:#202328`));
      cell('', `left:0;top:${TB}px;width:${GUT}px;height:${HDR}px;background:#202328`);
      els.rows = [];
      const rowY = [TB + HDR, TB + HDR + R1, TB + HDR + R1 + R2];
      const rowH = [R1, R2, R3];
      ['1', '2', '3'].forEach((n, r) => {
        const rw = cell(`<div style="position:absolute;left:0;top:0;width:${GUT}px;height:100%;display:flex;align-items:center;justify-content:center;font:700 18px ${BODY};color:rgba(${C.typeRGB},.4);background:#202328;border-top:1px solid ${C.grid}">${n}</div>`,
          `left:0;top:${rowY[r]}px;width:${PW}px;height:${rowH[r]}px;border-top:1px solid ${C.grid};overflow:hidden`);
        for (let k = 0; k < 3; k++) rw.appendChild(E.el(`<div style="position:absolute;left:${colX(k) - PX}px;top:0;width:${CW[k]}px;height:100%;border-left:1px solid ${C.grid}"></div>`));
        els.rows.push(rw);
      });
      const txt = (rw, k, html, css) => { const e = E.el(`<div style="position:absolute;left:${colX(k) - PX + 20}px;top:0;width:${CW[k] - 30}px;height:100%;display:flex;align-items:center;white-space:nowrap;${css}">${html}</div>`); rw.appendChild(e); return e };
      txt(els.rows[0], 1, E.esc(p.cols[0]), `font:600 26px ${BODY};color:rgba(${C.typeRGB},.6)`);
      txt(els.rows[0], 2, E.esc(p.cols[1]), `font:600 26px ${BODY};color:rgba(${C.typeRGB},.6)`);
      els.a2 = txt(els.rows[1], 0, E.esc(p.rowAll.label), `font:700 34px ${BODY};color:${C.type};opacity:0`);
      els.b2 = txt(els.rows[1], 1, E.esc(p.rowAll.sales), `font-family:${HEAD};${HVAR};font-weight:800;font-size:46px;color:${C.type};opacity:0`);
      els.c2 = txt(els.rows[1], 2, E.esc(p.rowAll.change), `font-family:${HEAD};${HVAR};font-weight:900;font-size:104px;color:${C.red};opacity:0;transform-origin:0 50%`);
      els.c2.dataset.hero = '1';
      els.a3 = txt(els.rows[2], 0, E.esc(p.rowEx.label), `font:700 30px ${BODY};color:${C.type};opacity:0;white-space:normal;line-height:1.08`);
      els.b3 = txt(els.rows[2], 1, '—', `font:600 30px ${BODY};color:rgba(${C.typeRGB},.4);opacity:0`);
      els.c3 = txt(els.rows[2], 2, `<span style="margin-right:10px">↑</span>${E.esc(p.rowEx.change)}`, `font-family:${HEAD};${HVAR};font-weight:900;font-size:44px;color:${C.green};opacity:0;white-space:normal;line-height:1.02`);
      els.flash3 = E.el(`<div style="position:absolute;left:${GUT}px;top:0;right:0;height:100%;background:rgba(47,213,138,.16);opacity:0"></div>`); els.rows[2].appendChild(els.flash3);
      els.selBox = cell('', `left:${colX(2) - PX}px;top:${rowY[1]}px;width:${CW[2]}px;height:${R2}px;border:3px solid ${C.sel};opacity:0;box-sizing:border-box`);
      els.hiddenMark = cell(`<div style="position:absolute;left:8px;right:8px;top:-4px;height:3px;background:${C.sel}"></div><div style="position:absolute;left:8px;right:8px;top:2px;height:3px;background:${C.sel}"></div>`, `left:0;top:${rowY[2]}px;width:${GUT}px;height:8px;opacity:0`);
      els.menu = cell(`<div style="padding:10px 0">${[p.menu].map((m, k) => `<div data-m="${k}" style="padding:10px 22px;font:600 22px ${BODY};color:${C.type};white-space:nowrap">${E.esc(m)}</div>`).join('')}</div>`,
        `left:${GUT + 14}px;top:${rowY[2] + 6}px;z-index:4;background:#2A2E34;border:1px solid #3A4048;border-radius:12px;box-shadow:0 18px 40px rgba(0,0,0,.5);opacity:0;transform-origin:0 0`);
      els.menuItem = els.menu.querySelector('[data-m="0"]');
      // the cursor (on top of everything)
      els.cursor = add(`<svg width="34" height="44" viewBox="0 0 34 44"><path d="M2 2 L2 36 L11 28 L17 42 L23 39 L17 26 L30 26 Z" fill="#fff" stroke="#111" stroke-width="2.5" stroke-linejoin="round"/></svg><div data-ring style="position:absolute;left:-16px;top:-16px;width:34px;height:34px;border-radius:50%;border:3px solid ${C.sel};opacity:0"></div>`,
        `left:0;top:0;z-index:8;opacity:0`);
      els.note = add(E.esc(p.note), `left:72px;top:${sy(902)}px;width:880px;z-index:6;opacity:0;font:700 40px ${BODY};line-height:1.18;color:rgba(${C.typeRGB},.82);text-wrap:balance`);
      els.re = add(E.esc(p.rehook), `left:72px;top:${sy(1052)}px;z-index:6;opacity:0;font:700 44px ${BODY};color:${C.green};white-space:nowrap`);
      els.rowY = rowY;
    },
    render(t) {
      enter(els.kick, t, T0); enter(els.h1, t, T0 + .15); enter(els.h2, t, T0 + .3);
      // the panel: slides in, then grows when row 3 opens
      const pk = out(E.P(t, T0 + .45, T0 + .95)), open = out(E.P(t, at.unhide, at.unhide + .45));
      E.css(els.panel, { opacity: String(pk), transform: `translateX(${(1 - pk) * -40}px)`, filter: `blur(${(1 - pk) * 8}px)`, height: (TB + HDR + R1 + R2 + R3 * open + 2).toFixed(1) + 'px' });
      els.rows[2].style.height = (R3 * open).toFixed(1) + 'px';
      els.rows[2].style.borderTopWidth = open > .02 ? '1px' : '0';
      [els.a2, els.b2].forEach((e, k) => { const q = out(E.P(t, at.row + k * .25, at.row + k * .25 + .35)); E.css(e, { opacity: String(q) }) });
      const hk = snap(E.P(t, at.hero, at.hero + .4));                     // the hero lands whole, one impact
      E.css(els.c2, { opacity: String(Math.min(1, hk * 1.5)), transform: `scale(${(.82 + .18 * hk).toFixed(4)})`, filter: `blur(${((1 - Math.min(1, hk)) * 6).toFixed(2)}px)` });
      els.selBox.style.opacity = String(t > at.hero && t < at.cursor + .3 ? 1 : 0);
      els.fx.querySelector('[data-v]').textContent = t < at.hero ? '' : t < at.unhide + .3 ? p.rowAll.change : p.rowEx.change;
      els.fx.querySelector('[data-caret]').style.opacity = String(Math.floor(t * 2.2) % 2 ? 0 : 1);
      els.hiddenMark.style.opacity = String(t > at.row && t < at.unhide + .05 ? 1 : 0);
      // the cursor: in from the right, to the hidden-row marker, right-click, to "Unhide row", click
      const panelL = PX, panelT = PY, mk = [panelL + GUT / 2, panelT + els.rowY[2] + 4], item = [panelL + GUT + 110, panelT + els.rowY[2] + 6 + 10 + 22];
      const c0 = [980, 1040], u1 = move(E.P(t, at.cursor, at.cursor + .6)), u2 = move(E.P(t, at.cursor + .95, at.unhide - .1));
      let cx = c0[0] + (mk[0] - c0[0]) * u1, cy = c0[1] + (mk[1] - c0[1]) * u1;
      cx += (item[0] - mk[0]) * u2; cy += (item[1] - mk[1]) * u2;
      if (t > at.unhide + .2) { const u3 = move(E.P(t, at.unhide + .2, at.unhide + 1)); cx += (980 - item[0]) * u3; cy += (1040 - item[1]) * u3 }
      cy += Math.sin(t * 2.4) * 1.2;                                        // a living hand
      E.css(els.cursor, { opacity: String(E.P(t, at.cursor - .1, at.cursor + .1) * (1 - E.P(t, at.unhide + .8, at.unhide + 1.1))), transform: `translate(${cx.toFixed(1)}px, ${(BAND + cy).toFixed(1)}px)` });
      const ring = els.cursor.querySelector('[data-ring]'), clicks = [at.cursor + .7, at.unhide - .05];
      let rv = 0, rs = 1; for (const c of clicks) if (t >= c && t < c + .35) { const q = (t - c) / .35; rv = 1 - q; rs = .6 + q }
      E.css(ring, { opacity: String(rv), transform: `scale(${rs.toFixed(3)})` });
      const mo = out(E.P(t, at.cursor + .72, at.cursor + .95)) * (1 - E.P(t, at.unhide, at.unhide + .15));
      E.css(els.menu, { opacity: String(mo), transform: `scale(${(.92 + .08 * mo).toFixed(3)})` });
      els.menuItem.style.background = t > at.cursor + 1.3 ? 'rgba(76,141,255,.35)' : 'transparent';
      // row 3 fills
      [els.a3, els.b3, els.c3].forEach((e, k) => { E.css(e, { opacity: String(out(E.P(t, at.unhide + .3 + k * .12, at.unhide + .65 + k * .12))) }) });
      els.flash3.style.opacity = String(t > at.unhide + .5 ? .6 * Math.exp(-(t - at.unhide - .5) * 1.6) + .12 : 0);
      enter(els.note, t, at.note); enter(els.re, t, at.rehook);
    },
  };
});
