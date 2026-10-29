// @shot {"props": ["mode", "dates", "autumn", "meetings"], "anchors": ["in"]}
// MeetingHall — the signature set piece: the Fed's 2027 calendar as a marble hall at night. Eight backlit meeting
// panels stand in one-point perspective, January nearest, December at the far end, each lit from within; floor
// reflections, haze, a carved "2027" on the end wall. Time recedes into depth, so the camera dollies through the year.
//   mode "first":  panels ripple on → the autumn three warm → a brass bracket "one of these · not named yet" →
//                  an undated STRATEGY ONLY panel drops into the aisle → "no rate vote" prints. Dolly forward.
//   mode "return": the same hall, the camera backs away down the aisle until the year is small and far; the end
//                  wall's 2027 lights, eyebrow "Warsh's calendar". (Stage pull on the cut does the reveal.)
// anchors (first): in, autumn, eight, wont, vote, rates · (return): in, warsh, changes, year
'use strict';
E.shot('MeetingHall', ctx => {
  const { P, lerp } = E;
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4, ret = p.mode === 'return';
  const { hash, glow } = E.fed;
  const VPX = 540, VPY = 640, LV = [1.4, 1.9, 2.5, 3.3], ZEND = 4.3, ZTILE = 1.32;
  const panels = p.dates.map((d, i) => ({ ...d, i, X: i % 2 ? 300 : -300, z: LV[i >> 1], aut: p.autumn.includes(i) }));
  const A = k => at[k] ?? T + 1;
  let g, eyebrow, bracketLbl, tileTxt, yearLbl;

  const dolly = t => ret ? lerp(-0.05, -1.55, E.eIO(P(t, T - 0.1, N + 0.3))) : 0.3 * E.eIO(P(t, T - 0.2, N + 0.4));
  const proj = (X, Y, z, d) => { const s = 1 / Math.max(0.12, z - d); return [VPX + X * s, VPY + Y * s, s] };

  function slab(t, x, yb, w, h, s, lit, warm, lamp, lines) {
    const cool = [196, 222, 255], brass = [244, 208, 142], c = cool.map((v, j) => Math.round(lerp(v, brass[j], warm)));
    // haze spill + floor reflection
    glow(g, x, yb - h * .5, h * .95, `${c[0] - 70},${c[1] - 50},${c[2] - 20}`, .30 * lit);
    const rf = g.createLinearGradient(0, yb, 0, yb + h * .7); rf.addColorStop(0, `rgba(${c},${.26 * lit})`); rf.addColorStop(1, `rgba(${c},0)`);
    g.fillStyle = rf; g.fillRect(x - w / 2, yb + 2 * s, w, h * .7);
    // the slab: frosted glass lit from inside
    const gr = g.createLinearGradient(0, yb - h, 0, yb);
    gr.addColorStop(0, `rgba(${c},${.18 + .80 * lit})`); gr.addColorStop(1, `rgba(${c.map(v => v - 60)},${.14 + .72 * lit})`);
    g.fillStyle = gr; g.fillRect(x - w / 2, yb - h, w, h);
    g.strokeStyle = `rgba(255,255,255,${.25 + .45 * lit})`; g.lineWidth = Math.max(1, 2.2 * s); g.strokeRect(x - w / 2 + 12 * s, yb - h + 12 * s, w - 24 * s, h - 24 * s);
    // rate-vote lamp at the head of the panel
    const ly = yb - h + 44 * s;
    glow(g, x, ly, 46 * s, '255,255,255', .55 * lamp * lit);
    g.fillStyle = `rgba(${lamp > .5 ? '255,255,255' : '20,30,50'},${.35 + .6 * lit})`; g.beginPath(); g.arc(x, ly, 11 * s, 0, 6.283); g.fill();
    g.strokeStyle = `rgba(10,20,40,${.5 * lit + .2})`; g.lineWidth = Math.max(1, 2 * s); g.beginPath(); g.arc(x, ly, 11 * s, 0, 6.283); g.stroke();
    // lettering, dark ink on the lightbox
    g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    lines.forEach(([txt, wt, size, dy, a]) => {
      g.font = `${wt} ${size * s}px Inter`; g.letterSpacing = wt >= 600 ? `${size * s * .12}px` : `${-size * s * .03}px`;
      g.fillStyle = `rgba(8,16,34,${a * (.25 + .75 * lit)})`; g.fillText(txt, x, yb - h + dy * s);
    });
    g.letterSpacing = '0px';
  }

  return {
    win: [T - 0.05, N + 0.45],
    keys: ret ? [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.0]] : [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.05]],
    fast: [],
    events: ret ? [T, A('warsh'), A('changes'), A('year')] : [T, A('autumn'), A('eight'), A('wont'), A('vote'), A('rates')],
    capModes: [[T, N + 0.2, 'dark']],
    build() {
      [, g] = E.fed.canvas(cam);
      eyebrow = E.el(`<div class="abs" style="left:150px;width:657px;top:286px;text-align:center;font-weight:600;font-size:26px;letter-spacing:.16em;color:rgba(var(--onFieldRGB),.82)">${ret ? 'WARSH’S CALENDAR' : `FOMC · 2027 · ${E.esc(String(p.meetings.value))} MEETINGS`}</div>`);
      cam.append(eyebrow);
      tileTxt = E.el(`<div class="abs" style="left:0;top:0;width:320px;text-align:center"></div>`);
      cam.append(tileTxt);
      if (!ret) {
        bracketLbl = E.el(`<div class="abs" style="left:0;top:0;white-space:nowrap;font-weight:600;font-size:24px;letter-spacing:.14em;color:rgb(232,198,128);text-shadow:0 2px 14px rgba(0,0,0,.7)">ONE OF THESE · NOT NAMED YET</div>`);
        cam.append(bracketLbl);
      } else {
        yearLbl = E.el(`<div class="abs" style="left:150px;width:657px;top:332px;text-align:center;font-weight:450;font-size:30px;letter-spacing:.02em;color:rgba(var(--onFieldRGB),.66)">changes from autumn 2027</div>`);
        cam.append(yearLbl);
      }
    },
    render(t) {
      E.fed.pull(layer, t, T, N);
      const d = dolly(t);
      // ground: night marble hall, floor and ceiling converging on the vanishing point
      const bg = g.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, 'rgb(5,11,24)'); bg.addColorStop(.33, 'rgb(10,24,46)'); bg.addColorStop(.335, 'rgb(14,30,54)'); bg.addColorStop(1, 'rgb(2,6,13)');
      g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
      glow(g, VPX, VPY, 520, '90,140,230', .32);
      // floor joints (lines to the VP) + cross joints that slide toward camera with the dolly
      g.strokeStyle = 'rgba(150,190,240,.10)'; g.lineWidth = 1.5;
      for (let k = -7; k <= 7; k++) { g.beginPath(); g.moveTo(VPX, VPY); g.lineTo(VPX + k * 260, 1920); g.stroke() }
      for (let k = 0; k < 14; k++) { const z = 0.45 + k * 0.38 - ((d % 0.38) + 0.38) % 0.38; if (z - 0 < .2) continue; const y = VPY + 540 / z; if (y > 1920) continue; g.globalAlpha = Math.min(1, 1 / z); g.beginPath(); g.moveTo(0, y); g.lineTo(1080, y); g.stroke(); g.globalAlpha = 1 }
      // ceiling skylight strip
      for (let k = 0; k < 9; k++) { const z = 0.6 + k * 0.5 - ((d % 0.5) + 0.5) % 0.5, [, y, s] = proj(0, -620, z, 0); g.fillStyle = `rgba(170,205,255,${.10 * Math.min(1, s)})`; g.fillRect(VPX - 120 * s, y, 240 * s, 18 * s) }
      // end wall with the year carved in it
      { const [x, y, s] = proj(0, 0, ZEND, d), w = 1500 * s, h = 1180 * s;
        g.fillStyle = 'rgba(16,32,58,.9)'; g.fillRect(x - w / 2, y + 540 * s - h, w, h);
        const lit = ret ? E.eOut(P(t, A('year') - 0.1, A('year') + 0.6)) : 0.25 * (1 - 0.85 * E.eOut(P(t, A('wont') - 0.05, A('wont') + 0.4)));   // the carved year steps back while the bracket speaks
        g.font = `300 ${300 * s}px Inter`; g.textAlign = 'center'; g.letterSpacing = `${-9 * s}px`;
        glow(g, x, y - 40 * s, 420 * s, '232,198,128', .28 * lit);
        g.strokeStyle = `rgba(232,198,128,${.22 + .6 * lit})`; g.lineWidth = Math.max(1, 3 * s); g.strokeText('2027', x, y + 60 * s);
        g.fillStyle = `rgba(232,198,128,${.08 + .3 * lit})`; g.fillText('2027', x, y + 60 * s); g.letterSpacing = '0px'; }
      // panels + the strategy tile, far to near
      const items = panels.map(q => ({ ...q, zz: q.z })).concat(ret || t >= A('vote') - 0.4 ? [{ tile: true, zz: ZTILE }] : []);
      items.sort((a, b) => b.zz - a.zz);
      let box = null;
      for (const q of items) {
        if (q.zz - d < 0.3) continue;
        if (q.tile) {
          const k = ret ? 1 : E.eOut(P(t, A('vote') - 0.05, A('vote') + 0.45));
          const [x, yb, s] = proj(0, 400 - (1 - k) * 160, ZTILE, d), w = 320 * s, h = 300 * s;
          g.globalAlpha = k;
          slab(t, x, yb, w, h, s, .95, 1, ret ? 0 : 1 - E.P(t, A('rates'), A('rates') + 0.3), []);
          g.globalAlpha = 1;
          const sc = s;
          E.css(tileTxt, { left: `${x - 160}px`, top: `${yb - h + 84 * sc}px`, opacity: String(k * E.clamp((sc - 0.8) / 0.15)), transform: `scale(${sc})`, transformOrigin: '50% 0' });
          tileTxt.innerHTML = `<div style="font-weight:650;font-size:29px;letter-spacing:.08em;color:rgb(20,24,36)">STRATEGY ONLY</div>
            <div style="margin-top:14px;font-weight:500;font-size:26px;letter-spacing:.02em;color:rgba(20,24,36,${ret ? 1 : E.eOut(P(t, A('rates') - 0.05, A('rates') + 0.3))})">no rate vote · no statement</div>`;
          continue;
        }
        const [x, yb, s] = proj(q.X, 540, q.z, d), w = 250 * s, h = 440 * s;
        const lit = ret ? 1 : 0.12 + 0.88 * E.eOut(P(t, T + 0.15 + q.i * 0.09, T + 0.5 + q.i * 0.09));
        const warm = q.aut ? (ret ? .55 : 0.75 * E.eOut(P(t, A('autumn') - 0.05, A('autumn') + 0.5))) : 0;
        const lamp = q.aut && !ret ? 1 - 0.55 * E.eOut(P(t, A('rates') - 0.05, A('rates') + 0.35)) : 1;
        slab(t, x, yb, w, h, s, lit, warm, lamp, [[q.m, 650, 46, 128, 1], [q.d, 300, 74, 258, 1], ['RATE VOTE', 600, 22, 320, q.aut && !ret ? lamp : 0.9]]);
        if (q.aut) box = box ? [Math.min(box[0], x - w / 2), Math.min(box[1], yb - h), Math.max(box[2], x + w / 2)] : [x - w / 2, yb - h, x + w / 2];
      }
      // the brass bracket over the autumn three — the Fed hasn't said which one
      if (!ret && box) {
        const k = E.eOut(P(t, A('wont') - 0.05, A('wont') + 0.4)), y = box[1] - 26, x0 = box[0] - 8, x1 = box[2] + 8, xm = lerp(x0, x1, k);
        g.strokeStyle = `rgba(232,198,128,${.9 * k})`; g.lineWidth = 3; g.beginPath(); g.moveTo(x0, y + 18); g.lineTo(x0, y); g.lineTo(xm, y); if (k > .98) g.lineTo(x1, y + 18); g.stroke();
        E.css(bracketLbl, { left: `${Math.min(887 - 470, Math.max(70, (x0 + x1) / 2 - 235))}px`, top: `${Math.min(y - 48, 500)}px`, opacity: String(k), filter: `blur(${(1 - k) * 8}px)` });
      }
      E.fed.vignette(g, .6); E.fed.grain(g, t, .04);
      E.blurIn(eyebrow, t, ret ? A('warsh') : A('eight') - 0.05, .32, 0);
      if (ret) E.blurIn(yearLbl, t, A('changes'), .32, 0);
    },
  };
});
