// us-stocks-3-risks — reel kit: the ₹ coin (repeatable asset), the keynote ground (black stage ↔ white cyc,
// shutter-flipped on every shot change), and the coin-slot subtitle. Loaded first (file name sorts first).
'use strict';
(() => {
  const K = E.K = {};
  const { P, eOut, eIO, lerp, css } = E;
  K.HERO = 158; K.HEAD = 80; K.SUB = 44; K.TAG = 26;            // the type ladder (T29): hero · heading · subtitle · tag
  K.hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };

  // ---- glyphs as strokes (never text: the coin's mark is drawing, not a type size)
  K.RUPEE = 'M-32 -44H32 M-32 -22H32 M-10 -44C26 -44 26 2 -10 2H-26L22 46';
  K.DOLLAR = 'M26 -24C20 -38 -26 -40 -26 -16C-26 6 26 -2 26 22C26 44 -20 44 -28 28 M0 -52V52';
  const BITE_ANG = [-40, 200, 95].map(a => a * Math.PI / 180);   // RUPEE (upper right) · EXIT (left) · TAX (bottom)
  K.biteXY = (j, r = 100) => [r * Math.cos(BITE_ANG[j]), r * Math.sin(BITE_ANG[j])];

  // ---- the ₹ coin: same data-asset every return; state = glyph, flip, bites, outlines
  K.coin = (uid, d, asset = 'rupee-coin') => {
    const id = uid + 'coin';
    const el = E.el(`<div data-asset="${asset}" class="abs" style="left:0;top:0;width:${d}px;height:${d}px;will-change:transform">
      <svg viewBox="-150 -150 300 300" width="${d * 1.5}" height="${d * 1.5}" style="position:absolute;left:${-d * .25}px;top:${-d * .25}px;overflow:visible">
        <defs>
          <radialGradient id="${id}g" cx="36%" cy="30%" r="80%"><stop offset="0" stop-color="#fff4c8"/><stop offset=".32" stop-color="#f4cd55"/><stop offset=".72" stop-color="#c7922a"/><stop offset="1" stop-color="#7d5010"/></radialGradient>
          <mask id="${id}m" maskUnits="userSpaceOnUse" x="-150" y="-150" width="300" height="300"><rect x="-150" y="-150" width="300" height="300" fill="#000"/><circle r="100" fill="#fff"/>
            ${[0, 1, 2].map(j => `<circle class="bm${j}" cx="${K.biteXY(j)[0]}" cy="${K.biteXY(j)[1]}" r="0" fill="#000"/>`).join('')}</mask>
        </defs>
        <g class="face"><g mask="url(#${id}m)">
          <circle r="100" fill="url(#${id}g)"/>
          <circle r="88" fill="none" stroke="rgba(110,66,8,.42)" stroke-width="3"/>
          <circle r="97" fill="none" stroke="#ffeeb0" stroke-width="2.5" opacity=".7"/>
          <g class="gr"><path d="${K.RUPEE}" transform="translate(2,3)" fill="none" stroke="#ffe7a0" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" opacity=".7"/><path d="${K.RUPEE}" fill="none" stroke="#6b4308" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/></g>
          <g class="gd" opacity="0"><path d="${K.DOLLAR}" transform="translate(2,3)" fill="none" stroke="#ffe7a0" stroke-width="12" stroke-linecap="round" opacity=".7"/><path d="${K.DOLLAR}" fill="none" stroke="#6b4308" stroke-width="12" stroke-linecap="round"/></g>
          <ellipse class="sh" cx="-30" cy="-46" rx="46" ry="20" fill="#fff" opacity=".28" transform="rotate(-28)"/>
        </g></g>
        ${[0, 1, 2].map(j => `<circle class="ol${j}" cx="${K.biteXY(j)[0]}" cy="${K.biteXY(j)[1]}" r="34" fill="none" stroke="#fff" stroke-width="4" stroke-dasharray="7 9" stroke-linecap="round" opacity="0"/>`).join('')}
      </svg></div>`);
    const q = s => el.querySelector(s), bm = [0, 1, 2].map(j => q('.bm' + j)), ol = [0, 1, 2].map(j => q('.ol' + j));
    const face = q('.face'), gr = q('.gr'), gd = q('.gd');
    return {
      el, d,
      // s: {x, y, scale, rot, flip (0..1, glyph swaps at .5 — from glyph a to b), from:'R'|'D', to:'R'|'D', bites:[0..1]×3,
      //     ol:[{k: approach 0..1, o: opacity, pulse}], olCol, shadow}
      set(s) {
        const sc = s.scale ?? 1, f = s.flip ?? 0, g = f < .5 ? (s.from || 'R') : (s.to || s.from || 'R');
        css(el, { transform: `translate(${s.x - d / 2}px,${s.y - d / 2}px) rotate(${s.rot || 0}deg) scale(${sc * Math.max(.04, Math.abs(Math.cos(Math.PI * f)))},${sc})`,
          filter: s.shadow === false ? 'none' : `drop-shadow(0 ${d * .08}px ${d * .1}px rgba(0,0,0,${s.shadowA ?? .45}))`, opacity: s.o ?? 1 });
        gr.setAttribute('opacity', g === 'R' ? 1 : 0); gd.setAttribute('opacity', g === 'D' ? 1 : 0);
        (s.bites || [0, 0, 0]).forEach((k, j) => bm[j].setAttribute('r', (36 * k).toFixed(2)));
        (s.ol || []).forEach((o, j) => {
          if (!o) { ol[j].setAttribute('opacity', 0); return }
          const dist = 100 + 260 * (1 - (o.k ?? 1)), [x, y] = K.biteXY(j, dist), pr = o.pulse ? 1 + .12 * o.pulse : 1;
          ol[j].setAttribute('cx', x.toFixed(1)); ol[j].setAttribute('cy', y.toFixed(1)); ol[j].setAttribute('r', (34 * pr).toFixed(1));
          ol[j].setAttribute('opacity', (o.o ?? 1).toFixed(3)); ol[j].setAttribute('stroke', s.olCol || '#fff');
        });
        for (let j = (s.ol || []).length; j < 3; j++) ol[j].setAttribute('opacity', 0);
      },
    };
  };

  // ---- ground: which world each shot stands on (props.ground: black | white), shutter-flipped at the cut
  K.groundOf = s => (s.props && s.props.ground) || (s.type === 'HeadlineProof' || s.type === 'EndBrand' ? 'white' : 'black');
  K.spillOf = s => (s.props && s.props.spill) || null;
  K.groundAt = t => {        // → {w: white coverage 0..1, edge: x of the shutter edge or null, from, to, i}
    const S = E.tl.shots; let i = 0;
    for (let j = 0; j < S.length; j++) if (S[j].at.in <= t + 0.04) i = j;
    const cur = K.groundOf(S[i]), prev = i > 0 ? K.groundOf(S[i - 1]) : cur, cut = S[i].props && S[i].props.cut;
    const p = cut ? (t >= S[i].at.in ? 1 : 0) : eIO(P(t, S[i].at.in - 0.04, S[i].at.in + 0.30));   // props.cut: a hand-off cut, no wipe
    if (prev === cur || p >= 1) return { w: cur === 'white' ? 1 : 0, edge: null, i };
    return { w: cur === 'white' ? p : 1 - p, edge: p * 1080, toWhite: cur === 'white', i };
  };
  K.dark = (a, b) => [[a, b, 'dark']];

  // ---- background: the keynote stage (black, one key light, coloured spill) ↔ the white cyc, shutter wipe between
  const SPILL = { blue: '40,120,255', red: '255,59,48', gold: '244,190,70', green: '40,200,120' };
  E.background('keynote-cyc', {
    build(el) {
      el.style.background = '#040507';
      el.innerHTML = `
        <div class="abs kb" style="left:0;top:0;width:1080px;height:1920px;background:#040507;overflow:hidden">
          <div class="abs key" style="left:-420px;top:-520px;width:1920px;height:1700px;background:radial-gradient(closest-side,rgba(96,104,124,.95),rgba(38,42,54,.75) 45%,rgba(4,5,7,0) 100%)"></div>
          <div class="abs spill" style="left:-200px;top:-200px;width:1500px;height:1500px;opacity:0"></div>
          <div class="abs" style="left:0;top:1210px;width:1080px;height:710px;background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,0) 40%)"></div>
          <div class="abs" style="left:-100px;top:1206px;width:1280px;height:2px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.22),rgba(255,255,255,0))"></div>
          <div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:radial-gradient(130% 85% at 50% 40%,rgba(0,0,0,0) 55%,rgba(0,0,0,.65) 100%)"></div>
        </div>
        <div class="abs kw" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden;background:radial-gradient(95% 62% at 50% 30%,#ffffff 0%,#f1f3f7 38%,#d3d8e1 78%,#b7bdc9 100%)">
          <div class="abs wkey" style="left:-300px;top:-200px;width:1680px;height:1400px;background:radial-gradient(closest-side,rgba(255,255,255,.95),rgba(255,255,255,0))"></div>
          <div class="abs" style="left:0;top:1190px;width:1080px;height:730px;background:linear-gradient(180deg,rgba(150,158,174,0),rgba(150,158,174,.38))"></div>
          <div class="abs" style="left:140px;top:1080px;width:800px;height:180px;border-radius:50%;background:radial-gradient(closest-side,rgba(13,18,34,.16),rgba(13,18,34,0))"></div>
        </div>
        <div class="abs edge" style="left:0;top:0;width:90px;height:1920px;opacity:0;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.9),rgba(255,255,255,0))"></div>`;
    },
    render(el, t) {
      const g = K.groundAt(t), kw = el.querySelector('.kw'), edge = el.querySelector('.edge');
      if (g.edge === null) css(kw, { display: g.w > .5 ? 'block' : 'none', clipPath: 'none' });
      else css(kw, { display: 'block', clipPath: g.toWhite ? `inset(0 ${1080 - g.edge}px 0 0)` : `inset(0 0 0 ${g.edge}px)` });
      css(edge, { opacity: g.edge === null ? 0 : .8 * Math.sin(Math.PI * g.edge / 1080), transform: `translateX(${(g.edge || 0) - 45}px)` });
      // the key light breathes and drifts — always alive, never a move you notice
      css(el.querySelector('.key'), { transform: `translate(${40 * Math.sin(t * .23)}px,${24 * Math.sin(t * .17 + 1)}px)` });
      css(el.querySelector('.wkey'), { transform: `translate(${50 * Math.sin(t * .19 + 2)}px,${30 * Math.sin(t * .13)}px)` });
      // coloured spill from the shot's light source (the Nasdaq sign's blue, the Nifty line's red)
      const S = E.tl.shots, s = S[g.i], sp = K.spillOf(s), pv = g.i > 0 ? K.spillOf(S[g.i - 1]) : null;
      const k = eIO(P(t, s.at.in - 0.1, s.at.in + 0.5)), sl = el.querySelector('.spill');
      const col = sp || pv, a = sp ? (sp === pv ? 1 : k) : (pv ? 1 - k : 0);
      if (col) css(sl, { opacity: a * .9, background: `radial-gradient(closest-side at ${(s.props && s.props.spillAt) || '72% 22%'},rgba(${SPILL[col]},.55),rgba(${SPILL[col]},.14) 45%,rgba(${SPILL[col]},0) 100%)` });
      else css(sl, { opacity: 0 });
    },
  });

  // ---- signature subtitle: the coin slot. Each sense group rises out of its own slot like a dispensed note; a thin
  // accent slot-line under the cue; the cue sinks back in on its way out.
  // 'slot-cut' = the statement → subtitle hand-off (x-sol-launch-1m motion spec (b)): the shot's statement is built
  // group by group (hard pops, no fade) at the heading step, centred mid-frame, holds dead still, and leaves in ONE
  // frame at the next cue's start — the next cue is then shown whole from its first frame in the band (no rise).
  // Over a full-frame photo (B-roll) the cue gets its own bottom scrim and the light-tint accents (capDark, ≥ 3:1).
  K.photoCov = t => {
    let v = 0;
    for (const b of E.tl.broll || []) if (b.kind === 'full') {
      const a0 = b.at[0];
      const inE = b.inEase ? E.bez(...b.inEase) : eOut, outE = b.outEase ? E.bez(...b.outEase) : eIO;   // same curves as broll.js
      v = Math.max(v, inE(P(t, a0 - 0.03, a0 - 0.03 + (b.inDur ?? 0.28))) * (1 - outE(P(t, b.out, b.out + (b.outDur ?? 0.4)))));
    }
    return v;
  };
  let scrim = null;
  const scrimAt = t => {                 // one shared scrim under the caption band (lowest ~35 % of the frame)
    if (!scrim) {
      scrim = E.el(`<div style="position:absolute;left:-70px;top:-126px;width:1080px;height:810px;pointer-events:none;
        background:linear-gradient(180deg,rgba(0,0,0,0) 0%,rgba(0,0,0,.55) 30%,rgba(0,0,0,.6) 70%,rgba(0,0,0,.5) 100%)"></div>`);
      document.getElementById('play').prepend(scrim);
    }
    css(scrim, { opacity: K.photoCov(t) });
  };
  const STATE_Y = 1110 - 1236;           // statement centre (frame y) in the cue's local coordinates (#play top = 1236)
  const LINE_H = K.HEAD * 1.12;
  // even rhythm (T33): compile re-cuts lines to 2–5 words and gives each 2–3-word group one time; inside a group the
  // words follow each other 2 frames apart so a reveal reads as one even breath, never a pop or a lone word
  const groupLag = c => { let g = -1, prev = null, j = 0; return c.words.map(w => { if (w.at !== prev) { g++; j = 0; prev = w.at } else j++; return j * 0.07 }) };
  const BEZ_IN = E.bez(.2, 0, 0, 1);      // x-sol-launch-1m (a) first-image settle curve — every reveal lands on it
  const capBuild = (c, i, el, kind) => {
    const caps = E.tl.captions, prev = caps[i - 1], whole = kind === 'slot' && prev && prev.style === 'slot-cut';
    const lag = groupLag(c);
    if (kind === 'cut') {
      // a run of consecutive slot-cut cues builds ONE statement mid-frame (one line per cue), held still, then leaves
      // in a single frame when the run's last cue ends — the hand-off (spec (b)); words ease in (T32), never pop
      let f = i, l = i;
      while (f > 0 && caps[f - 1].style === 'slot-cut') f--;
      while (l < caps.length - 1 && caps[l + 1].style === 'slot-cut') l++;
      // each cue's element lives only in its own window, so the run's later cue carries the earlier lines too
      // (same place, same words, already built) — the statement reads as one block that grows line by line
      const CUT = caps[l].out, rows = l - f + 1, ws = [], els = [];
      for (let r = f; r <= i; r++) {
        const cc = caps[r], lg = groupLag(cc);
        const wrap = E.el(`<div style="position:absolute;left:0;width:817px;top:${STATE_Y + (r - f - (rows - 1) / 2) * LINE_H}px;transform:translateY(-50%);text-align:center"></div>`);
        const box = E.el(`<div style="display:inline-block;max-width:800px;line-height:1.08;letter-spacing:-.03em;white-space:nowrap"></div>`);
        cc.words.forEach((w, j) => { const s = E.el(`<span class="w" style="display:inline-block;font-size:${K.HEAD}px;font-weight:600;white-space:pre">${E.esc(w.t)}${j < cc.words.length - 1 ? ' ' : ''}</span>`); box.appendChild(s); ws.push([w, lg[j]]); els.push(s) });
        wrap.appendChild(box); el.appendChild(wrap);
      }
      const words = els;
      return (t, { mode }) => {
        scrimAt(t);
        const g = K.groundAt(t), dark = g.edge !== null ? g.w < .5 : mode !== 'light', ink = dark ? '#ffffff' : E.T.ink, acc = dark ? E.T.accentHi : E.T.accent;
        // the engine's own fade/blur/slide is replaced: visible through the whole run, one hard cut at its end
        css(el, { opacity: t >= c.in - 0.05 && t < CUT ? 1 : 0, filter: 'none', transform: 'none' });
        words.forEach((s, j) => {
          const [w, lj] = ws[j], k = BEZ_IN(P(t, w.at - 0.04 + lj, w.at + 0.16 + lj));
          css(s, { opacity: k, filter: `blur(${(1 - k) * 10}px)`, transform: `translateY(${(1 - k) * 18}px)`, color: w.k ? acc : ink,
            textShadow: dark ? '0 2px 18px rgba(0,0,0,.55)' : '0 0 22px rgba(255,255,255,.9)' });
        });
      };
    }
    const wrap = E.el(`<div style="position:absolute;left:0;width:817px;bottom:34px;text-align:center"></div>`);
    const box = E.el(`<div style="position:relative;display:inline-block;max-width:760px;line-height:1.16;letter-spacing:-.02em;white-space:nowrap"></div>`);
    const words = c.words.map((w, j) => {
      const o = E.el(`<span style="display:inline-block;overflow:hidden;vertical-align:bottom;padding:4px 0 10px;margin-bottom:-10px"></span>`);
      const s = E.el(`<span class="w" style="display:inline-block;font-size:${K.SUB}px;font-weight:600;white-space:pre">${E.esc(w.t)}${j < c.words.length - 1 ? ' ' : ''}</span>`);
      o.appendChild(s); box.appendChild(o); return s;
    });
    const bar = E.el(`<div style="position:absolute;left:50%;bottom:-14px;height:4px;border-radius:2px;width:200px;transform-origin:50% 50%"></div>`);
    box.appendChild(bar); wrap.appendChild(box); el.appendChild(wrap);
    const first = c.words[0].at;
    return (t, { mode, out }) => {
      scrimAt(t);
      const ph = K.photoCov(t), g = K.groundAt(t);
      const dark = ph > .5 || (g.edge !== null ? g.w < .5 : mode !== 'light'), ink = dark ? '#ffffff' : E.T.ink;
      const col = ph > 0.01 ? { '*': E.T.capDark[1], '_': E.T.capDark[2], '^': E.T.capDark[3] }
        : { '*': dark ? E.T.accentHi : E.T.accent, '_': dark ? E.T.lossHi : E.T.loss, '^': dark ? E.T.gainHi : E.T.gain };
      const sink = eIO(out);
      // the line dispenses out of its slot group by group: each group rises on one curve (0.22 s), its words 2 frames apart
      let filled = 0;
      words.forEach((s, j) => {
        const w = c.words[j], k = whole ? eOut(P(t, c.in, c.in + 0.12)) : BEZ_IN(P(t, w.at - 0.04 + lag[j], w.at + 0.2 + lag[j]));
        filled += s.offsetWidth * k;
        css(s, { transform: `translateY(${((1 - k) + sink) * 112}%)`, opacity: Math.min(1, 0.15 + k), color: w.k ? col[w.k] || col['*'] : ink,
          textShadow: dark ? '0 2px 14px rgba(0,0,0,.6),0 0 3px rgba(0,0,0,.5)' : '0 0 18px rgba(255,255,255,.85)' });
      });
      // the slot-line opens with the first group and grows with the line as it fills
      const bk = (whole ? eOut(P(t, c.in, c.in + 0.12)) : BEZ_IN(P(t, first - 0.1, first + 0.18))) * (1 - sink);
      css(bar, { width: Math.min(760, Math.max(120, filled) + 36) + 'px', transform: `translateX(-50%) scaleX(${bk})`, background: ph > 0.01 ? E.T.capDark[1] : dark ? E.T.accentHi : E.T.accent, opacity: bk });
    };
  };
  E.capStyle('slot', { build: (c, i, el) => capBuild(c, i, el, 'slot') });
  E.capStyle('slot-cut', { build: (c, i, el) => capBuild(c, i, el, 'cut') });

  // ---- shared curves (T32): every entrance/exit rides one of these; never a raw linear move
  K.SNAP = E.bez(.2, 0, 0, 1);            // x-sol-launch-1m (a): image settle — eased snap of 4–8 frames
  K.LAND = E.bez(.24, .26, .18, 1);       // x-sol-launch-1m (b): clutter piece lands (0.40 s)
  K.ZOOM = E.bez(.54, 0, .44, 1);         // x-sol-launch-1m (c): stepped dive, ease-in-out in ln(scale)
  // eased snap-in of an element: slide (dx, dy) + scale + blur settle over dur (default 6 frames)
  K.snapIn = (el, t, t0, o = {}) => {
    const d = o.dur ?? 0.24, k = (o.ease || K.SNAP)(P(t, t0, t0 + d)), a = eOut(P(t, t0, t0 + d * 0.6));
    const out = o.out != null ? eIO(P(t, o.out, o.out + (o.outDur ?? 0.24))) : 0;
    css(el, { opacity: a * (1 - out), filter: `blur(${(1 - k) * (o.blur ?? 10) + out * 10}px)`,
      transform: `translate(${(1 - k) * (o.dx || 0) + out * (o.ox || 0)}px,${(1 - k) * (o.dy || 0) + out * (o.oy || 0)}px) scale(${lerp(o.s0 ?? 1.06, 1, k) * lerp(1, o.os ?? .96, out)})${o.rot ? ` rotate(${o.rot}deg)` : ''}` });
    return k;
  };

  // ---- the passbook: an Indian savings passbook, navy cloth cover, gold rule; closed (open = 0) or open on its pages
  K.passbook = (uid, w = 260) => {
    const h = w * .66;
    const el = E.el(`<div data-asset="passbook" class="abs" style="left:0;top:0;width:${w}px;height:${h}px;will-change:transform">
      <div class="pg abs" data-asset="passbook-page" style="left:0;top:0;width:${w}px;height:${h}px;border-radius:10px;background:linear-gradient(180deg,#fbfaf4,#e9e5d6);box-shadow:0 24px 50px rgba(0,0,0,.5)">
        ${[0, 1, 2, 3, 4].map(i => `<div class="abs" style="left:${w * .1}px;top:${h * (.2 + i * .14)}px;width:${w * .8}px;height:2px;background:rgba(40,50,90,.18)"></div>`).join('')}
        <div class="abs" style="left:${w / 2 - 1}px;top:0;width:2px;height:${h}px;background:rgba(40,50,90,.25)"></div>
        <div class="cr abs" style="left:${w * .56}px;top:${h * .5}px;width:${w * .36}px;height:${h * .2}px;clip-path:inset(0 100% 0 0)">
          <svg class="abs" style="left:0;top:0" width="${h * .2}" height="${h * .2}" viewBox="-60 -60 120 120"><path d="${K.RUPEE}" fill="none" stroke="#1e8e4e" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></svg>
          <div class="abs" style="left:${h * .26}px;top:${h * .08}px;width:${w * .36 - h * .26}px;height:${h * .05}px;border-radius:3px;background:#1e8e4e"></div></div></div>
      <div class="cv abs" style="left:0;top:0;width:${w}px;height:${h}px;border-radius:10px;transform-origin:50% 0%;background:linear-gradient(160deg,#24346e,#121b3d);box-shadow:0 24px 50px rgba(0,0,0,.55),0 1px 0 rgba(255,255,255,.18) inset">
        <div class="abs" style="left:${w * .08}px;top:${h * .12}px;width:${w * .84}px;height:${h * .76}px;border-radius:6px;border:2px solid rgba(244,205,85,.55)"></div>
        <svg class="abs" style="left:${w / 2 - 26}px;top:${h / 2 - 26}px" width="52" height="52" viewBox="-60 -60 120 120"><circle r="54" fill="none" stroke="#f4cd55" stroke-width="6"/><path d="${K.RUPEE}" transform="scale(.8)" fill="none" stroke="#f4cd55" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/></svg></div></div>`);
    const cv = el.querySelector('.cv'), pg = el.querySelector('.pg'), cr = el.querySelector('.cr');
    return { el, w, h, set(s) {
      const op = s.open ?? 0;   // cover lifts away (scaleY → 0 around its top edge) to show the pages
      css(el, { transform: `translate(${s.x - w / 2}px,${s.y - h / 2}px) scale(${s.scale ?? 1}) rotate(${s.rot || 0}deg)`, opacity: s.o ?? 1 });
      css(cv, { transform: `scaleY(${Math.max(0.001, 1 - op)})`, opacity: op > .98 ? 0 : 1 });
      css(pg, { opacity: op > 0 ? 1 : 0 });
      css(cr, { clipPath: `inset(0 ${((1 - (s.credit ?? 0)) * 100).toFixed(2)}% 0 0)` });   // a green ₹ credit line writes in
    } };
  };

  // shared layer fade for every shot of this reel: focus in at T, focus out from N
  K.fade = (layer, t, T, N, inBlur = true) => {
    const a = inBlur ? eOut(P(t, T - 0.02, T + 0.3)) : 1, b = eIO(P(t, N, N + 0.36));
    css(layer, { opacity: a * (1 - b), filter: `blur(${(1 - a) * 16 + b * 16}px)` });
  };
})();
