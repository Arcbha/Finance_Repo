// @shot {"props": ["word", "tag", "kinetic"], "anchors": ["in"]}
// BuildOut — the reel's kinetic beat (T28). One pinned word ("AI", heading size) never moves while the AI build-out
// Google is paying for snaps in beneath it on a 0.4 s metronome, one drawn piece per beat, each on its own colour field:
// TPU chip → server rack → fibre bundle → cooling fan → HBM memory → power pylon → transformer → cooling tower →
// the data-centre hall, which holds for a still read. Snap cuts inside the beat only (props.kinetic); each piece lands
// with one soft overshoot (E.eBack) and its parts stagger in 0.07 s apart. Entry and exit stay smooth (focus pull).
// props: word (the pinned word), tag (small line under it), kinetic: true
// anchors: in (first piece)
'use strict';
E.shot('BuildOut', ctx => {
  const { props: p, at, cam } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4.4;
  const { P, eOut, eBack, eIO, lerp, css, esc } = E, h = E.kh;
  const STEP = 0.4, LIME = 'var(--accent)', HI = 'var(--accentHi)';
  const g = (inner, extra = '') => `<g class="st" ${extra}>${inner}</g>`;
  const steel = (id, a, b) => `<linearGradient id="${ctx.uid}${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
  const U = ctx.uid;
  const PIECES = [
    { id: 'tpu-chip', field: [8, 44, 54], svg: `<defs>${steel('die', '#e9eef2', '#7d8a95')}</defs>
      ${g(`<rect x="120" y="120" width="360" height="360" rx="26" fill="#10161a" stroke="#3a454d" stroke-width="4"/>`)}
      ${g([0, 1, 2, 3].map(sd => Array.from({ length: 11 }, (_, k) => { const o = 146 + k * 28; return sd === 0 ? `<rect x="${o}" y="78" width="12" height="40" rx="3" fill="#d9b45a"/>` : sd === 1 ? `<rect x="${o}" y="482" width="12" height="40" rx="3" fill="#d9b45a"/>` : sd === 2 ? `<rect x="78" y="${o}" width="40" height="12" rx="3" fill="#d9b45a"/>` : `<rect x="482" y="${o}" width="40" height="12" rx="3" fill="#d9b45a"/>` }).join('')).join(''))}
      ${g(`<rect x="196" y="196" width="208" height="208" rx="12" fill="url(#${U}die)"/><path d="M196 300 H150 M404 300 H450 M300 196 V150 M300 404 V450" style="stroke:${LIME}" stroke-width="5" stroke-linecap="round"/>`)}
      ${g(`<rect x="196" y="196" width="208" height="208" rx="12" fill="none" style="stroke:${HI}" stroke-width="3" opacity=".8"/>`)}` },
    { id: 'server-rack', field: [6, 22, 52], svg: `
      ${g(`<rect x="170" y="36" width="260" height="528" rx="14" fill="#11161b" stroke="#4b5560" stroke-width="5"/>`)}
      ${g(Array.from({ length: 11 }, (_, i) => `<rect x="188" y="${58 + i * 45}" width="224" height="36" rx="4" fill="#232a31" stroke="#39424b" stroke-width="2"/>`).join(''))}
      ${g(Array.from({ length: 33 }, (_, j) => { const i = Math.floor(j / 3), k = j % 3; return `<circle class="led" cx="${352 + k * 18}" cy="${76 + i * 45}" r="5" style="fill:${k === 1 ? '#5ad0ff' : LIME}"/>` }).join('') + Array.from({ length: 11 }, (_, i) => `<rect x="204" y="${70 + i * 45}" width="110" height="12" rx="2" fill="#0b0e11"/>`).join(''))}` },
    { id: 'fibre-bundle', field: [24, 10, 50], svg: `
      ${g(Array.from({ length: 16 }, (_, i) => { const y0 = 520 - i * 6, y1 = 90 + i * 26, c = ['#5ad0ff', '#b48cff', '#c8ff3c', '#ff9a5a'][i % 4]; return `<path class="fib" d="M60 ${y0} C260 ${y0} 300 ${y1} 540 ${y1}" fill="none" stroke="${c}" stroke-width="5" stroke-linecap="round" opacity=".95" style="filter:drop-shadow(0 0 6px ${c})"/>` }).join(''))}
      ${g(`<rect x="30" y="440" width="70" height="110" rx="10" fill="#2a3138" stroke="#5c6670" stroke-width="4"/><rect x="44" y="458" width="42" height="74" rx="4" fill="#0b0e11"/>`)}` },
    { id: 'cooling-fan', field: [4, 30, 40], svg: `
      ${g(`<rect x="70" y="70" width="460" height="460" rx="40" fill="#151b20" stroke="#56606b" stroke-width="8"/><circle cx="300" cy="300" r="210" fill="#0a0d10" stroke="#39424b" stroke-width="6"/>`)}
      ${g(`<g class="rot">${Array.from({ length: 7 }, (_, k) => `<path d="M300 300 C330 230 380 150 300 96 C268 150 270 230 300 300 Z" fill="#8b96a1" transform="rotate(${k * 360 / 7} 300 300)"/>`).join('')}</g>`)}
      ${g(`<circle cx="300" cy="300" r="44" fill="#c9d2da"/><circle cx="300" cy="300" r="16" style="fill:${LIME}"/>`)}` },
    { id: 'hbm-memory', field: [10, 38, 22], svg: `
      ${g(`<rect x="50" y="200" width="500" height="180" rx="10" fill="#0e5a3c" stroke="#1f7a55" stroke-width="4"/><rect x="286" y="356" width="28" height="26" fill="#0b0e11"/>`)}
      ${g(Array.from({ length: 8 }, (_, k) => `<rect x="${72 + k * 58}" y="222" width="46" height="104" rx="4" fill="#111417" stroke="#2f363d" stroke-width="2"/>`).join(''))}
      ${g(Array.from({ length: 30 }, (_, k) => k === 15 ? '' : `<rect x="${62 + k * 16}" y="340" width="10" height="34" rx="2" fill="#e2bd62"/>`).join(''))}` },
    { id: 'power-pylon', field: [44, 24, 6], svg: `
      ${g(`<path d="M300 40 L196 566 M300 40 L404 566" stroke="#d6dde3" stroke-width="7" fill="none"/>`)}
      ${g(`<path d="M150 150 H450 M180 240 H420 M232 330 L368 330 M246 150 L354 240 L246 240 L354 330 M354 150 L246 240 M354 240 L246 330 M232 330 L380 470 M368 330 L220 470 M220 470 H380 M220 470 L392 566 M380 470 L208 566" stroke="#d6dde3" stroke-width="4" fill="none"/>`)}
      ${g(`<path d="M150 170 C60 220 20 230 -40 236 M450 170 C540 220 580 230 640 236 M180 260 C90 300 40 310 -40 316 M420 260 C510 300 560 310 640 316" stroke="#ffc46b" stroke-width="3" fill="none" style="filter:drop-shadow(0 0 6px #ffc46b)"/><circle cx="150" cy="162" r="9" fill="#ffc46b"/><circle cx="450" cy="162" r="9" fill="#ffc46b"/><circle cx="180" cy="252" r="9" fill="#ffc46b"/><circle cx="420" cy="252" r="9" fill="#ffc46b"/>`)}` },
    { id: 'transformer', field: [36, 8, 12], svg: `<defs>${steel('tank', '#9aa4ae', '#3d454e')}</defs>
      ${g(`<rect x="150" y="270" width="300" height="250" rx="10" fill="url(#${U}tank)"/><rect x="130" y="520" width="340" height="30" rx="6" fill="#2b3138"/>`)}
      ${g(Array.from({ length: 7 }, (_, k) => `<rect x="${92 + k * 8}" y="300" width="5" height="200" fill="#6b747e"/><rect x="${456 + k * 8}" y="300" width="5" height="200" fill="#6b747e"/>`).join(''))}
      ${g([220, 300, 380].map(x => Array.from({ length: 7 }, (_, k) => `<ellipse cx="${x}" cy="${256 - k * 20}" rx="${22 - (k % 2) * 6}" ry="7" fill="#c9a77a" stroke="#7a5f3c" stroke-width="2"/>`).join('') + `<path d="M${x} 116 V60" stroke="#ffc46b" stroke-width="4" style="filter:drop-shadow(0 0 6px #ffc46b)"/>`).join(''))}` },
    { id: 'cooling-tower', field: [20, 26, 34], svg: `<defs>${steel('conc', '#c7cdd2', '#59616a')}</defs>
      ${g(`<path d="M170 566 C232 400 236 300 206 176 L394 176 C364 300 368 400 430 566 Z" fill="url(#${U}conc)"/><path d="M206 176 L394 176" stroke="#e7ebee" stroke-width="5"/>`)}
      ${g(Array.from({ length: 6 }, (_, k) => `<circle class="stm" cx="${250 + k * 22}" cy="${140 - (k % 3) * 22}" r="${44 + (k % 3) * 12}" fill="rgba(235,240,245,.55)" style="filter:blur(10px)"/>`).join(''))}
      ${g(`<rect x="40" y="560" width="520" height="8" rx="4" fill="#3b434b"/>`)}` },
    { id: 'data-centre', field: [12, 18, 30], svg: `
      ${g(`<path d="M110 236 L570 262 L570 360 L110 342 Z" fill="#141a20" stroke="#39424b" stroke-width="3"/><path d="M110 236 L570 262 L586 244 L136 220 Z" fill="#232a31"/>` + Array.from({ length: 16 }, (_, k) => `<rect class="win" x="${128 + k * 27}" y="${276 + k * 1.5}" width="10" height="34" rx="2" style="fill:#5ad0ff"/>`).join(''))}
      ${g(`<path d="M20 318 L580 352 L580 520 L20 490 Z" fill="#1d242b" stroke="#4b5560" stroke-width="3"/><path d="M20 318 L580 352 L600 330 L52 298 Z" fill="#2c343c"/>`)}
      ${g(Array.from({ length: 60 }, (_, k) => { const c = k % 20, r = Math.floor(k / 20), x = 40 + c * 27, y = 362 + r * 42 + c * 1.8; return `<rect class="win" x="${x}" y="${y}" width="12" height="28" rx="2" style="fill:${r === 1 ? '#5ad0ff' : LIME}"/>` }).join(''))}
      ${g(Array.from({ length: 9 }, (_, k) => `<ellipse cx="${90 + k * 56}" cy="${312 + k * 3.4}" rx="21" ry="8" fill="#0b0e11" stroke="#9aa4ae" stroke-width="3"/>`).join('') + `<path d="M-20 548 L620 584" stroke="rgba(var(--accentRGB),.45)" stroke-width="14" style="filter:blur(8px)"/>` + [60, 300, 540].map(x => `<path d="M${x} 560 V500" stroke="#7d8792" stroke-width="4"/><circle cx="${x}" cy="498" r="7" fill="#ffd27a" style="filter:drop-shadow(0 0 10px #ffc46b)"/>`).join(''))}` },
  ];
  const snaps = PIECES.map((_, k) => T + k * STEP), LAST = snaps[snaps.length - 1];
  let field, word, tag, els = [];
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.0]],
    events: [...snaps, ...snaps.map(s => s + 0.14), LAST + 0.6].filter(x => x >= T && x < N),
    build() {
      field = E.el(`<div class="abs" style="left:-220px;top:-260px;width:1520px;height:2440px"></div>`);
      cam.append(field);
      PIECES.forEach(pc => {
        const el = E.el(`<div class="abs" data-asset="${pc.id}" style="left:178px;top:548px;width:600px;height:600px;transform-origin:50% 50%;opacity:0">
          <svg width="600" height="600" viewBox="0 0 600 600" style="overflow:visible;filter:drop-shadow(0 24px 40px rgba(0,0,0,.65))">${pc.svg}</svg></div>`);
        el._st = [...el.querySelectorAll('.st')]; el._st.forEach(s => { s.style.transformBox = 'fill-box'; s.style.transformOrigin = '50% 50%' });
        el._led = [...el.querySelectorAll('.led,.win')]; el._rot = el.querySelector('.rot'); el._stm = [...el.querySelectorAll('.stm')]; el._fib = [...el.querySelectorAll('.fib')];
        cam.append(el); els.push(el);
      });
      // the pinned word (never moves) and its small tag
      word = E.el(`<div class="abs" style="left:110px;top:316px;width:736px;text-align:center;font-weight:650;font-size:${E.TY.head}px;line-height:1;letter-spacing:.04em;color:#ffffff;text-shadow:0 0 28px rgba(var(--accentRGB),.75),0 4px 18px rgba(0,0,0,.8)">${esc(p.word)}</div>`);
      tag = E.el(`<div class="abs" style="left:110px;top:420px;width:736px;text-align:center;font-weight:600;font-size:${E.TY.tag}px;letter-spacing:.3em;color:var(--accentHi)">${esc(p.tag || '')}</div>`);
      cam.append(word, tag);
    },
    render(t) {
      const en = eOut(P(t, T, T + 0.25)), ex = P(t, N, N + 0.45);
      css(ctx.layer, { opacity: en * (1 - ex), filter: `blur(${(1 - en) * 12 + ex * 16}px)` });
      let cur = -1; snaps.forEach((s, k) => { if (t >= s) cur = k });
      if (cur < 0) cur = 0;
      const pc = PIECES[cur], [r, gg, b] = pc.field, still = cur === PIECES.length - 1;
      // the colour field snaps with the piece: a deep tone with a lamp from above (never flat)
      field.style.background = `radial-gradient(60% 34% at 50% 44%,rgba(${r * 4},${gg * 4},${b * 4},.95),rgba(${r},${gg},${b},.96) 62%,rgba(2,3,5,.97) 100%)`;
      els.forEach((el, k) => {
        if (k !== cur) { el.style.opacity = 0; return }
        const s0 = snaps[k], e = eBack(P(t, s0, s0 + 0.22));
        // a small push while it holds (the still read only breathes)
        const push = still ? 1 + .012 * eIO(P(t, s0 + .3, N)) : 1 + .04 * P(t, s0, s0 + STEP);
        css(el, { opacity: 1, transform: `scale(${1.14 * lerp(.82, 1, e) * push})` });
        el._st.forEach((st, j) => {
          const u = P(t, s0 + j * 0.07, s0 + j * 0.07 + 0.2), ee = eBack(u);
          css(st, { opacity: u > 0 ? Math.min(1, u * 2.5) : 0, transform: `scale(${lerp(.7, 1, ee)})` });
        });
        el._led.forEach((l, j) => { l.style.opacity = String(h(j * 7 + Math.floor(t * (still ? 3 : 9))) > .3 ? 1 : .25) });
        if (el._rot) el._rot.setAttribute('transform', `rotate(${(t - s0) * 540} 300 300)`);
        el._stm.forEach((m, j) => m.setAttribute('transform', `translate(${Math.sin(t * 1.3 + j) * 8} ${-((t - s0) * 30 + j * 4) % 40})`));
        el._fib.forEach((f, j) => { if (!f._L) { f._L = f.getTotalLength() || 700; f.style.strokeDasharray = `${f._L} ${f._L}` } f.style.strokeDashoffset = String(f._L * (1 - eOut(P(t, s0 + j * 0.012, s0 + 0.24 + j * 0.012)))) });
      });
      // the pinned word lands once with the first piece, then never moves
      // … and leaves before the exit dissolve, so it never ghosts over the next shot's G (critic v4-1)
      const w = eOut(P(t, T, T + 0.25)) * (1 - P(t, N - 0.3, N));
      css(word, { opacity: w, filter: `blur(${(1 - w) * 8}px)` });
      css(tag, { opacity: eOut(P(t, T + 0.1, T + 0.35)) * (1 - P(t, N - 0.3, N)) });
    },
  };
});
