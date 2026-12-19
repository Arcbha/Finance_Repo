// @shot {"props": ["face", "dps", "pct", "issue", "stock", "nifty", "record", "faceLabel", "divLabel", "perLabel", "niftyLabel", "ipoLabel"], "optional": ["kinetic", "aroll", "explain"], "anchors": ["in", "but", "five", "face", "so", "seven", "share", "the", "stock", "pct", "ipo", "price", "end"]}
// LedgerPost — S2 explainer in a LEDGER-BOOK language (studio/design-languages.json "ledger-book"), owned by the
// explainer-director. The hook was a shadow (a number far bigger than what casts it); the explainer is the account book
// where that number is posted at its true size. THE TURN on "But": a coin rim irises in around the hook's last frame —
// the lamp-lit cloth with 140% over DIVIDEND is minted into a small brass coin in the theatre's dark; the moment it lands
// the sage ledger paper floods out from it (dark → light flip from the coin itself; no paper before the rim has closed). Then the ledger posts the sum: the coin is struck
// ₹5 (FACE VALUE), the coral 140% lifts off its rim into the multiplier row, a double rule is drawn, the ₹7 payout coin is
// struck 1.4× the ₹5 coin's diameter (140% made visible), RECORD DATE is rubber-stamped. "The stock…": the page turns at
// the spine onto graph-ruled paper; the ₹7 coin becomes the pen that draws the price line from IPO to the last close,
// +4.9% vs IPO is stamped whole, NIFTY is clipped on as a note, and the coin is squashed to its true height in rupees on
// that chart (₹7 = 0.4%). Exit: the coin pops back round and teeters on the line's end (mod.coinPose(t) for S3).
// Every figure is computed from prices.json (props are figures:/prices: refs) — never typed.
'use strict';
E.shot('LedgerPost', ctx => {
  const { props: p, at, cam } = ctx;
  const T = at.in, N = ctx.next ? ctx.next.at.in : at.end + 0.6;
  // tokens from color.json "explainer": ground #E6EDE4 / #D5E0D3 (sage ledger paper) · type #10201E · accent #FFB627 (the
  // marigold thread: brass coins, ₹7 payout; ink text on it, never gold text on paper) · counter #D2465E (the 140% shape
  // as it shrinks, then dims). #020A0B is the hook's shadow-black, kept only for the minted 140% / DIVIDEND.
  const C = { paper: '#E6EDE4', rule: '#D5E0D3', ink: '#10201E', inkRGB: '16,32,30', accent: '#FFB627', accentRGB: '255,182,39',
    counter: '#D2465E', counterRGB: '210,70,94', shadow: '#020A0B' };
  // curves (studio/easing-library.json): accel-push (iris closes), snap-land (rim lands), impact-pop (strikes), line-slide
  // (entries written), heavy-stop (the coral 140% lifts across), whip-wipe (page turn), edge-arrive (the pen run),
  // glide-settle (dims, settles), quick-standard (teeter)
  const accel = E.bez(.32, 0, .67, 0), land = E.bez(.08, .55, .2, 1), pop = E.bez(.34, 1.3, .64, 1), line = E.bez(.25, .8, .25, 1);
  const heavy = E.bez(.65, 0, .3, 1), whip = E.bez(.8, 0, .2, 1), edge = E.bez(.24, .26, .18, 1), glide = E.bez(.2, 0, 0, 1), quick = E.bez(.4, 0, .2, 1);
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) };
  const decay = (t, t0, tau) => t < t0 ? 0 : Math.exp(-(t - t0) / tau);
  const mix = (a, b, k) => { const A = a.match(/\w\w/g).map(h => parseInt(h, 16)), B = b.match(/\w\w/g).map(h => parseInt(h, 16)); return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * k)).join(',')})` };
  const HI = mix(C.accent, 'FFFFFF', 0.55), LO = mix(C.accent, C.ink, 0.5), MID = mix(C.accent, C.ink, 0.22);
  const AR = 'Archivo, "Space Grotesk", Inter, sans-serif', FR = 'Fraunces, "DM Serif Display", Georgia, serif';

  // ---- clock (every mark is a spoken word)
  const tBut = at.but, tIris = tBut + 0.1, tMint = tBut + 0.26, tFive = at.five, tFace = at.face, tSo = at.so, tSeven = at.seven;
  const tStamp = at.share - 0.3, tThe = at.the, tTurn = tThe + 0.42, tStock = at.stock, tPct = at.pct, tIpo = at.ipo, tPrice = at.price, tEnd = at.end;
  // fix loop 1 (pacer): uneven entries inside the holds. face 6.338 → its heading rule +0.30 → the coral 140% winds up +0.85
  // (just before it leaves on "so"); the pen dashes IPO → listing close in 0.30 s, rests on it, then runs the closes for
  // 0.55 s, so The · stock · listing · last close · +4.9% · (hold) · IPO step 0.26 / 0.30 / 0.55 / ~0.13 / 0.83 s.
  const tRule = tFace + 0.3, tWind = Math.min(tFace + 0.85, tSo - 0.18);
  const tRunA = tStock + 0.3, tRunB = tRunA + 0.08, tRun1 = Math.min(tRunB + 0.47, tPct - 0.05), tRound = Math.min(tEnd + 0.38, N - 0.2);
  // fix loop 1 (transitioner): no paper before the rim has closed. The theatre stays dark around the closing rim; when the
  // coin lands the sage paper floods out from it (quick-standard, 0.12 s, over the dark theatre, which stays underneath)
  const tPaper = tMint - 0.02, PAPER_D = 0.12;
  const STAKE = String((ctx.prev && ctx.prev.props && ctx.prev.props.stake) || p.divLabel);   // the hook's stake word, minted

  // ---- figures (computed, never typed)
  const rs = v => '₹' + Math.round(v).toLocaleString('en-IN');
  const FACE = rs(p.face.value), DPS = rs(p.dps.value), PCT = String(p.pct.display || p.pct.value + '%');
  const VS = (p.stock.last / p.issue.value - 1) * 100, VS_T = (VS >= 0 ? '+' : '−') + Math.abs(VS).toFixed(1) + '%';
  const YLD = (p.dps.value / p.stock.last * 100).toFixed(1) + '%';
  const NIF = E.fig(p.nifty), LAST = rs(p.stock.last), IPO = rs(p.issue.value);

  // ---- ledger layout (world px; the camera is identity through the turn)
  const CA = { x: 478, y: 700 }, RA = 210;                          // where the minted coin lands, big, for beat A
  const C1 = { x: 690, y: 500 }, R1 = 140;                          // the ₹5 coin posted in its row (on "so")
  const C2 = { x: 690, y: 992 }, R2 = R1 * (p.dps.value / p.face.value);   // the ₹7 coin: 140 % of the ₹5 coin's diameter
  const ROW_X = { x: 690, y: 712 }, SUM_Y = 776;
  // chart (page two): x by session, y by price; IPO issue is the first point (it is not a close, it is the reference)
  const pts = [{ v: p.issue.value }, ...p.stock.points.map(q => ({ v: q.close, d: q.date }))];
  const vmax = Math.max(...pts.map(q => q.v)), vmin = Math.min(...pts.map(q => q.v)), pad = 0.2 * (vmax - vmin);
  const LOV = vmin - pad, HIV = vmax + pad, YB = 1130, YH = 490, X0 = 150, X1 = 770;
  const yOf = v => YB - (v - LOV) / (HIV - LOV) * YH;
  const path = pts.map((q, i) => ({ x: X0 + i * (X1 - X0) / (pts.length - 1), y: yOf(q.v) }));
  const segL = path.slice(1).map((q, i) => Math.hypot(q.x - path[i].x, q.y - path[i].y)), LEN = segL.reduce((a, b) => a + b, 0);
  const along = s => { let i = 0; while (i < segL.length - 1 && s > segL[i]) { s -= segL[i]; i++ } const k = Math.min(1, s / segL[i]); return { x: E.lerp(path[i].x, path[i + 1].x, k), y: E.lerp(path[i].y, path[i + 1].y, k), i, k } };
  const runS = t => t < tRunA ? segL[0] * edge(E.P(t, tStock, tRunA)) : t < tRunB ? segL[0] : segL[0] + (LEN - segL[0]) * edge(E.P(t, tRunB, tRun1));
  const END = path[path.length - 1], YIPO = yOf(p.issue.value), SLAB = p.dps.value / (HIV - LOV) * YH;   // ₹7 in chart px
  const RC = 34;                                                    // the coin as the pen

  let cvB, divB, cvA, divA, leaf, obj, FIB, ready = false;
  const L = {};

  // fibre + foxing texture of the ledger paper, drawn once
  function fibre() {
    const cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1920; const g = cv.getContext('2d');
    for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${C.inkRGB},${0.035 + 0.05 * hash(i + 3)})`; g.fillRect(hash(i) * 1080, hash(i + 51) * 1920, 1 + 5 * hash(i + 7), 1) }
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(255,255,255,${0.12 * hash(i + 91)})`; g.fillRect(hash(i + 13) * 1080, hash(i + 17) * 1920, 3, 1) }
    return cv;
  }
  function paper(g, rows) {
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    const bg = g.createRadialGradient(560, 760, 120, 560, 860, 1350); bg.addColorStop(0, C.paper); bg.addColorStop(1, C.rule);
    g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920); g.drawImage(FIB, 0, 0);
    const gut = g.createLinearGradient(0, 0, 76, 0); gut.addColorStop(0, `rgba(${C.inkRGB},.2)`); gut.addColorStop(1, `rgba(${C.inkRGB},0)`);
    g.fillStyle = gut; g.fillRect(0, 0, 76, 1920);
    // the binding holes down the spine (the puppets' pierced lamp-holes, now the book's sewing)
    for (let y = 118; y < 1900; y += 96) { g.fillStyle = `rgba(${C.inkRGB},.42)`; g.beginPath(); g.arc(30, y, 5, 0, 6.283); g.fill(); g.fillStyle = 'rgba(255,255,255,.35)'; g.beginPath(); g.arc(31, y + 2, 2, 0, 6.283); g.fill() }
    rows(g);
  }
  // a brass coin: contact shadow, body, reeded edge, bead ring, a sheen that keeps travelling (the live element of every hold)
  function coin(g, x, y, r, t, face, al = 1, shadowK = 1, rot = 0, squash = null) {
    g.save(); g.globalAlpha = al;
    g.fillStyle = `rgba(${C.inkRGB},${0.2 * shadowK})`; g.filter = `blur(${(r * 0.07 + 2).toFixed(1)}px)`;
    g.beginPath(); g.ellipse(x + r * 0.05 * shadowK, y + r * 0.1 * shadowK, r, r * 0.97, 0, 0, 6.283); g.fill(); g.filter = 'none';
    g.translate(x, y); g.rotate(rot);
    if (squash) { g.beginPath(); g.roundRect(-squash.w / 2, -squash.h / 2, squash.w, squash.h, squash.rr) } else { g.beginPath(); g.arc(0, 0, r, 0, 6.283) }
    g.save(); g.clip();
    const b = g.createRadialGradient(-r * 0.38, -r * 0.42, r * 0.05, 0, 0, r * 1.05); b.addColorStop(0, HI); b.addColorStop(0.55, C.accent); b.addColorStop(1, MID);
    g.fillStyle = b; g.fillRect(-r * 1.2, -r * 1.2, r * 2.4, r * 2.4);
    if (!squash) {
      g.lineWidth = Math.max(1, r * 0.012);
      for (let i = 0; i < 150; i++) { const a = i / 150 * 6.283; g.strokeStyle = i % 2 ? `rgba(${C.inkRGB},.28)` : 'rgba(255,255,255,.35)'; g.beginPath(); g.moveTo(Math.cos(a) * r * 0.93, Math.sin(a) * r * 0.93); g.lineTo(Math.cos(a) * r, Math.sin(a) * r); g.stroke() }
      g.strokeStyle = LO; g.lineWidth = Math.max(1.2, r * 0.018); g.beginPath(); g.arc(0, 0, r * 0.9, 0, 6.283); g.stroke();
      g.fillStyle = `rgba(${C.inkRGB},.35)`;
      for (let i = 0; i < 64; i++) { const a = i / 64 * 6.283; g.beginPath(); g.arc(Math.cos(a) * r * 0.84, Math.sin(a) * r * 0.84, Math.max(0.8, r * 0.011), 0, 6.283); g.fill() }
    }
    face && face(g, r);
    const sx = ((t * 0.55) % 1.6 - 0.3) * 2 * r - r;                // sheen band crossing the coin every ~2.9 s
    const sh = g.createLinearGradient(sx - r * 0.5, -r, sx + r * 0.5, r); sh.addColorStop(0, 'rgba(255,255,255,0)'); sh.addColorStop(0.5, 'rgba(255,255,255,.32)'); sh.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = sh; g.fillRect(-r * 1.2, -r * 1.2, r * 2.4, r * 2.4);
    g.restore();
    g.strokeStyle = LO; g.lineWidth = Math.max(1, r * 0.02);
    if (squash) { g.beginPath(); g.roundRect(-squash.w / 2, -squash.h / 2, squash.w, squash.h, squash.rr); g.stroke() } else { g.beginPath(); g.arc(0, 0, r, 0, 6.283); g.stroke() }
    g.restore();
  }
  // text helpers: a string of width w (or font size fs) centred at (x, y) on its cap height
  function txt(g, s, x, y, o) {
    g.save(); g.font = o.font; if (o.stretch) g.fontStretch = o.stretch; g.textAlign = o.align || 'center'; g.textBaseline = 'alphabetic';
    let k = 1; const m = g.measureText(s); if (o.w) k = o.w / m.width;
    g.translate(x, y); g.scale(k, k); g.fillStyle = o.fill; g.globalAlpha *= (o.al ?? 1);
    g.fillText(s, 0, (m.actualBoundingBoxAscent - (m.actualBoundingBoxDescent || 0)) / 2); g.restore();
  }
  // ---- the coin faces
  const faceMint = (g, r) => {                                       // the hook's last frame, minted: 140% over DIVIDEND in shadow-black
    txt(g, PCT, 0, -r * 0.39, { font: `900 100px ${FR}`, w: r * 1.42, fill: C.shadow });
    txt(g, STAKE, 0, r * 0.4, { font: `900 100px ${FR}`, w: r * 1.42, fill: C.shadow });
  };
  const faceVal = (txtV, small, wind = 0) => (g, r) => {
    txt(g, txtV, 0, r * 0.1, { font: `800 100px ${AR}`, stretch: 'condensed', w: r * (txtV.length > 2 ? 1.25 : 1.05), fill: C.ink });
    if (small) { g.save(); g.translate(0, -r * 0.62); g.rotate(-0.12 * wind); txt(g, PCT, 0, 0, { font: `900 100px ${FR}`, w: r * 0.75 * (1 + 0.16 * wind), fill: C.counter, al: small }); g.restore() }
  };

  function init() {
    if (!document.fonts || !document.fonts.check(`800 100px ${AR}`) || !document.fonts.check(`900 100px ${FR}`)) return false;
    L.faceW = L.face.scrollWidth || 0;
    FIB = fibre();
    return (ready = true);
  }
  const lab = (html, x, y, extra = '') => E.el(`<div class="abs" style="left:${x}px;top:${y}px;font-family:Inter,sans-serif;font-weight:600;font-size:40px;line-height:1;letter-spacing:.05em;color:${C.ink};white-space:nowrap;opacity:0;${extra}">${html}</div>`);
  // an entry is written along its rule, left to right (clip), slightly soft while the ink is wet
  // fix loop 1 (critic: "DIVID" read clipped): an entry is inked whole — it soaks into the paper from a soft blot (blur,
  // a short sideways settle along its rule), never a partly written word or figure
  const post = (el, t, t0, d = 0.24, dim = 1) => { const k = line(E.P(t, t0, t0 + d)); E.css(el, { opacity: String(Math.min(1, k * 1.6) * dim), transform: `translateX(${((1 - k) * -14).toFixed(1)}px)`, filter: k < 1 ? `blur(${((1 - k) * 7).toFixed(1)}px)` : 'none' }) };

  return {
    z: 7,
    win: [T, N + 0.45],
    // one slow creep in after the turn (zoom never reverses); identity through the iris so the coin rim meets the hook
    keys: [[T, 478, 860, 1.0], [tMint + 0.04, 478, 860, 1.0], [N + 0.45, 486, 850, 1.045]],
    fast: [[tBut, tMint + 0.02], [tThe, tTurn]],
    events: [tBut, tIris, tMint, tPaper + PAPER_D, tMint + 0.45, tFive, tFive + 0.3, tFace, tRule, tWind, tSo, tSo + 0.25, tSeven, tSeven + 0.15, tSeven + 0.45,
      tStamp, tThe, tThe + 0.25, tStock, tRunA, tRun1, tPct - 0.03, tPct + 0.25,
      tIpo, tPrice, tPrice + 0.25, tRound, N],
    capModes: [[tMint + 0.02, N + 0.3, 'light']],   // the hook's dark span runs to N + 0.40 = the frame the paper floods the band
    build() {
      const can = (asset) => E.el(`<canvas class="abs" ${asset ? `data-asset="${asset}"` : ''} width="1080" height="1920" style="left:0;top:0;width:1080px;height:1920px"></canvas>`);
      cvB = can('ledger-chart-page'); divB = E.el('<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>');
      cvA = can('ledger-sum-page'); divA = E.el('<div class="abs" style="left:0;top:0;width:1080px;height:1920px"></div>');
      leaf = can(''); obj = can('payout-coin');
      // page one: the sum
      L.face = lab(E.esc(p.faceLabel), 110, 470);
      L.div = lab(E.esc(p.divLabel), 110, 958);
      L.per = lab(E.esc(p.perLabel), 110, 1028, `color:rgba(${C.inkRGB},.72)`);
      L.stamp = E.el(`<div class="abs" data-asset="record-stamp" style="left:100px;top:1166px;padding:9px 16px 8px;border:3px solid rgba(${C.inkRGB},.85);border-radius:6px;font-family:Inter,sans-serif;font-weight:600;font-size:39px;line-height:1;letter-spacing:.02em;color:rgba(${C.inkRGB},.88);white-space:nowrap;opacity:0;transform-origin:30% 50%">${E.esc(p.record.display)}</div>`);
      divA.append(L.face, L.div, L.per, L.stamp);
      L.faceW = 0;
      // page two: the price account
      L.ipo = lab(E.esc(`${p.ipoLabel} ${IPO}`), 120, YIPO + 16);
      L.last = lab(E.esc(LAST), 0, END.y - 20, 'width:722px;text-align:right;left:0');
      L.yld = lab(E.esc(`${DPS} = ${YLD}`), 0, END.y - SLAB - 78, 'width:730px;text-align:right;left:0');
      L.nif = E.el(`<div class="abs" data-asset="nifty-note" style="left:110px;top:296px;padding:10px 20px 9px 18px;border-radius:999px;background:rgba(${C.inkRGB},.07);border:2px solid rgba(${C.inkRGB},.38);font-family:Inter,sans-serif;font-weight:600;font-size:40px;line-height:1;letter-spacing:.04em;color:rgba(${C.inkRGB},.82);white-space:nowrap;opacity:0;transform-origin:0 50%">${E.esc(`${p.niftyLabel} ${NIF}`)}</div>`);
      divB.append(L.ipo, L.last, L.yld, L.nif);
      if (document.fonts && document.fonts.load) { document.fonts.load(`800 100px ${AR}`); document.fonts.load(`900 100px ${FR}`) }
      cam.append(cvB, divB, cvA, divA, leaf, obj);
    },
    always(t) {
      // the hook layer is shrunk into the coin only inside the turn; outside it, it is left exactly as the hook drew it
      const HL = ctx.prev && ctx.prev.layer;
      if (HL && !(t >= tBut && t < tMint + 0.1)) { HL.style.transform = ''; HL.style.transformOrigin = '' }
    },
    render(t) {
      if (!ready && !init()) return;
      const u = whip(E.P(t, tThe, tTurn));                            // page turn 0..1
      const showA = u < 1, showB = t >= tThe - 0.02;

      // ---------- THE TURN: a coin rim irises in on the hook's last frame (the hook layer shrinks inside it)
      const HL = ctx.prev && ctx.prev.layer, pose = ctx.prev && ctx.prev.mod.pose140 && ctx.prev.mod.pose140(t);
      let O = { x: 480, y: 762 };
      if (pose && ctx.prev.camAt) { const c = ctx.prev.camAt(t), s = E.toScr(c, pose.cx, pose.cy + 170); O = { x: s[0], y: s[1] } }
      const RMAX = Math.min(O.x, 1080 - O.x, O.y, 1920 - O.y);
      const k1 = accel(E.P(t, tBut, tIris)), k2 = land(E.P(t, tIris, tMint));
      const ringR = t < tBut ? 1e4 : k2 > 0 ? E.lerp(RMAX, RA, k2) : E.lerp(1500, RMAX, k1);
      const ringC = { x: E.lerp(O.x, CA.x, k2), y: E.lerp(O.y, CA.y, k2) };
      if (HL && t >= tBut && t < tMint + 0.1) {
        const s = k2 > 0 ? ringR / RMAX : 1;
        E.css(HL, { transformOrigin: `${O.x.toFixed(1)}px ${O.y.toFixed(1)}px`, transform: `translate(${(ringC.x - O.x).toFixed(2)}px,${(ringC.y - O.y).toFixed(2)}px) scale(${s.toFixed(4)})` });
      }
      // after it lands the coin rings once (a damped clink in its radius), then lies still on the paper
      const clink = t >= tMint ? 0.055 * Math.sin(6.283 * 7 * (t - tMint)) * decay(t, tMint, 0.09) : 0;
      const strike = t >= tFive ? 1 - 0.07 * (1 - pop(E.P(t, tFive, tFive + 0.14))) : 1;
      const kPost = heavy(E.P(t, tSo, tSo + 0.36));                     // on "so" the coin is posted into its ledger row
      const push = 1 + 0.012 * Math.max(0, Math.min(t, tSo) - tFace);     // fix loop 1 (pacer): the hold stays alive, 1.2 %/s
    const r1 = (t < tMint ? ringR : E.lerp(RA * push, R1, kPost) * (1 + clink)) * strike;
      const c1 = t < tMint ? ringC : { x: E.lerp(CA.x, C1.x, kPost), y: E.lerp(CA.y, C1.y, kPost) };
      const faceIn = E.P(t, tMint - 0.06, tMint + 0.01);                // my struck face takes over from the hook's pixels
      const dimA = glide(E.P(t, tSeven, tSeven + 0.4));                 // posted entries go to pencil once the total is struck

      // ---------- page one: sage paper with the hole the hook shows through
      if (showA) {
        cvA.style.display = t < tBut ? 'none' : 'block'; divA.style.display = 'block';   // before "But" the hook is the whole frame
        const g = cvA.getContext('2d');
        const kPaper = quick(E.P(t, tPaper, tPaper + PAPER_D));
        const theatre = () => {                                           // the hook's theatre, gone near-black, a lamp's warmth left by the coin
          const d = g.createRadialGradient(ringC.x, ringC.y, 60, ringC.x, ringC.y + 120, 1250);
          d.addColorStop(0, '#1B2A22'); d.addColorStop(0.45, '#0C1A18'); d.addColorStop(1, '#050E0E');
          g.fillStyle = d; g.fillRect(0, 0, 1080, 1920);
        };
        if (kPaper <= 0) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; theatre() }
        else paper(g, g => {
          // the ruling: feint lines drawn in by the ruling pen once the paper exists
          for (let i = 0, y = 290; y <= 1220; i++, y += 70) {
            const k = line(E.P(t, tMint + 0.03 + i * 0.022, tMint + 0.33 + i * 0.022)); if (k <= 0) continue;
            g.fillStyle = `rgba(${C.inkRGB},.11)`; g.fillRect(70, y, 940 * k, 1.6);
          }
          const km = line(E.P(t, tMint + 0.1, tMint + 0.5));
          g.fillStyle = `rgba(${C.inkRGB},.24)`; g.fillRect(92, 0, 1.6, 1920 * km); g.fillRect(99, 0, 1.6, 1920 * km);
          g.fillStyle = `rgba(${C.inkRGB},.09)`; g.fillRect(480, 290, 1.4, 930 * km);
          // the double rule of the total, drawn after the multiplier lands
          const kr = line(E.P(t, tSo + 0.2, tSo + 0.48));
          if (kr > 0) { g.fillStyle = C.ink; g.globalAlpha = 1 - 0.45 * dimA; g.fillRect(494, SUM_Y, 392 * kr, 3); g.fillRect(494, SUM_Y + 9, 392 * kr, 3); g.globalAlpha = 1 }
          // the FACE VALUE heading is ruled under on its own beat (+0.30 s after "face"): a bookkeeper's ink stroke
          const ku = line(E.P(t, tRule, tRule + 0.2));
          if (ku > 0 && L.faceW) { g.fillStyle = C.ink; g.globalAlpha = 1 - 0.55 * dimA; g.fillRect(110, 522, L.faceW * ku, 3.2); g.globalAlpha = 1 }
        });
        if (kPaper > 0 && kPaper < 1) {                                   // the flood front: soft-edged, racing out from the coin
          const Rf = E.lerp(RA * 0.9, 2300, kPaper);
          const m = g.createRadialGradient(CA.x, CA.y, Math.max(0, Rf - 340), CA.x, CA.y, Rf); m.addColorStop(0, 'rgba(0,0,0,1)'); m.addColorStop(1, 'rgba(0,0,0,0)');
          g.save(); g.globalCompositeOperation = 'destination-in'; g.fillStyle = m; g.fillRect(0, 0, 1080, 1920);
          g.globalCompositeOperation = 'destination-over'; theatre(); g.restore();
        }
        if (t >= tBut && t < tMint + 0.02) {                            // cut the iris: the hook layer shows through the closing rim
          g.save(); g.globalCompositeOperation = 'destination-out'; g.fillStyle = '#000'; g.beginPath(); g.arc(ringC.x, ringC.y, Math.max(1, ringR - 1), 0, 6.283); g.fill(); g.restore();
        }
        if (t >= tBut) {
          if (t < tMint) {                                              // the rim closing: a brass annulus with its reeding
            const w = Math.max(10, ringR * 0.1);
            // the rim sits on the inner edge of the hole: it hides the theatre's dark valance at the disc's top and foot
            g.save(); g.lineWidth = w; g.strokeStyle = MID; g.beginPath(); g.arc(ringC.x, ringC.y, ringR - w / 2, 0, 6.283); g.stroke();
            g.lineWidth = 2; g.strokeStyle = HI; g.beginPath(); g.arc(ringC.x, ringC.y, ringR - w + 1, 0, 6.283); g.stroke();
            g.strokeStyle = LO; g.lineWidth = 3; g.beginPath(); g.arc(ringC.x, ringC.y, ringR - 1, 0, 6.283); g.stroke(); g.restore();
            if (faceIn > 0) coin(g, c1.x, c1.y, r1, t, faceMint, faceIn, 0.6);
          } else {
            const al = 1 - 0.42 * dimA;
            // before the strike: the minted headline; on "five" the die strikes ₹5 and the 140% shrinks to the rim in coral
            const smallK = t < tSo + 0.08 ? glide(E.P(t, tFive, tFive + 0.18)) : 0;
            coin(g, c1.x, c1.y, r1, t, t < tFive ? faceMint : faceVal(FACE, smallK, pop(E.P(t, tWind, tWind + 0.16))), al, 1);
            if (t >= tFive && t < tFive + 0.2) {                        // the strike's flash ring on the paper
              const q = E.P(t, tFive, tFive + 0.2); g.strokeStyle = `rgba(255,255,255,${0.7 * (1 - q)})`; g.lineWidth = 6 * (1 - q) + 1;
              g.beginPath(); g.arc(c1.x, c1.y, r1 * (1 + 0.35 * q), 0, 6.283); g.stroke();
            }
          }
        }
        // the coral 140% leaves the coin's rim and becomes the multiplier row: × 140%
        if (t >= tSo + 0.08) {                                            // a reaction to the coin's post, 0.08 s behind it
          const k = heavy(E.P(t, tSo + 0.08, tSo + 0.44));
          const x = E.lerp(c1.x, ROW_X.x + 26, k), y = E.lerp(c1.y - r1 * 0.62, ROW_X.y, k), w = E.lerp(r1 * 0.75 * 1.16, 196, k);
          g.save(); g.globalAlpha = 1 - 0.5 * dimA;
          g.translate(x, y); g.rotate(-0.12 * (1 - k)); txt(g, PCT, 0, 0, { font: `900 100px ${FR}`, w, fill: C.counter }); g.setTransform(1, 0, 0, 1, 0, 0);
          if (k > 0.9) txt(g, '×', ROW_X.x - 108, ROW_X.y + 2, { font: `800 76px ${AR}`, stretch: 'condensed', fill: C.ink, al: (k - 0.9) * 10 });
          g.restore();
        }
        // page turn: page one shows only left of the turning leaf
        const xf = 1080 * (1 - u), clipR = Math.max(0, 2 * xf - 1080);
        const clip = u > 0 ? `inset(0 ${(1080 - clipR).toFixed(1)}px 0 0)` : 'none';
        cvA.style.clipPath = clip; divA.style.clipPath = clip;
        post(L.face, t, tFace, 0.24, 1 - 0.55 * dimA);
        post(L.div, t, tSeven + 0.08, 0.22);
        post(L.per, t, tSeven + 0.3, 0.2);
        const ks = E.P(t, tStamp, tStamp + 0.07), kp = pop(E.P(t, tStamp + 0.07, tStamp + 0.2));
        E.css(L.stamp, { opacity: String(t < tStamp ? 0 : 0.92), transform: `rotate(-3deg) scale(${(t < tStamp + 0.07 ? E.lerp(1.35, 0.97, accel(ks)) : E.lerp(0.97, 1, kp)).toFixed(3)})` });
      } else { cvA.style.display = 'none'; divA.style.display = 'none' }

      // ---------- page two: graph-ruled price account
      if (showB) {
        cvB.style.display = 'block'; divB.style.display = 'block';
        const g = cvB.getContext('2d');
        paper(g, g => {
          for (let x = 105, i = 0; x < 1020; x += 35, i++) { g.fillStyle = `rgba(${C.inkRGB},${i % 5 ? 0.05 : 0.1})`; g.fillRect(x, 250, 1.2, 1000) }
          for (let y = 250, i = 0; y <= 1250; y += 35, i++) { g.fillStyle = `rgba(${C.inkRGB},${i % 5 ? 0.05 : 0.1})`; g.fillRect(105, y, 910, 1.2) }
          g.fillStyle = `rgba(${C.inkRGB},.24)`; g.fillRect(92, 0, 1.6, 1920); g.fillRect(99, 0, 1.6, 1920);
          // the IPO reference: a dashed ink rule, drawn across as the pen sets down
          const kb = line(E.P(t, tStock - 0.05, tStock + 0.3));
          g.save(); g.strokeStyle = `rgba(${C.inkRGB},${0.6 - 0.25 * glide(E.P(t, tPrice, tPrice + 0.3))})`; g.lineWidth = 3; g.setLineDash([14, 10]);
          g.beginPath(); g.moveTo(120, YIPO); g.lineTo(120 + 750 * kb, YIPO); g.stroke(); g.restore();
          // the pen run: the ₹7 coin draws the price from IPO to the last close
          const s = runS(t), kRun = s / LEN, tip = along(s);
          if (t > tStock) {
            g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
            g.strokeStyle = C.ink; g.lineWidth = 6;
            g.beginPath(); g.moveTo(path[0].x, path[0].y);
            for (let i = 1; i <= tip.i; i++) g.lineTo(path[i].x, path[i].y);
            g.lineTo(tip.x, tip.y); if (tip.i === 0) g.setLineDash([1, 15]);
            g.stroke(); g.restore();
            if (tip.i > 0) { g.save(); g.strokeStyle = C.ink; g.lineWidth = 6; g.setLineDash([1, 15]); g.lineCap = 'round'; g.beginPath(); g.moveTo(path[0].x, path[0].y); g.lineTo(path[1].x, path[1].y); g.stroke(); g.restore() }
            const done = kRun >= 0.9999 ? path.length - 1 : tip.i + (tip.k >= 0.999 ? 1 : 0);          // each close gets its ink dot as the pen passes it
            for (let i = 1; i <= done; i++) { g.fillStyle = C.ink; g.beginPath(); g.arc(path[i].x, path[i].y, 7, 0, 6.283); g.fill() }
            g.fillStyle = `rgba(${C.inkRGB},.5)`; g.beginPath(); g.arc(path[0].x, path[0].y, 7, 0, 6.283); g.fill();
          }
          // +4.9% vs IPO: the measuring bracket from the last close down to the IPO rule, and the figure stamped whole
          if (t >= tPct - 0.03) {
            const kb2 = line(E.P(t, tPct, tPct + 0.2)), yb = E.lerp(END.y, YIPO, kb2);
            g.fillStyle = C.ink; g.fillRect(829, END.y, 3, yb - END.y); g.fillRect(814, END.y - 1.5, 33, 3); if (kb2 >= 1) g.fillRect(814, YIPO - 1.5, 33, 3);
            const kh = pop(E.P(t, tPct - 0.03, tPct + 0.17));             // impact-pop over 0.20 s: lands on the word, ~5 frames
            g.save(); g.translate(870, 560); g.scale(E.lerp(0.78, 1, kh), E.lerp(0.78, 1, kh));
            txt(g, VS_T, 0, -80, { font: `800 230px ${AR}`, stretch: 'condensed', fill: C.ink, align: 'right', al: Math.max(0, Math.min(1, kh)) });
            g.restore();
          }
        });
        post(L.ipo, t, tStock + 0.1, 0.22, 1 - 0.55 * glide(E.P(t, tPrice, tPrice + 0.3)));
        post(L.last, t, tRun1 - 0.02, 0.2, 1 - 0.55 * glide(E.P(t, tPrice, tPrice + 0.3)));
        post(L.yld, t, tPrice + 0.12, 0.22);
        const kn = pop(E.P(t, tIpo, tIpo + 0.16));
        E.css(L.nif, { opacity: String(t < tIpo ? 0 : 1), transform: `rotate(${E.lerp(-4, -1.5, kn).toFixed(2)}deg) scale(${E.lerp(0.86, 1, kn).toFixed(3)})` });
      } else { cvB.style.display = 'none'; divB.style.display = 'none' }

      // ---------- the turning leaf (its back, mirrored rules, the fold's shade) and its shadow on page two
      const lg = leaf.getContext('2d'); lg.setTransform(1, 0, 0, 1, 0, 0); lg.clearRect(0, 0, 1080, 1920);
      if (u > 0 && u < 1) {
        const xf = 1080 * (1 - u), x0 = Math.max(0, 2 * xf - 1080);
        const sh = lg.createLinearGradient(xf, 0, xf + 70, 0); sh.addColorStop(0, `rgba(${C.inkRGB},.22)`); sh.addColorStop(1, `rgba(${C.inkRGB},0)`);
        lg.fillStyle = sh; lg.fillRect(xf, 0, 70, 1920);
        const bk = lg.createLinearGradient(x0, 0, xf, 0); bk.addColorStop(0, C.rule); bk.addColorStop(0.8, C.paper); bk.addColorStop(1, mix(C.rule, C.ink, 0.12));
        lg.fillStyle = bk; lg.fillRect(x0, 0, xf - x0, 1920);
        lg.fillStyle = `rgba(${C.inkRGB},.07)`; for (let y = 290; y <= 1220; y += 70) lg.fillRect(x0, y, xf - x0, 1.6);
        lg.fillStyle = `rgba(${C.inkRGB},.25)`; lg.fillRect(xf - 1.5, 0, 1.5, 1920);
      }

      // ---------- the ₹7 payout coin (above both pages: it lifts off page one and becomes page two's pen)
      const og = obj.getContext('2d'); og.setTransform(1, 0, 0, 1, 0, 0); og.clearRect(0, 0, 1080, 1920);
      if (t >= tSeven) {
        const kIn = pop(E.P(t, tSeven, tSeven + 0.13));
        if (t < tThe) {
          const r = R2 * E.lerp(1.12, 1, kIn);
          coin(og, C2.x, C2.y, r, t, faceVal(DPS, 0), 1, 1);
          if (t < tSeven + 0.22) { const q = E.P(t, tSeven, tSeven + 0.22); og.strokeStyle = `rgba(255,255,255,${0.75 * (1 - q)})`; og.lineWidth = 7 * (1 - q) + 1; og.beginPath(); og.arc(C2.x, C2.y, R2 * (1 + 0.3 * q), 0, 6.283); og.stroke() }
        } else if (t < tStock) {
          const k = heavy(E.P(t, tThe, tStock)), lift = Math.sin(Math.PI * k);
          coin(og, E.lerp(C2.x, path[0].x, k), E.lerp(C2.y, path[0].y, k) - 70 * lift, E.lerp(R2, RC, k) * (1 + 0.06 * lift), t, faceVal(DPS, 0), 1, 1 + 1.6 * lift, -1.2 * k);
        } else if (t < tPrice) {
          const s = runS(t), tip = along(s);
          coin(og, tip.x, tip.y, RC, t, faceVal(DPS, 0), 1, 1, -1.2 + s / RC);
        } else {
          // the coin squashed to its true height on this chart: ₹7 of a ₹1,746 share; then round again, teetering on the end
          const kq = land(E.P(t, tPrice, tPrice + 0.22)), kr = pop(E.P(t, tRound, tRound + 0.18));
          const rot = -1.2 + LEN / RC;
          if (t < tRound) {
            const w = E.lerp(RC * 2, 56, kq), h = E.lerp(RC * 2, SLAB, kq);
            coin(og, END.x, E.lerp(END.y, END.y - SLAB / 2, kq), RC, t, kq < 0.5 ? faceVal(DPS, 0) : null, 1, 1 - 0.6 * kq, rot * (1 - kq), { w, h, rr: E.lerp(RC, 5, kq) });
          } else {
            const r = E.lerp(SLAB / 2, RC * 1.18, kr), teeter = 0.16 * Math.sin(6.283 * 1.4 * (t - tRound)) * decay(t, tRound + 0.1, 0.7) + 0.05 * quick(E.P(t, tRound, N));
            coin(og, END.x + Math.sin(teeter) * r, END.y - r * Math.cos(teeter), r, t, faceVal(DPS, 0), 1, 1, teeter);
          }
        }
      }
    },
    // exit pose for the setpiece-director: the ₹7 coin (world px; screen = E.toScr(ctx.camAt(t), x, y))
    coinPose(t) {
      if (t < tRound) return { x: END.x, y: END.y - SLAB / 2, r: RC, state: 'slab' };
      const kr = pop(E.P(t, tRound, tRound + 0.18)), r = E.lerp(SLAB / 2, RC * 1.18, kr);
      const teeter = 0.16 * Math.sin(6.283 * 1.4 * (t - tRound)) * decay(t, tRound + 0.1, 0.7) + 0.05 * quick(E.P(t, tRound, N));
      return { x: END.x + Math.sin(teeter) * r, y: END.y - r * Math.cos(teeter), r, rot: teeter, state: 'coin', lineEnd: { x: END.x, y: END.y } };
    },
    get elCoin() { return obj },
  };
});
