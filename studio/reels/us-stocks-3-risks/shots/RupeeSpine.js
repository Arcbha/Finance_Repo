// @shot {"props": ["seg"], "anchors": ["in"]}
// us-stocks-3-risks v3 — the A-ROLL WORLD (T37–T39, reference ig-DfKFK7RJdjl). ONE continuous canvas for the whole reel:
//   · a vertical progress spine (rail x 104) with a station + chapter chip per chapter (data-asset chapter-1 … chapter-6)
//   · the ₹ coin is the HOST: it rides the spine; every chapter hand-off is the measured one (spec beat (a)):
//     bead drops 0.27 s E.bez(.5,1,.89,1) → the next station scrolls up −0.70 H in 0.40 s E.bez(.25,.1,.25,1) with the
//     bead riding its ring, the old chip leaves on ease-in E.bez(.32,0,.67,0) 0.33 s; the grid ground scrolls with it
//   · ONE diagram that only grows (chapters 02–05): shares → ₹ paid → $ gain → fx balance → fewer rupees → ₹ gain →
//     SELL + empty buyers → price tag steps → tax clock → slab ladder; older items dim, one hero in the readout slot
//   · the end folds it into a recap list (bead runs the rows, ticks follow) → a strip under the frame-0 Nifty line
// The shot appears several times in the shot list (props.seg A–D) so the chapter segments, the explainer and the
// signature can be accounted for; the FIRST instance owns the one DOM and reads every segment's anchors
// (E.tl.shots of this type), the others are markers. B-roll inserts (montage shot, two photos) cut away on top and
// return to the same place; the world hides under a fully covering insert so the host coin truly returns.
'use strict';
(() => {
  const K = E.K; K.HERO = 150; K.SUB = 52; K.TAG = 26;           // type ladder: hero · subtitle (caption + SELL) · tag
  const { P, eOut, eIO, eBack, lerp, css } = E;
  const DROP = E.bez(.5, 1, .89, 1), SCROLL = E.bez(.25, .1, .25, 1), EXIT = E.bez(.32, 0, .67, 0);
  const RUN = E.bez(.25, 1, .5, 1), ZOOM = E.bez(.54, 0, .44, 1), SNAP = E.bez(.2, 0, 0, 1), WORD = E.bez(.2, .8, .2, 1);
  // v4 pacing layer (pacer v4-1): a slow push with soft ends (≈ constant speed, never a raw linear lerp) and an eased tick
  const PUSH = E.bez(.3, .25, .7, .75), TICK = E.bez(.4, 0, .2, 1);
  const bump = (t, x, d = 0.36) => Math.sin(Math.PI * eOut(P(t, x, x + d)));           // 0 → 1 → 0 hop-and-settle
  const ticks = (t0, gaps, until) => { const r = [t0]; for (let i = 0; r[r.length - 1] + gaps[i % gaps.length] < until; i++) r.push(r[r.length - 1] + gaps[i % gaps.length]); return r };
  const RX = 104, SY = 490, STEP = 1344, DROPY = 1690;              // rail x · chip slot y · −0.70 H scroll · bead drop 0.88 H
  const GOLD = '#f4cd55', RED = '#ff5a4e', GREEN = '#3ddc84', INK = '#ffffff';
  const W = E.W = { scroll: () => 0, hidden: () => 0 };

  // ---------- ground: graphite stage, one warm key light over the slot, a fine grid that scrolls with the spine
  E.background('spine-grid', {
    build(el) {
      el.style.background = '#0c0b0a';
      el.innerHTML = `
        <div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:linear-gradient(180deg,#151311 0%,#0d0c0a 55%,#090807 100%)"></div>
        <div class="abs key" style="left:-520px;top:-260px;width:2100px;height:1900px;background:radial-gradient(closest-side,rgba(132,124,112,.82),rgba(62,60,58,.5) 48%,rgba(10,11,14,0) 100%)"></div>
        <div class="abs" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden">
          <div class="abs grid" style="left:0;top:0;width:1080px;height:2032px;opacity:.9;background-image:linear-gradient(rgba(255,255,255,.055) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.055) 1px,transparent 1px);background-size:56px 56px;background-position:-8px 0"></div></div>
        <div class="abs warm" style="left:120px;top:900px;width:1100px;height:900px;border-radius:50%;background:radial-gradient(closest-side,rgba(244,190,70,.13),rgba(244,190,70,0))"></div>
        <div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:radial-gradient(120% 80% at 46% 36%,rgba(0,0,0,0) 52%,rgba(0,0,0,.7) 100%)"></div>
        <div class="abs fall" style="left:-120px;top:520px;width:1100px;height:700px;opacity:0;background:radial-gradient(60% 55% at 40% 50%,rgba(0,0,0,.78) 0%,rgba(0,0,0,.5) 55%,rgba(0,0,0,0) 100%)"></div>`;
    },
    render(el, t) {
      css(el.querySelector('.grid'), { transform: `translateY(${-(W.scroll(t) % 56).toFixed(2)}px)` });
      css(el.querySelector('.key'), { transform: `translate(${30 * Math.sin(t * .21)}px,${20 * Math.sin(t * .15 + 1)}px)` });
      // the end card (noir) lays a dark falloff behind its wordmark in one frame: pre-darken the stage on a curve and hand
      // it over on that exact frame, so the card arrives on an already-dark stage (no pop)
      const EB = (E.tl.shots.find(s => s.type === 'EndBrand') || { at: { in: 1e9 } }).at.in;
      css(el.querySelector('.fall'), { opacity: t < EB + 0.15 ? eIO(P(t, EB - 0.25, EB + 0.12)) : 0 });
      css(el.querySelector('.warm'), { transform: `translate(${-40 * Math.sin(t * .17)}px,${26 * Math.sin(t * .11)}px)` });
    },
  });

  // ---------- signature subtitle: the caption IS the headline (fixed top, y ≈ 290–420). 2–3-word groups land as spoken
  // (blur 6 → 0 on WORD, words 2 frames apart, no rise); older plain words step to grey; emphasised words sit in a box
  // (pale fill, 1 px hairline, 4 corner handles) — Instrument Serif italic for concept words, Inter for numbers/brands.
  const montageLight = t => {                     // is a white launch card covering the frame right now?
    const S = E.tl.shots, i = S.findIndex(s => s.type === 'UsMontage'); if (i < 0) return false;
    const s = S[i], sn = E.arr(s.at.snaps), N = S[i + 1] ? S[i + 1].at.in : s.at.in + 3;
    if (t < sn[0] || t >= N + 0.1) return false;
    let j = 0; sn.forEach((x, k) => { if (t >= x) j = k });
    const k = SNAP(P(t, sn[j], sn[j] + 0.24)), cur = s.props.cards[j].ground, prv = j ? s.props.cards[j - 1].ground : 'black';
    return (k > .5 ? cur : prv) === 'white';
  };
  let topScrim = null;
  const groupLag = c => { let prev = null, j = 0; return c.words.map(w => { if (w.at !== prev) { j = 0; prev = w.at } else j++; return j * 0.07 }) };
  E.capStyle('headline', { build(c, i, el) {
    if (!topScrim) {
      topScrim = E.el(`<div style="position:absolute;left:-70px;top:${170 - 1236}px;width:1080px;height:380px;pointer-events:none;background:linear-gradient(180deg,rgba(0,0,0,0),rgba(0,0,0,.55) 35%,rgba(0,0,0,.55) 65%,rgba(0,0,0,0))"></div>`);
      document.getElementById('play').prepend(topScrim);
    }
    const lag = groupLag(c);
    {                                              // the montage irises into the coin (0.3 s from the next shot's in);
      const S = E.tl.shots, mi = S.findIndex(s => s.type === 'UsMontage');   // the headline waits ≥ 0.3 s after it is gone
      const gone = mi >= 0 && S[mi + 1] ? S[mi + 1].at.in + 0.3 : -9, w0 = c.words[0].at;
      if (w0 >= gone - 0.45 && w0 < gone + 0.32) c.words.forEach((w, q) => { lag[q] += Math.max(0, gone + 0.32 - w.at) });
    }
    const wrap = E.el(`<div style="position:absolute;left:0;width:817px;top:${352 - 1236}px;transform:translateY(-50%);text-align:center"></div>`);
    const line = E.el(`<div style="display:inline-block;max-width:800px;line-height:1.3;letter-spacing:-.02em"></div>`);
    const spans = [], boxes = [];
    let j = 0;
    while (j < c.words.length) {
      const w = c.words[j];
      if (w.k) {                                   // a contiguous run of emphasised words = one box
        let e = j; while (e + 1 < c.words.length && c.words[e + 1].k) e++;
        const txt = c.words.slice(j, e + 1).map(x => x.t).join(' ');
        const serif = !/\d|US|Google/.test(txt);
        const box = E.el(`<span style="position:relative;display:inline-block;padding:0 12px;margin:0 6px">
          <span class="fill" style="position:absolute;left:0;top:6px;right:0;bottom:2px;transform-origin:0 50%"></span>
          ${[0, 1, 2, 3].map(q => `<span class="hd" style="position:absolute;width:7px;height:7px;${q < 2 ? 'top:2px' : 'bottom:-2px'};${q % 2 ? 'right:-4px' : 'left:-4px'}"></span>`).join('')}</span>`);
        for (let q = j; q <= e; q++) {
          const s = E.el(`<span class="w" style="position:relative;display:inline-block;white-space:pre;font-size:${K.SUB}px;${serif ? "font-family:'Instrument Serif',serif;font-style:italic;font-weight:400" : 'font-weight:600'}">${E.esc(c.words[q].t)}${q < e ? ' ' : ''}</span>`);
          box.appendChild(s); spans.push([s, q, true]);
        }
        boxes.push({ el: box, fill: box.querySelector('.fill'), hd: [...box.querySelectorAll('.hd')], at: c.words[j].at + lag[j], k: w.k });
        line.appendChild(box); line.appendChild(document.createTextNode(' '));
        j = e + 1;
      } else {
        const s = E.el(`<span class="w" style="display:inline-block;white-space:pre;font-size:${K.SUB}px;font-weight:600">${E.esc(w.t)}${j < c.words.length - 1 ? ' ' : ''}</span>`);
        line.appendChild(s); spans.push([s, j, false]); j++;
      }
    }
    wrap.appendChild(line); el.appendChild(wrap);
    const groups = [...new Set(c.words.map(w => w.at))];
    return (t, { out }) => {
      const ph = K.photoCov(t), light = !ph && montageLight(t);
      css(topScrim, { opacity: ph });
      const ink = light ? '#0d1222' : INK, grey = light ? 'rgba(13,18,34,.45)' : 'rgba(255,255,255,.52)';
      const hair = { '*': light ? '#a77a12' : GOLD, '_': light ? '#d93a2e' : RED, '^': light ? '#14995a' : GREEN };
      const fillC = { '*': light ? 'rgba(244,190,70,.22)' : 'rgba(244,205,85,.17)', '_': 'rgba(255,90,78,.17)', '^': 'rgba(61,220,132,.16)' };
      css(el, { opacity: 1 - eOut(Math.min(1, out * 1.8)), filter: `blur(${out * 6}px)`, transform: 'none' });   // the line clears fast (ref: blank ≥ 0.07 s before the next)
      const newest = groups.filter(g => t >= g - 0.02).pop();
      spans.forEach(([s, q, boxed]) => {
        const w = c.words[q], k = WORD(P(t, w.at - 0.02 + lag[q], w.at + 0.12 + lag[q]));
        const old = !boxed && w.at < newest;
        css(s, { opacity: k, filter: `blur(${(1 - k) * 6}px)`, color: old ? grey : ink,
          textShadow: light ? 'none' : '0 2px 16px rgba(0,0,0,.55)' });
      });
      boxes.forEach(b => {
        const k = eOut(P(t, b.at - 0.02, b.at + 0.14));
        css(b.fill, { transform: `scaleX(${k})`, background: fillC[b.k] || fillC['*'], boxShadow: `inset 0 0 0 1px ${hair[b.k] || hair['*']}`, opacity: k });
        b.hd.forEach(h => css(h, { opacity: k, background: hair[b.k] || hair['*'], borderRadius: '1px' }));
      });
    };
  } });

  // ---------- small drawn icons (recap rows, strip)
  const ICON = {
    chart: `<svg viewBox="0 0 48 48" width="48" height="48"><path d="M6 14 L16 18 L24 15 L32 30 L42 36" fill="none" stroke="${RED}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
    dollar: `<svg viewBox="-60 -60 120 120" width="48" height="48"><circle r="54" fill="${GOLD}"/><path d="${K.DOLLAR}" transform="scale(.72)" fill="none" stroke="#6b4308" stroke-width="13" stroke-linecap="round"/></svg>`,
    balance: `<svg viewBox="0 0 48 48" width="48" height="48"><path d="M24 8 V40 M12 40 H36 M6 14 L42 20" fill="none" stroke="#e8e2d4" stroke-width="4" stroke-linecap="round"/><path d="M2 26 Q8 33 14 26 M34 32 Q40 39 46 32" fill="none" stroke="${GOLD}" stroke-width="4" stroke-linecap="round"/></svg>`,
    sell: `<svg viewBox="0 0 48 48" width="48" height="48"><rect x="4" y="13" width="40" height="22" rx="11" fill="${RED}"/><rect x="13" y="22" width="22" height="4" rx="2" fill="#fff"/></svg>`,
    clock: `<svg viewBox="0 0 48 48" width="48" height="48"><circle cx="24" cy="24" r="18" fill="none" stroke="#e8e2d4" stroke-width="4"/><path d="M24 12 V24 L32 29" fill="none" stroke="${GOLD}" stroke-width="4" stroke-linecap="round"/></svg>`,
    rupee: `<svg viewBox="-60 -60 120 120" width="48" height="48"><circle r="54" fill="${GOLD}"/><path d="${K.RUPEE}" transform="scale(.7)" fill="none" stroke="#6b4308" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  };
  const CH = [['01', 'Nifty down', 'chart'], ['02', 'Your gain', 'dollar'], ['03', 'The rupee', 'balance'], ['04', 'Few buyers', 'sell'], ['05', 'Tax', 'clock'], ['', 'Back home', 'rupee']];

  E.shot('RupeeSpine', ctx => {
    const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3;
    const S = E.tl.shots, mine = S.filter(s => s.type === 'RupeeSpine');
    const owner = parseInt(ctx.uid.slice(1)) === S.findIndex(s => s.type === 'RupeeSpine');
    if (!owner) return { win: [T, T + 0.02], keys: [[T, 478, 860, 1]], fast: [], events: [], build() {}, render() {} };

    // every segment's anchors, merged (names are unique across segments)
    const A = {}; mine.forEach(s => Object.entries(s.at).forEach(([k, v]) => { if (k !== 'in') A[k] = v }));
    const END = (S.find(s => s.type === 'EndBrand') || { at: { in: E.tl.duration } }).at.in;
    const HO = [A.h2, A.h3, A.h4, A.h5, A.recap];                  // hand-off n → chapter n+2
    const steps = E.arr(A.steps);
    const series = mine[0].props.series, shape = mine[0].props.shape;
    const fig = k => mine[0].props[k];                               // figures:KEY refs filled by compile (seg A props)

    // ---- geometry
    const LX0 = 170, LX1 = 860, LY0 = 830, LY1 = 1190;
    const mx = Math.max(...shape), mn = Math.min(...shape);
    const pts = shape.map((c, i) => [LX0 + (LX1 - LX0) * i / (shape.length - 1), LY0 + (mx - c) / (mx - mn) * (LY1 - LY0)]);
    const [ex, ey] = pts[pts.length - 1], LE = [ex, ey - 36];
    const PARK = [548, 1062], SELLTOP = [807, 783], CEN = [540, 960], BIG = 220 / 64, ROWY = [610, 720, 830, 940, 1050, 1160];
    const qb = (a, c, b, u) => [(1 - u) * (1 - u) * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0], (1 - u) * (1 - u) * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1]];

    // ---- v4 continuous layer (pacer v4-1: no still stretch between the bursts) — all pure functions of t
    const TT = ticks(A.tiles + 0.8, [.3, .5, .8, .5, .3, .8, .3, .5, .8], A.pay - 0.2).slice(0, 10);   // tile-fill: one tile per tick, gaps never equal in a row
    const ST = ticks(A.strong + 0.45, [1.1, 1.3, 1.0, 1.4, 1.2], A.shrank - 0.2);                     // stack ticks ≈ every 1.2 s in the explain
    const SH = ST.map(x => x + 0.6).filter(x => x > A.usd + 0.4 && x < A.well - 0.3);                 // the +16.7 % readout shimmers between them
    const GL = ticks(A.land + 0.35, [1.1, .9, 1.3], END);                                              // seg D: glints along the recap strip
    // slow pushes [from, to, rate/s]: seg B on the diagram (twice), seg C a gentler drift, seg D on the whole world
    const P1 = [A.tiles, A.pay, .008], P2 = [A.bal + 0.45, A.shrank + 0.35, .008], P3 = [A.h4 + 0.85, A.recap, .005], PD = [A.home, END + 0.7, .008];
    const push = (t, [a, b, r]) => 1 + r * (b - a) * PUSH(P(t, a, b));

    // ---- hide the world under a fully covering insert (so the host truly leaves and returns)
    const mi = S.findIndex(s => s.type === 'UsMontage');
    const covers = [];
    if (mi >= 0) covers.push([E.arr(S[mi].at.snaps)[0] + 0.26, S[mi + 1] ? S[mi + 1].at.in : END]);   // the montage irises down into the coin from its end: the world is back under it
    (E.tl.broll || []).forEach(b => { if (b.kind === 'full') covers.push([b.at[0] + 0.3, b.out - 0.01]) });
    W.hidden = t => covers.some(([a, b]) => t >= a && t < b) ? 1 : 0;

    // ---- the grid scroll = the camera following the host (one −0.70 H scroll per hand-off)
    W.scroll = t => HO.reduce((s, h) => s + STEP * SCROLL(P(t, h + 0.27, h + 0.67)), 0);

    // ---- station n (1..6): y on screen, active ring, chip visibility
    const enterAt = n => n === 1 ? null : HO[n - 2], exitAt = n => n < 6 ? HO[n - 1] : null;
    const ringY = (n, t) => {
      const e = enterAt(n), x = exitAt(n);
      let y = e == null ? SY : lerp(SY + STEP, SY, SCROLL(P(t, e + 0.27, e + 0.67)));
      if (x != null) y -= 1728 * EXIT(P(t, x + 0.07, x + 0.40));
      return y;
    };
    // bead on the rail through a hand-off at h (drop, then ride the incoming ring up)
    const railHand = (h, t) => {
      if (t < h + 0.27) return lerp(SY, DROPY, DROP(P(t, h, h + 0.27)));
      return Math.min(DROPY, lerp(SY + STEP, SY, SCROLL(P(t, h + 0.27, h + 0.67))));
    };
    const incoming = (h, t) => lerp(SY + STEP, SY, SCROLL(P(t, h + 0.27, h + 0.67)));

    // ---- the host coin, a pure function of t → {x, y, s, rot, flip, from, to, rail}
    const host = t => {
      if (t >= A.home) {                                            // match cut from the photo's coin → home on the Nifty line
        const u = eIO(P(t, A.home, A.land)), [x, y] = qb([540, 960], [760, 760], LE, u);
        const st = P(t, A.land, A.land + 0.35), bob = st > 0 ? -12 * Math.sin(Math.PI * st) * (1 - st) : 0;
        return { x, y: y + bob, s: lerp(2.6, 1.5, u), rot: -300 * u, flip: 0, from: 'R' };
      }
      if (t >= A.recap) {                                           // chapter 6: seat, then run the recap rows
        if (t < A.recap + 0.67) return { x: RX, y: railHand(A.recap, t), s: 1, rot: 0, rail: true };
        const k = RUN(P(t, A.run0, A.run1));
        return { x: RX, y: lerp(SY, ROWY[5], k), s: lerp(1, 1.15, k), rot: 360 * k, rail: true };
      }
      if (t >= A.h5) {                                              // off SELL, back to station 05
        const u = eIO(P(t, A.h5, A.h5 + 0.67)), [x, y] = qb(SELLTOP, [420, 600], [RX, incoming(A.h5, t)], u);
        return { x, y, s: 1, rot: -360 * u, rail: u >= 1 };
      }
      if (t >= A.hop) {                                             // hops onto SELL
        const u = eIO(P(t, A.hop, A.hop + 0.5)), [x, y] = qb([RX, SY], [430, 520], SELLTOP, u);
        return { x, y, s: 1, rot: 360 * u, rail: u <= 0 };
      }
      if (t >= A.h4) return { x: RX, y: railHand(A.h4, t), s: 1, rot: 0, rail: true };
      if (t >= A.h3) {                                              // from the rail end back to the spine, $ → ₹
        const u = eIO(P(t, A.h3, A.h3 + 0.67)), [x, y] = qb(PARK, [300, 700], [RX, incoming(A.h3, t)], u);
        return { x, y, s: lerp(1.1, 1, u), rot: -360 * u, flip: eIO(P(t, A.h3 + 0.15, A.h3 + 0.5)), from: 'D', to: 'R', rail: u >= 1 };
      }
      if (t >= A.flip) {                                            // 'dollars': flips ₹ → $ and grows to ≈ 220 px at canvas centre,
        const f = eIO(P(t, A.flip, A.flip + 0.4));                  // then travels to the diagram origin as the tiles slide in
        const u = eIO(P(t, A.flip + 0.05, A.flip + 0.6)), g = eBack(P(t, A.flip + 0.05, A.flip + 0.6));
        const v = eIO(P(t, A.tiles - 0.1, A.tiles + 0.5));
        const [x0, y0] = qb([RX, SY], [300, 660], CEN, u), [x, y] = v > 0 ? qb(CEN, [700, 1060], PARK, v) : [x0, y0];
        const st = P(t, A.tiles + 0.5, A.tiles + 0.85), bob = st > 0 ? -10 * Math.sin(Math.PI * st) * (1 - st) : 0;
        const nudge = 6 * Math.sin(Math.PI * eOut(P(t, A.park, A.park + 0.4)));
        const breathe = 1 + .025 * Math.sin(Math.PI * 2 * P(t, A.flip + 0.6, A.tiles - 0.1));
        return { x: x + nudge, y: y + bob, s: lerp(lerp(1, BIG, g) * breathe, 1.1, v), rot: 360 * u + 360 * v, flip: f, from: 'R', to: 'D', rail: u <= 0 };
      }
      if (t >= A.h2) return { x: RX, y: railHand(A.h2, t), s: 1, rot: 0, rail: true };
      if (t >= A.seat) return { x: RX, y: SY, s: 1, rot: 0, rail: true };
      const u = lerp(.3, 1, eOut(P(t, 0, A.seat))), [x, y] = qb(LE, [180, 980], [RX, SY], u);
      return { x, y, s: lerp(1.9, 1, eOut(P(t, 0, A.seat))), rot: -620 * u, flip: 0 };
    };

    // ---- readout heroes (one at a time, the slot under the chip): [text fn, colour, tag, in, out]
    // figures:KEY values (prices.json, computed there); counts land on the exact display value
    const inr = (f, k) => k >= 1 ? f.display : '₹' + Math.round(f.value * k).toLocaleString('en-IN');
    const pct = (f, k) => k >= 1 ? f.display : '+' + (f.value * k).toFixed(1) + '%';
    const num = (f, k) => String(Math.round(f.value * k));
    const HER = [
      { f: k => E.fig(series, k), col: RED, tag: '', a: -1, b: A.h2 + 0.07 },
      { f: k => inr(fig('pay'), k), col: INK, tag: 'YOU PAY', a: A.pay, b: A.usd },
      { f: k => pct(fig('usd'), k), col: GREEN, tag: '$ GAIN', a: A.usd, b: A.well },
      { f: k => pct(fig('inr'), k), col: GOLD, tag: '₹ GAIN', a: A.inr, b: A.two - 0.2, tagOff: A.h4 },
      { f: k => num(fig('months'), k), col: INK, tag: 'MONTHS', right: true, a: A.two, b: A.ladder },   // counted by two+0.45
      { f: k => pct(fig('inr'), k), col: GOLD, tag: '₹ GAIN', a: A.land, b: 99 },
    ];

    let el = {};
    const tagEl = (txt, x, y, extra = '') => E.el(`<div class="abs" style="left:${x}px;top:${y}px;font-size:${K.TAG}px;font-weight:600;letter-spacing:.12em;color:rgba(255,255,255,.78);white-space:nowrap;${extra}">${E.esc(txt)}</div>`);

    return {
      win: [0, END + 0.7],
      keys: [[0, 478, 860, 1.0], [END, 478, 860, 1.0]],
      fast: [],
      capModes: [[0, END + 0.7, 'dark']],
      events: [0.2, A.seat, A.h2, A.h2 + 0.27, A.h2 + 0.67, A.flip, A.flip + 0.35, A.flip + 0.6, A.flip + 0.95, A.tiles + 0.5, A.tiles, A.logo, A.rail, A.park, A.tray, A.stack, A.pay,
        A.rate, A.zoom1, A.rise, A.zoom2, A.usd, A.h3, A.h3 + 0.67, A.bal, A.strong, A.ninety, A.each, A.pour, A.fewer, A.well, A.but3, A.shrank, A.inr,
        A.h4, A.h4 + 0.67, A.sell, A.buyers, A.hop, A.tag, ...steps, A.h5, A.h5 + 0.67, A.clock, A.two, A.months, A.ladder, A.taxes, A.slip, A.salary,
        A.recap, A.recap + 0.67, A.run0, A.run1, A.home, A.land, A.share, A.friend, A.glint].filter(x => typeof x === 'number'),

      build() {
        // one world group under the camera (v4: seg D pushes the whole world; identity elsewhere)
        el.wd = E.el(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:0 0"></div>`); cam.append(el.wd);
        const add = h => { const e = E.el(h); el.wd.append(e); return e };
        // ---- spine: rail + gold progress fill + 6 stations (ring + chip)
        el.rail = add(`<div data-asset="spine" class="abs" style="left:${RX - 2}px;top:0;width:4px;height:1920px;background:rgba(255,255,255,.13)"></div>`);
        el.fill = add(`<div class="abs" style="left:${RX - 2}px;top:0;width:4px;height:0;background:linear-gradient(180deg,rgba(244,205,85,.15),${GOLD})"></div>`);
        el.trail = [0, 1, 2].map(i => add(`<div class="abs" style="left:${RX - 2 + (i - 1) * 9}px;top:0;width:3px;height:0;background:repeating-linear-gradient(180deg,${GOLD} 0 8px,transparent 8px 14px);opacity:0"></div>`));
        el.st = CH.map(([num, name], n) => {
          const ring = add(`<div class="abs" style="left:${RX - 21}px;top:0;width:42px;height:42px;border-radius:21px;box-sizing:border-box;border:3px solid rgba(255,255,255,.32);background:#0d0e11"></div>`);
          const chip = add(`<div data-asset="chapter-${n + 1}" class="abs" style="left:150px;top:0;height:54px;padding:0 24px 0 20px;border-radius:27px;display:flex;align-items:center;gap:14px;white-space:nowrap;background:rgba(255,255,255,.08);box-shadow:inset 0 0 0 1px rgba(255,255,255,.16),0 10px 30px rgba(0,0,0,.35)">
            ${num ? `<span style="font-size:${K.TAG}px;font-weight:650;color:${GOLD};letter-spacing:.04em">${num}</span>` : `<span style="width:12px;height:12px;border-radius:6px;background:${GOLD}"></span>`}
            <span style="font-size:${K.TAG}px;font-weight:600;color:#fff;letter-spacing:.01em">${name}</span></div>`);
          return { ring, chip };
        });

        // ---- chapter 01 / home: the Nifty line (red), its crack, a red glow
        const d = pts.map((q, i) => (i ? 'L' : 'M') + q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join(' ');
        el.c1 = add(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px">
          <div class="abs" style="left:${ex - 520}px;top:${ey - 360}px;width:1040px;height:720px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,59,48,.26),rgba(255,59,48,0))"></div>
          <svg data-asset="nifty-line" class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1400" viewBox="0 0 1080 1400">
            <path d="${d}" fill="none" stroke="rgba(255,59,48,.35)" stroke-width="22" stroke-linejoin="round" stroke-linecap="round" style="filter:blur(10px)"/>
            <path class="ln" d="${d}" fill="none" stroke="#ff4a3d" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>
            <path class="cr" d="M${ex} ${ey} L${ex + 10} ${ey + 34} L${ex - 4} ${ey + 56} L${ex + 14} ${ey + 96}" fill="none" stroke="#ff4a3d" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="120" stroke-dashoffset="120"/>
            <circle cx="${ex}" cy="${ey}" r="11" fill="#ff4a3d"/></svg></div>`);
        el.c1len = el.c1.querySelector('.ln').getTotalLength ? el.c1.querySelector('.ln').getTotalLength() : 1200;

        // ---- the diagram (chapters 02–05) — one group that only grows
        el.dg = add(`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:0 0"></div>`);
        const dga = h => { const e = E.el(h); el.dg.append(e); return e };
        el.gtag = dga(`<div data-asset="google-tag" class="abs" style="left:170px;top:796px;width:226px;height:76px;border-radius:20px;background:#fff;box-shadow:0 14px 34px rgba(0,0,0,.45)">
          <img src="${E.asset('assets/logo-google.png')}" style="position:absolute;left:24px;top:14px;width:178px;height:48px;object-fit:contain"></div>`);
        el.tiles = dga(`<div data-asset="share-tiles" class="abs" style="left:170px;top:900px;width:338px;height:128px"></div>`);
        el.tile = [...Array(10)].map((_, i) => {
          const e = E.el(`<div class="abs" style="left:${(i % 5) * 70}px;top:${Math.floor(i / 5) * 70}px;width:58px;height:58px;border-radius:14px;background:linear-gradient(160deg,#ffffff,#dfe5ee);box-shadow:0 8px 18px rgba(0,0,0,.4)">
            <div class="abs" style="left:14px;top:14px;width:30px;height:30px;border-radius:15px;background:conic-gradient(#4285F4 0 25%,#34A853 0 50%,#FBBC05 0 75%,#EA4335 0)"></div>
            <div class="abs" style="left:21px;top:21px;width:16px;height:16px;border-radius:8px;background:#eef1f6"></div></div>`);
          el.tiles.append(e); return e;
        });
        el.prail = dga(`<div data-asset="price-rail" class="abs" style="left:170px;top:1046px;width:350px;height:32px;transform-origin:0 50%">
          <div class="abs" style="left:0;top:14px;width:350px;height:4px;border-radius:2px;background:rgba(255,255,255,.75)"></div>
          ${[0, 1, 2, 3, 4].map(i => `<div class="abs" style="left:${i * 84}px;top:8px;width:2px;height:16px;background:rgba(255,255,255,.45)"></div>`).join('')}</div>`);
        el.usdBar = dga(`<div data-asset="usd-gain-bar" class="abs" style="left:170px;top:1098px;width:338px;height:30px;border-radius:8px;background:linear-gradient(90deg,#1f9d5c,${GREEN});transform-origin:0 50%"></div>`);
        el.inrBar = dga(`<div data-asset="inr-gain-bar" class="abs" style="left:170px;top:1142px;width:338px;height:30px;border-radius:8px;background:linear-gradient(90deg,#b8860b,${GOLD});transform-origin:0 50%"></div>`);
        el.inrLost = dga(`<div class="abs" style="left:${170 + 338 * 10.53 / 16.67}px;top:1142px;width:${338 * (1 - 10.53 / 16.67)}px;height:30px;border-radius:8px;box-sizing:border-box;border:3px dashed ${RED}"></div>`);
        el.ghUsd = dga(`<div class="abs" style="left:524px;top:1094px;font-size:30px;font-weight:600;color:${GREEN};white-space:nowrap">$ ${fig('usd').display}</div>`);
        // ₹ side: a tray, the paid stack (₹2,28,000), the dotted old-rate outline (₹2,66,000) and the new stack (₹2,52,000) — heights to scale
        const NOTE = (w, n, col) => [...Array(n)].map((_, i) => `<div class="abs nt" style="left:0;bottom:${i * 15.2}px;width:${w}px;height:13px;border-radius:3px;background:${col};box-shadow:0 1px 0 rgba(0,0,0,.35)"></div>`).join('');
        el.tray = dga(`<div data-asset="stack-tray" class="abs" style="left:570px;top:1440px;width:310px;height:16px;border-radius:8px;background:linear-gradient(180deg,rgba(255,255,255,.28),rgba(255,255,255,.08));transform-origin:50% 50%"></div>`);
        el.paid = dga(`<div data-asset="rupee-stack" class="abs" style="left:590px;top:${1440 - 182}px;width:110px;height:182px">${NOTE(110, 12, 'linear-gradient(90deg,#9aa58a,#c7cfb3 50%,#9aa58a)')}</div>`);
        el.ghPay = dga(`<div class="abs" style="left:560px;top:1210px;font-size:30px;font-weight:600;color:#fff;white-space:nowrap">${fig('pay').display}</div>`);
        el.outline = dga(`<div data-asset="old-rate-outline" class="abs" style="left:748px;top:${1440 - 213}px;width:114px;height:213px;border-radius:5px;box-sizing:border-box;border:3px dashed rgba(255,255,255,.55)"></div>`);
        el.gap = dga(`<div class="abs" style="left:750px;top:${1440 - 213}px;width:110px;height:11px;border-radius:3px;background:${RED}"></div>`);
        el.newSt = dga(`<div data-asset="rupee-stack-new" class="abs" style="left:750px;top:${1440 - 202}px;width:110px;height:202px">${NOTE(110, 13, `linear-gradient(90deg,#b8962e,${GOLD} 50%,#b8962e)`)}</div>`);
        el.newNotes = [...el.newSt.querySelectorAll('.nt')]; el.paidNotes = [...el.paid.querySelectorAll('.nt')];
        el.pour = [...Array(6)].map(() => dga(`<div class="abs" style="left:0;top:0;width:18px;height:18px;border-radius:9px;background:${GOLD};box-shadow:0 0 12px rgba(244,205,85,.7)"></div>`));
        // fx balance: post + beam (rotates on 'stronger') + two pans that hang plumb
        el.bal = dga(`<div data-asset="fx-balance" class="abs" style="left:560px;top:800px;width:320px;height:230px">
          <div class="abs" style="left:156px;top:30px;width:8px;height:196px;border-radius:4px;background:linear-gradient(180deg,#e8e2d4,#8c877c)"></div>
          <div class="abs" style="left:120px;top:222px;width:80px;height:8px;border-radius:4px;background:#8c877c"></div>
          <div class="abs beam" style="left:20px;top:26px;width:280px;height:8px;border-radius:4px;background:#e8e2d4;transform-origin:140px 4px"></div>
          <div class="abs" style="left:150px;top:20px;width:20px;height:20px;border-radius:10px;background:${GOLD}"></div></div>`);
        el.beam = el.bal.querySelector('.beam');
        el.pans = [['$', 'dollar'], ['₹', 'rupee']].map(([, ic]) => {
          const e = E.el(`<div class="abs" style="left:0;top:0;width:90px;height:110px">
            <div class="abs" style="left:44px;top:0;width:2px;height:62px;background:rgba(232,226,212,.7)"></div>
            <div class="abs" style="left:0;top:62px;width:90px;height:16px;border-radius:0 0 45px 45px;background:linear-gradient(180deg,#e8e2d4,#a39e92)"></div>
            <div class="abs" style="left:21px;top:16px">${ICON[ic].replace('width="48" height="48"', 'width="48" height="48"')}</div></div>`);
          el.bal.append(e); return e;
        });
        // the price tag that clips onto the new stack (chapter 04) and the tax clock rim around it (chapter 05)
        el.ptag = dga(`<div data-asset="price-tag" class="abs" style="left:745px;top:1150px;width:150px;height:64px;transform-origin:0 50%">
          <svg class="abs" style="left:0;top:0;overflow:visible" width="150" height="64"><path d="M0 32 L26 4 H144 a6 6 0 0 1 6 6 V54 a6 6 0 0 1 -6 6 H26 Z" fill="#f1ede2"/><circle cx="26" cy="32" r="7" fill="#0b0c0f"/>
          <path d="M60 22 H124 M60 34 H110 M60 46 H96" stroke="${RED}" stroke-width="5" stroke-linecap="round"/></svg></div>`);
        el.clock = dga(`<svg data-asset="tax-clock" class="abs" style="left:${840 - 180}px;top:${1350 - 180}px;overflow:visible" width="360" height="360" viewBox="-180 -180 360 360">
          <circle r="140" fill="none" stroke="rgba(255,255,255,.14)" stroke-width="10"/>
          <circle class="rim" r="140" fill="none" stroke="${GOLD}" stroke-width="10" stroke-linecap="round" transform="rotate(-90)" stroke-dasharray="880" stroke-dashoffset="880"/>
          ${[...Array(12)].map((_, i) => `<rect x="-3" y="-158" width="6" height="16" rx="3" fill="rgba(255,255,255,.7)" transform="rotate(${i * 30})"/>`).join('')}
          <g class="hand"><rect x="-5" y="-118" width="10" height="118" rx="5" fill="#fff"/><circle r="12" fill="${GOLD}"/></g></svg>`);
        el.rim = el.clock.querySelector('.rim'); el.hand = el.clock.querySelector('.hand');

        // ---- right column (screen coordinates): SELL, empty buyers, slab ladder, salary slip, gain slice
        el.sell = add(`<div data-asset="sell-button" class="abs" style="left:728px;top:815px;width:159px;height:84px;border-radius:42px;background:linear-gradient(180deg,#ff6a5c,#e0392c);box-shadow:0 18px 40px rgba(224,57,44,.35),inset 0 1px 0 rgba(255,255,255,.35);display:flex;align-items:center;justify-content:center">
          <span style="font-size:${K.SUB}px;font-weight:650;color:#fff;letter-spacing:.06em">SELL</span></div>`);
        el.buyers = add(`<div data-asset="buyer-slots" class="abs" style="left:728px;top:915px;width:159px;height:222px"></div>`);
        el.slots = [0, 1, 2].map(i => { const e = E.el(`<div class="abs" style="left:0;top:${i * 78}px;width:159px;height:66px;border-radius:18px;box-sizing:border-box;border:3px dashed rgba(255,255,255,.5)">
            <svg class="abs" style="left:18px;top:11px" width="44" height="44" viewBox="0 0 44 44"><circle cx="22" cy="15" r="8" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="3"/><path d="M8 40 C8 28 36 28 36 40" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="3"/></svg></div>`);
          el.buyers.append(e); return e });
        el.slabTag = add(`<div class="abs" style="left:164px;top:1239px;font-size:${K.TAG}px;font-weight:600;letter-spacing:.12em;color:#fff;z-index:3;text-shadow:0 1px 2px rgba(0,0,0,.35);white-space:nowrap">SLAB RATE</div>`);
        el.ladder = add(`<div data-asset="tax-slabs" class="abs" style="left:150px;top:1230px;width:220px;height:224px"></div>`);
        const RUNG = ['rgba(150,146,138,.85)', 'rgba(186,181,170,.88)', 'rgba(222,216,203,.92)', 'linear-gradient(90deg,rgba(224,64,52,.95),rgba(255,106,92,.95))'];
        el.rungs = [0, 1, 2, 3].map(i => { const e = E.el(`<div class="abs" style="left:0;top:${180 - i * 60}px;width:${92 + i * 42}px;height:44px;border-radius:10px;background:${RUNG[i]};box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 8px 18px rgba(0,0,0,.4)"></div>`); el.ladder.append(e); return e });
        el.slipSh = add(`<div class="abs" style="left:150px;top:1222px;width:140px;height:18px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.6),rgba(0,0,0,0));transform-origin:50% 50%"></div>`);
        el.slip = add(`<div data-asset="salary-slip" class="abs" style="left:160px;top:1140px;width:120px;height:90px;border-radius:8px;background:#f4f1e8;box-shadow:0 12px 26px rgba(0,0,0,.45)">
          ${[0, 1, 2, 3].map(i => `<div class="abs" style="left:14px;top:${16 + i * 17}px;width:${i === 3 ? 44 : 92}px;height:6px;border-radius:3px;background:${i === 3 ? '#1e8e4e' : 'rgba(30,40,70,.28)'}"></div>`).join('')}</div>`);
        el.slice = add(`<div data-asset="gain-slice" class="abs" style="left:0;top:0;width:76px;height:44px;border-radius:8px;background:linear-gradient(180deg,${GOLD},#b8862a);box-shadow:0 10px 24px rgba(244,190,70,.35)"></div>`);

        // ---- readout heroes + tags
        el.hero = HER.map(h => {
          const tg = h.tag ? (h.right ? tagEl(h.tag, 0, 0, 'letter-spacing:.14em') : tagEl(h.tag, 172, 556)) : null;
          const v = E.el(`<div class="abs" style="left:166px;top:590px;font-size:${K.HERO}px;font-weight:600;letter-spacing:-.045em;line-height:1;color:${h.col};white-space:nowrap">${E.esc(h.f(1))}</div>`);
          el.wd.append(v); if (tg) el.wd.append(tg);
          return { v, tg };
        });

        // ---- recap rows (chapter 6) and the folded strip (home)
        el.rows = add(`<div data-asset="recap-list" class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>`);
        el.row = CH.map(([num, name, ic], i) => {
          const r = E.el(`<div class="abs" style="left:0;top:${ROWY[i] - 24}px;width:700px;height:48px">
            <div class="abs rg" style="left:${RX - 17}px;top:7px;width:34px;height:34px;border-radius:17px;box-sizing:border-box;border:3px solid rgba(255,255,255,.3);background:#0d0e11">
              <svg class="abs ck" style="left:5px;top:6px;opacity:0" width="18" height="16" viewBox="0 0 18 16"><path d="M2 8 L7 13 L16 3" fill="none" stroke="#0b0c0f" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
            <div class="abs" style="left:150px;top:0">${ICON[ic]}</div>
            <div class="abs nm" style="left:222px;top:8px;font-size:${K.TAG}px;font-weight:600;color:#fff;white-space:nowrap">${name}</div></div>`);
          el.rows.append(r); return { r, rg: r.querySelector('.rg'), ck: r.querySelector('.ck'), nm: r.querySelector('.nm') };
        });
        el.strip = add(`<div data-asset="recap-strip" class="abs" style="left:170px;top:1268px;width:690px;height:84px">
          <div class="abs" style="left:24px;top:40px;width:620px;height:4px;border-radius:2px;background:linear-gradient(90deg,rgba(244,205,85,.4),${GOLD})"></div>
          <div class="abs gl" style="left:24px;top:34px;width:110px;height:16px;border-radius:8px;opacity:0;background:radial-gradient(closest-side,rgba(255,244,200,.95),rgba(255,244,200,0))"></div>
          ${CH.slice(0, 5).map(([, , ic], i) => `<div class="abs" style="left:${i * 150}px;top:0;width:84px;height:84px;border-radius:24px;background:#16171b;box-shadow:inset 0 0 0 2px rgba(244,205,85,.55),0 10px 24px rgba(0,0,0,.45)">
            <div class="abs" style="left:18px;top:18px">${ICON[ic]}</div>
            <div class="abs" style="left:60px;top:-10px;width:30px;height:30px;border-radius:15px;background:${GOLD}"><svg class="abs" style="left:6px;top:7px" width="18" height="16" viewBox="0 0 18 16"><path d="M2 8 L7 13 L16 3" fill="none" stroke="#0b0c0f" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg></div></div>`).join('')}</div>`);
        el.share = add(`<div data-asset="share-arrow" class="abs" style="left:700px;top:870px;width:104px;height:104px;border-radius:30px;background:#ffffff;box-shadow:0 18px 40px rgba(0,0,0,.5)">
          <svg class="abs" style="left:22px;top:22px" width="60" height="60" viewBox="0 0 60 60"><path d="M8 50 C 10 28 22 20 40 20" fill="none" stroke="#1a6cff" stroke-width="7" stroke-linecap="round"/><path d="M32 8 L48 20 L32 32" fill="none" stroke="#1a6cff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg></div>`);
        el.pulse = [0, 1].map(() => add(`<div class="abs" style="left:0;top:0;width:200px;height:200px;border-radius:50%;box-sizing:border-box;border:4px solid ${GOLD};opacity:0;box-shadow:0 0 24px rgba(244,205,85,.35)"></div>`));
        el.trailDots = [0, 1, 2, 3, 4].map(() => add(`<div class="abs" style="left:0;top:0;width:12px;height:12px;border-radius:6px;background:${GOLD}"></div>`));
        el.coin = K.coin(ctx.uid, 64); el.wd.append(el.coin.el);

        // tick times of the recap rows: when the running bead reaches each row (sampled once, pure)
        el.gl = el.strip.querySelector('.gl');
        el.tfill = el.tile.map(tl => { const f = E.el(`<div class="abs" style="left:8px;right:8px;bottom:5px;height:5px;border-radius:3px;background:${GOLD};transform-origin:0 50%;transform:scaleX(0)"></div>`); tl.append(f); return f });
        el.tick = ROWY.map(y => { for (let t = A.run0; t <= A.run1 + 0.5; t += 0.005) if (host(t).y >= y - 2) return t; return A.run1 });
      },

      render(t) {
        const hid = W.hidden(t);
        const endK = eIO(P(t, END - 0.25, END + 0.12));                  // the world clears before the end card lands
        css(layer, { opacity: hid ? 0 : 1 - endK, filter: endK > 0 ? `blur(${endK * 12}px)` : 'none' });
        if (hid) return;
        // seg D (pacer v4-1): the home world keeps a ≈ 0.8 %/s push through the hand-off to the end card (origin mid-content)
        const pd = push(t, PD);
        css(el.wd, { transform: pd > 1 ? `translate(${(520 * (1 - pd)).toFixed(2)}px,${(1000 * (1 - pd)).toFixed(2)}px) scale(${pd.toFixed(5)})` : 'none' });
        const H = host(t);
        const pre = t < A.home, rec = P(t, A.recap, A.recap + 0.4), fold = eIO(rec);

        // spine fill + trail
        const onRail = H.rail !== false && H.x <= RX + 1;
        css(el.fill, { height: `${(onRail ? H.y : SY).toFixed(1)}px` });
        const dropH = HO.find(h => t >= h && t < h + 0.45 && [A.h2, A.h4, A.recap].includes(h));
        el.trail.forEach((tr, i) => {
          if (dropH == null) { css(tr, { opacity: 0 }); return }
          const k = P(t, dropH, dropH + 0.4), y = lerp(SY, DROPY, DROP(P(t, dropH, dropH + 0.27)));
          css(tr, { opacity: (1 - eOut(k)) * .9, top: `${y - 150 - i * 20}px`, height: `${120 * (1 - eOut(k))}px` });
        });

        // stations
        el.st.forEach(({ ring, chip }, i) => {
          const n = i + 1, e = enterAt(n), y = ringY(n, t);
          const vis = e == null ? 1 : eOut(P(t, e + 0.2, e + 0.36));
          const act = e == null ? 1 : eOut(P(t, e + 0.33, e + 0.45));
          const chipK = e == null ? SNAP(P(t, 0, 0.3)) : SNAP(P(t, e + 0.33, e + 0.55));
          const homeGone = n < 6 && t >= A.home ? 0 : 1, x = exitAt(n);
          const gone = x == null ? 1 : 1 - eOut(P(t, x + 0.07, x + 0.27));   // the leaving chip clears before it reaches the headline
          css(ring, { top: `${y - 21}px`, opacity: vis * homeGone * (x == null ? 1 : 1 - eOut(P(t, x + 0.2, x + 0.4))), borderColor: act > .5 ? GOLD : 'rgba(255,255,255,.32)', background: act > .5 ? 'rgba(244,205,85,.22)' : '#0d0e11' });
          css(chip, { top: `${y - 27}px`, opacity: chipK * vis * homeGone * gone, filter: `blur(${(1 - chipK) * 8}px)`, transform: `translateX(${(1 - chipK) * -18}px)` });
        });

        // chapter 01 (frame 0) and its return (home)
        const c1out = EXIT(P(t, A.h2 + 0.07, A.h2 + 0.40)), c1in = eOut(P(t, A.home - 0.05, A.home + 0.35));
        const c1y = pre ? -1728 * c1out : 0;
        css(el.c1, { opacity: pre ? (c1out < 1 ? 1 : 0) : c1in, transform: `translateY(${c1y}px)` });
        css(el.c1.querySelector('.cr'), { strokeDashoffset: (120 * (1 - eOut(P(t, 0, 0.6)))).toFixed(1) });

        // ---- the diagram group: stepped zoom (spec x-sol (c) curve) → back → slide two-thirds left (ch04) → fold (recap)
        const z = Math.exp(Math.log(1.06) * ZOOM(P(t, A.zoom1, A.zoom1 + 0.8)) + Math.log(1.06) * ZOOM(P(t, A.zoom2, A.zoom2 + 0.8)));
        const r3 = 1 - eIO(P(t, A.h3, A.h3 + 0.5)), zs = Math.exp(Math.log(z) * r3);
        // seg B slow push (pacer v4-1, 0.8 %/s): right edge pinned at x 880 so nothing crosses the safe zone; the first push
        // hands over to the first stepped zoom (same curve, so the 'google' zoom lands on the old layout), the second is absorbed
        // by the ch04 re-centre
        const r1 = 1 - ZOOM(P(t, A.zoom1, A.zoom1 + 0.8));
        const pc = Math.exp(Math.log(push(t, P1)) * r1 * r3), pb = pc * push(t, P2), OX = 880, OY = 1100;
        // ch04 hand-off: one eased stepped zoom (spec (c) curve, ln-scale) re-centres the group to .81 (1.35 × the old .6):
        // diagram x 140–715, y 815–1350 under the readout; right column (SELL, buyers) at x 728–887, slabs bottom-left
        const k4 = ZOOM(P(t, A.h4 + 0.15, A.h4 + 0.85)), S4 = .81, TX4 = 140 - S4 * 170, TY4 = 815 - S4 * 796;
        const cx = 339, cy = 964;
        let tx = cx - zs * cx + zs * OX * (1 - pb), ty = cy - zs * cy + zs * OY * (1 - pb), sc = zs * pb;
        if (k4 > 0) { sc = Math.exp(lerp(Math.log(sc), Math.log(S4), k4)); tx = lerp(tx, TX4, k4); ty = lerp(ty, TY4, k4) }
        const p3 = push(t, P3);                                          // seg C: a gentler drift-in under the right column
        if (p3 > 1) { tx = 420 * (1 - p3) + p3 * tx; ty = 1080 * (1 - p3) + p3 * ty; sc *= p3 }
        const nudge = HO.reduce((s, h) => s - 22 * Math.sin(Math.PI * eIO(P(t, h + 0.27, h + 0.67))), 0);
        const fs = lerp(1, .55, fold);
        css(el.dg, { transform: `translate(${(tx * fs + (1 - fs) * 300).toFixed(2)}px,${(ty * fs + (1 - fs) * 880 + nudge).toFixed(2)}px) scale(${(sc * fs).toFixed(4)})`,
          opacity: pre ? 1 - fold : 0, filter: `blur(${fold * 12}px)` });

        // ch02 — Google, ten shares, the price rail, the ₹ you paid
        K.snapIn(el.gtag, t, A.logo, { dx: 40, s0: 1.08 });
        el.tile.forEach((e, i) => {
          const k = SNAP(P(t, A.tiles + i * 0.08, A.tiles + i * 0.08 + 0.24)), up = eBack(P(t, A.rise, A.rise + 0.35));
          const tb = TT[i] != null ? bump(t, TT[i], 0.32) : 0;          // tile-fill tick: the tile hops, its gold bar fills and stays
          css(e, { opacity: eOut(P(t, A.tiles + i * 0.08, A.tiles + i * 0.08 + 0.14)), filter: `blur(${(1 - k) * 8}px)`, transform: `translate(${(1 - k) * 60}px,${(-16 * up - 7 * tb).toFixed(2)}px) scale(${(lerp(1.1, 1, k) * (1 + .04 * tb)).toFixed(4)})` });
          css(el.tfill[i], { transform: `scaleX(${TT[i] != null ? TICK(P(t, TT[i], TT[i] + 0.2)).toFixed(4) : 0})` });
        });
        const rk = SNAP(P(t, A.rail, A.rail + 0.45));
        css(el.prail, { opacity: eOut(P(t, A.rail, A.rail + 0.15)), transform: `scaleX(${rk})` });
        K.snapIn(el.tray, t, A.tray, { dy: 20, s0: 1.04 });
        css(el.tiles, { opacity: eOut(P(t, A.tiles, A.tiles + 0.14)) });
        css(el.paid, { opacity: eOut(P(t, A.stack, A.stack + 0.12)) });
        css(el.newSt, { opacity: eOut(P(t, A.pour + 0.2, A.pour + 0.32)) });
        // stack tick (pacer v4-1): ≈ every 1.2 s in the 19–27 s explain the top notes hop and settle, the beam answers
        const sb = ST.reduce((s, x) => s + bump(t, x), 0), lift = i => (i === 0 ? 9 : i === 1 ? 4 : 0) * sb;
        el.paidNotes.forEach((e, i) => { const a = (i < 9 ? A.stack + i * 0.06 : A.rate + (i - 9) * 0.07), k = SNAP(P(t, a, a + 0.22)); css(e, { opacity: eOut(P(t, a, a + 0.12)), transform: `translateY(${((1 - k) * -60 - lift(el.paidNotes.length - 1 - i)).toFixed(2)}px)` }) });
        css(el.ghPay, { opacity: .7 * eOut(P(t, A.usd, A.usd + 0.3)) });
        // ch02 step 3 — $ gain bar; ch03 — the ₹ gain bar starts at the $ length and shrinks to scale on 'shrank'
        css(el.usdBar, { opacity: eOut(P(t, A.rise + 0.1, A.rise + 0.25)), transform: `scaleX(${SNAP(P(t, A.rise + 0.1, A.rise + 0.6))})` });
        const ib = SNAP(P(t, A.shrank - 0.35, A.shrank)), shr = eIO(P(t, A.shrank, A.shrank + 0.45));
        css(el.inrBar, { opacity: eOut(P(t, A.shrank - 0.35, A.shrank - 0.2)), transform: `scaleX(${ib * lerp(1, 10.53 / 16.67, shr)})` });
        css(el.inrLost, { opacity: shr });
        css(el.ghUsd, { opacity: lerp(.7, .45, eIO(P(t, A.h4, A.h4 + 0.4))) * eOut(P(t, A.but3, A.but3 + 0.3)) });
        // ch03 — the fx balance; the ₹ pan swings down on 'stronger' (one overshoot), nudges on 'ninety'
        K.snapIn(el.bal, t, A.bal, { dy: -40, s0: 1.03 });
        const ang = 11 * eBack(P(t, A.strong, A.strong + 0.5)) + 2.5 * Math.sin(Math.PI * eOut(P(t, A.ninety, A.ninety + 0.5))) + 0.9 * sb;
        css(el.beam, { transform: `rotate(${ang}deg)` });
        el.pans.forEach((pn, i) => {
          const a = ang * Math.PI / 180, dx = (i ? 140 : -140), px = 160 + dx * Math.cos(a), py = 30 + dx * Math.sin(a);
          const lift = i === 0 ? -8 * Math.sin(Math.PI * eOut(P(t, A.each, A.each + 0.4))) : 0;
          css(pn, { transform: `translate(${(px - 45).toFixed(1)}px,${(py + lift).toFixed(1)}px)` });
        });
        // ch03 step 5 — dollars pour through the balance into the new ₹ stack, which stops short of the old-rate outline
        el.pour.forEach((e, i) => {
          const a = A.pour + i * 0.1, k = eIO(P(t, a, a + 0.45));
          const [x, y] = qb([850, 905], [900, 1010], [805, 1250], k);
          css(e, { opacity: k > 0 && k < 1 ? 1 : 0, transform: `translate(${x - 9}px,${y - 9}px)` });
        });
        el.newNotes.forEach((e, i) => {
          const a = A.pour + 0.2 + i * 0.05, k = SNAP(P(t, a, a + 0.2)), j = 12 - i, cut = j < 3 && steps[j] ? SNAP(P(t, steps[j], steps[j] + 0.2)) : 0;
          css(e, { opacity: eOut(P(t, a, a + 0.12)) * (1 - cut), transform: `translate(${cut * 34}px,${((1 - k) * -50 - lift(12 - i)).toFixed(2)}px)` });
        });
        css(el.outline, { opacity: eOut(P(t, A.fewer, A.fewer + 0.25)) });
        css(el.gap, { opacity: eOut(P(t, A.fewer + 0.1, A.fewer + 0.35)) * (.6 + .4 * Math.sin(t * 6)) * (1 - eIO(P(t, A.h4, A.h4 + 0.4))) });
        // ch04 — price tag clips on and steps down with the stack
        const tk = SNAP(P(t, A.tag, A.tag + 0.24)), tstep = steps.reduce((s, x) => s + SNAP(P(t, x, x + 0.2)), 0);
        css(el.ptag, { opacity: eOut(P(t, A.tag, A.tag + 0.12)), transform: `translate(${(1 - tk) * 40}px,${(1 - tk) * -50 + tstep * 16}px) rotate(${-8 + 8 * tk}deg)`, filter: `blur(${(1 - tk) * 8}px)` });
        // ch05 — the clock rim draws around the stack; the hand sweeps toward 24 months
        css(el.clock, { opacity: eOut(P(t, A.clock, A.clock + 0.2)) });
        el.rim.setAttribute('stroke-dashoffset', (880 * (1 - DROP(P(t, A.clock, A.clock + 0.55)))).toFixed(1));
        el.hand.setAttribute('transform', `rotate(${(320 * eIO(P(t, A.two, A.taxes + 0.3))).toFixed(2)})`);

        // right column
        const colOut = pre ? 1 - fold : 0;
        K.snapIn(el.sell, t, A.sell, { s0: 1.12, dy: -20 });
        css(el.sell, { opacity: (+el.sell.style.opacity || 0) * lerp(1, .6, eIO(P(t, A.h5, A.h5 + 0.4))) * colOut });
        css(el.buyers, { opacity: eOut(P(t, A.buyers, A.buyers + 0.15)) * lerp(1, .6, eIO(P(t, A.ladder, A.ladder + 0.4))) * colOut });
        css(el.ladder, { opacity: eOut(P(t, A.ladder, A.ladder + 0.14)) });
        el.slots.forEach((e, i) => { const a = A.buyers + i * 0.1, k = SNAP(P(t, a, a + 0.3)); css(e, { opacity: eOut(P(t, a, a + 0.15)), clipPath: `inset(0 ${(100 * (1 - k)).toFixed(1)}% 0 0)` }) });
        el.rungs.forEach((e, i) => { const a = A.ladder + i * 0.08, k = SNAP(P(t, a, a + 0.26)); css(e, { opacity: eOut(P(t, a, a + 0.14)) * colOut, transform: `translateY(${(1 - k) * 60}px)` }) });
        const slk = K.snapIn(el.slip, t, A.slip, { dy: -70, s0: 1.06, dur: 0.3 });
        css(el.slip, { opacity: (+el.slip.style.opacity || 0) * colOut });
        css(el.slipSh, { opacity: slk * colOut, transform: `scaleX(${lerp(.45, 1, slk)})` });
        // the ₹ gain slice lifts from the new stack (where the scaled diagram puts it) onto the salary rung
        const sk = eIO(P(t, A.salary, A.salary + 0.5)), [sx, sy] = qb([420 + p3 * (654 - 420) - 38, 1080 + p3 * (1173 - 1080) - 22], [470, 990], [288, 1186], sk);
        css(el.slice, { opacity: eOut(P(t, A.salary - 0.05, A.salary + 0.1)) * colOut, transform: `translate(${sx.toFixed(1)}px,${sy.toFixed(1)}px) rotate(${-10 * (1 - sk)}deg)` });
        css(el.slabTag, { opacity: eOut(P(t, A.salary + 0.1, A.salary + 0.35)) * colOut, transform: `translateY(${(1 - eOut(P(t, A.salary + 0.1, A.salary + 0.35))) * 10}px)` });
        // seg C (pacer v4-1): the parked SELL tag, buyer cards, price tag, slabs and slip keep a slow drift/settle (never frozen);
        // separate `translate`/`rotate` properties so the eased entries above keep their own transform
        const TAU = 2 * Math.PI, dC = eIO(P(t, A.sell + 0.35, A.sell + 1.1)), sellDy = 5 * dC * Math.sin(TAU * (t - A.sell) / 2.7);
        css(el.sell, { translate: `0px ${sellDy.toFixed(2)}px` });
        css(el.buyers, { translate: `0px ${(4 * dC * Math.sin(TAU * (t - A.sell) / 2.7 - 0.9)).toFixed(2)}px` });
        el.slots.forEach((e, i) => css(e, { translate: `${(3 * dC * Math.sin(TAU * (t - A.buyers) / 2.1 + i * 1.3)).toFixed(2)}px 0px` }));
        css(el.ptag, { rotate: `${(1.6 * eIO(P(t, A.tag + 0.25, A.tag + 0.8)) * Math.sin(TAU * (t - A.tag) / 1.9)).toFixed(2)}deg` });
        el.rungs.forEach((e, i) => css(e, { translate: `${(4 * eIO(P(t, A.ladder + 0.4, A.ladder + 1.0)) * Math.sin(TAU * (t - A.ladder) / 2.4 + i * .8)).toFixed(2)}px 0px` }));
        css(el.slip, { rotate: `${(1.4 * eIO(P(t, A.slip + 0.3, A.slip + 0.9)) * Math.sin(TAU * (t - A.slip) / 2.2)).toFixed(2)}deg` });

        // readout heroes: one at a time, count up into place, leave on ease-in
        HER.forEach((h, i) => {
          const { v, tg } = el.hero[i];
          // a hero that replaces another waits for it to leave (0.2 s ease-in) — never two heroes stacked
          const ha = h.a < 0 ? h.a : h.a + (i > 0 && Math.abs(HER[i - 1].b - h.a) < 0.05 ? 0.16 : 0);
          const kin = ha < 0 ? 1 : SNAP(P(t, ha, ha + 0.3)), a = ha < 0 ? 1 : eOut(P(t, ha, ha + 0.18));
          const kout = i === 0 ? c1out : EXIT(P(t, h.b, h.b + 0.2)) + (i < 5 ? fold : 0);
          const o = Math.max(0, a * (1 - Math.min(1, kout)));
          const cnt = ha < 0 ? 1 : SNAP(P(t, ha, ha + 0.45));         // count-up on the entrance curve E.bez(.2,0,0,1) (transitioner v4-1, 13.47 s)
          v.textContent = h.f(cnt);
          const y = i === 0 ? -1728 * c1out : (1 - kin) * 18 - 16 * EXIT(P(t, h.b, h.b + 0.2));
          const g = i === 2 ? SH.reduce((s, x) => s + bump(t, x, 0.5), 0) : 0;   // the +16.7 % shimmers between the stack ticks
          css(v, { opacity: o, filter: `blur(${(1 - kin) * 10 + Math.min(1, kout) * 10}px)`, transform: `translateY(${y}px) scale(${(1 + .012 * g).toFixed(4)})`, transformOrigin: '0 60%',
            textShadow: g > 0.002 ? `0 0 ${(16 + 26 * g).toFixed(1)}px rgba(61,220,132,${(.5 * g).toFixed(3)})` : 'none' });
          if (tg) {
            if (h.right) css(tg, { left: `${166 + v.offsetWidth + 18}px`, top: `${590 + K.HERO * .66}px` });
            const off = h.tagOff ? lerp(1, .6, eIO(P(t, h.tagOff, h.tagOff + 0.3))) : 1, tk = ha < 0 ? 1 : eOut(P(t, ha + 0.08, ha + 0.3));
            css(tg, { opacity: o * off * tk, transform: `translateY(${y}px)` });
          }
        });

        // recap rows: dissolve in with the fold, ticks follow the running bead, the current row's name reads
        const rIn = eOut(P(t, A.recap + 0.13, A.recap + 0.4)), rOut = eIO(P(t, A.home - 0.4, A.home - 0.1));
        css(el.rows, { opacity: pre ? rIn * (1 - rOut) : 0, filter: `blur(${(1 - rIn) * 8}px)` });
        el.row.forEach((r, i) => {
          const tk2 = eOut(P(t, el.tick[i], el.tick[i] + 0.07));
          css(r.rg, { borderColor: tk2 > .5 ? GOLD : 'rgba(255,255,255,.3)', background: tk2 > .5 ? GOLD : '#0d0e11' });
          css(r.ck, { opacity: i < 5 ? tk2 : 0 });
          const cur = t >= el.tick[i] && (i === 5 || t < el.tick[i + 1]);
          css(r.nm, { opacity: cur ? 1 : .42 });
        });

        // home: the strip, the share arrow
        const hk = eOut(P(t, A.home, A.home + 0.4));
        css(el.strip, { opacity: pre ? 0 : hk, filter: `blur(${(1 - hk) * 8}px)` });
        const shk = SNAP(P(t, A.share, A.share + 0.26)), fbump = Math.sin(Math.PI * eOut(P(t, A.friend, A.friend + 0.35)));
        css(el.share, { opacity: eOut(P(t, A.share, A.share + 0.14)), transform: `translate(${(1 - shk) * 40}px,${(1 - shk) * 20}px) scale(${lerp(1.12, 1, shk) * (1 + .08 * fbump)})`, filter: `blur(${(1 - shk) * 8}px)` });

        // the host coin + its flight trail at frame 0
        const glint = Math.sin(Math.PI * eOut(P(t, A.glint, A.glint + 0.4)));
        // seg D glints (pacer v4-1): a light runs the recap strip on staggered gaps, the coin catches each one
        const gi = GL.filter(x => t >= x).length - 1, gk = gi >= 0 ? TICK(P(t, GL[gi], GL[gi] + 0.7)) : 0, cg = GL.reduce((s, x) => s + bump(t, x, 0.4), 0);
        css(el.gl, { opacity: gi >= 0 ? (.9 * Math.sin(Math.PI * gk)).toFixed(3) : 0, transform: `translateX(${(gk * 530).toFixed(1)}px)` });
        // the coin rides the SELL tag's drift while it sits on it; the seg-B push carries it while parked on the diagram
        const onSell = eIO(P(t, A.hop + 0.35, A.hop + 0.5)) * (1 - eIO(P(t, A.h5, A.h5 + 0.25)));
        const hx = OX + pc * (H.x - OX), hy = OY + pc * (H.y - OY) + sellDy * onSell;
        el.coin.set({ x: hx, y: hy, scale: H.s * pc * (1 + .06 * glint + .03 * cg), rot: H.rot, flip: H.flip || 0, from: H.from || 'R', to: H.to || H.from || 'R', shadowA: .6 });
        // ring pulses around the grown $ coin ('dollars' → 'say'), eased out, gone before it travels
        el.pulse.forEach((r, i) => {
          const a = A.flip + 0.35 + i * 0.6, k = P(t, a, a + 0.75), on = k > 0 && k < 1 && t < A.tiles;
          const R = (110 + 110 * eOut(k)) * (1 - eIO(P(t, A.tiles - 0.1, A.tiles + 0.2)));
          css(r, { opacity: on ? .85 * (1 - eIO(k)) : 0, width: `${2 * R}px`, height: `${2 * R}px`, transform: `translate(${(H.x - R).toFixed(1)}px,${(H.y - R).toFixed(1)}px)` });
        });
        el.trailDots.forEach((dt, i) => {
          if (t >= A.seat) { css(dt, { opacity: 0 }); return }
          const tt = Math.max(0, t - 0.05 * (i + 1)), Hh = host(tt);
          css(dt, { opacity: (1 - i / 5) * .8 * (1 - eOut(P(t, A.seat - 0.2, A.seat))), transform: `translate(${Hh.x - 6}px,${Hh.y - 6}px) scale(${1 - i * .15})` });
        });
      },
    };
  });
})();
