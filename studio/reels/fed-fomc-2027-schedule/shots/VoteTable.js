// @shot {"props": ["date", "hold", "hike", "dissent"], "anchors": ["in"]}
// VoteTable — the October vote from above: the Fed's long boardroom table in the dark, walnut with a brass inlay, twelve
// voting seats each with a reading lamp pooling on the wood. The lamps wake round the table on "October"; on "two"
// two of them turn ember and the tally reads HOLD 10 · HIKE 2; the two names print on the wood beside their seats.
// (Seat positions are illustrative — the vote is the fact, not the seating plan.)
// props: date, hold / hike (tally strings, two sources in notes), dissent [{name, role}] × 2
// anchors: in, oct, two, names, wanted, hike
'use strict';
E.shot('VoteTable', ctx => {
  const { P, lerp, eOut, css, esc } = E;
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 4;
  const { glow } = E.fed, A = k => at[k] ?? T + 1;
  const CX = 478, CY = 880, RX = 190, RY = 330, SR = 78;
  const DIS = [2, 9];
  const seats = Array.from({ length: 12 }, (_, k) => { const th = k * Math.PI / 6; return { k, th, x: CX + (RX + SR) * Math.sin(th), y: CY - (RY + SR) * Math.cos(th), lx: CX + (RX - 40) * Math.sin(th), ly: CY - (RY - 40) * Math.cos(th) } });
  let g, eyebrow, holdEl, hikeEl, tags;

  return {
    win: [T - 0.05, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N + 0.4, 478, 860, 1.06]],
    fast: [],
    events: [T, A('oct'), A('two'), A('names'), A('wanted'), A('hike')],
    capModes: [[T, N + 0.2, 'dark']],
    build() {
      [, g] = E.fed.canvas(cam);
      eyebrow = E.el(`<div class="abs" style="left:126px;top:262px;font-weight:600;font-size:26px;letter-spacing:.16em;color:rgba(var(--onFieldRGB),.84)">${esc(p.date)} · FOMC RATE VOTE</div>`);
      holdEl = E.el(`<div class="abs" style="left:126px;top:304px;white-space:nowrap;font-weight:300;font-size:92px;letter-spacing:-.04em;line-height:1;color:var(--onField)">HOLD ${esc(p.hold)}</div>`);
      hikeEl = E.el(`<div class="abs" style="left:540px;top:304px;white-space:nowrap;font-weight:300;font-size:92px;letter-spacing:-.04em;line-height:1;color:var(--loss)">HIKE ${esc(p.hike)}</div>`);
      tags = p.dissent.map((d, j) => {
        const s = seats[DIS[j]], right = Math.sin(s.th) > 0;
        const el = E.el(`<div class="abs" style="${right ? `right:${1080 - (s.lx + 10)}px;text-align:right` : `left:${s.lx - 10}px`};top:${s.ly + 34}px;white-space:nowrap">
          <div style="font-weight:600;font-size:30px;letter-spacing:-.01em;color:var(--onField);text-shadow:0 2px 10px rgba(0,0,0,.7)">${esc(d.name)}</div>
          <div style="font-weight:500;font-size:22px;letter-spacing:.06em;color:rgba(var(--onFieldRGB),.72)">${esc(d.role)}</div>
          <div class="w" style="display:inline-block;margin-top:8px;padding:5px 12px;border-radius:999px;background:rgba(var(--lossRGB),.9);font-weight:600;font-size:22px;color:var(--onField)">wanted a ¼-pt hike</div></div>`);
        return el;
      });
      cam.append(eyebrow, holdEl, hikeEl, ...tags);
    },
    render(t) {
      E.fed.pull(layer, t, T, N);
      g.fillStyle = 'rgb(5,8,14)'; g.fillRect(0, 0, 1080, 1920);
      // carpet: deep federal blue with a faint woven diamond
      glow(g, CX, CY, 900, '30,60,120', .45);
      g.strokeStyle = 'rgba(140,170,220,.05)'; g.lineWidth = 2;
      for (let k = -20; k < 20; k++) { g.beginPath(); g.moveTo(k * 90, 0); g.lineTo(k * 90 + 1920 * .6, 1920); g.stroke(); g.beginPath(); g.moveTo(k * 90 + 1920 * .6, 0); g.lineTo(k * 90, 1920); g.stroke() }
      // chairs
      for (const s of seats) {
        g.save(); g.translate(s.x, s.y); g.rotate(s.th);
        g.fillStyle = 'rgba(0,0,0,.5)'; g.beginPath(); g.ellipse(6, 10, 52, 46, 0, 0, 6.283); g.fill();
        g.fillStyle = 'rgb(26,30,40)'; g.beginPath(); g.roundRect(-44, -34, 88, 74, 18); g.fill();
        g.fillStyle = 'rgb(40,46,60)'; g.beginPath(); g.roundRect(-44, 26, 88, 22, 10); g.fill();
        g.restore();
      }
      // the table: walnut, brass inlay, a long reflection
      g.save(); g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 50; g.shadowOffsetY = 24;
      const wood = g.createLinearGradient(CX - RX, 0, CX + RX, 0); wood.addColorStop(0, 'rgb(52,28,16)'); wood.addColorStop(.5, 'rgb(92,54,30)'); wood.addColorStop(1, 'rgb(48,26,14)');
      g.fillStyle = wood; g.beginPath(); g.ellipse(CX, CY, RX, RY, 0, 0, 6.283); g.fill(); g.restore();
      g.strokeStyle = 'rgba(214,178,106,.75)'; g.lineWidth = 3; g.beginPath(); g.ellipse(CX, CY, RX - 18, RY - 18, 0, 0, 6.283); g.stroke();
      g.strokeStyle = 'rgba(30,14,6,.35)'; g.lineWidth = 2; for (let k = -6; k <= 6; k++) { g.beginPath(); g.ellipse(CX + k * 9, CY, Math.max(4, RX - 40 - Math.abs(k) * 12), RY - 50, 0, -1.2, 1.2); g.stroke() }
      glow(g, CX - 40, CY - 120, 240, '255,226,180', .10);
      // lamps: wake round the table, two turn ember
      const two = eOut(P(t, A('two') - 0.05, A('two') + 0.35)), hk = eOut(P(t, A('hike') - 0.05, A('hike') + 0.3));
      for (const s of seats) {
        const on = eOut(P(t, A('oct') + s.k * 0.05, A('oct') + s.k * 0.05 + 0.3)), dis = DIS.includes(s.k) ? two : 0;
        const c = dis > .5 ? '255,110,80' : '225,236,255', a = on * (.5 + .25 * dis + .15 * hk * (dis > .5));
        glow(g, s.lx, s.ly, 92 + 30 * dis, c, a);
        g.fillStyle = `rgba(${c},${.25 + .75 * on})`; g.beginPath(); g.arc(s.lx, s.ly, 10, 0, 6.283); g.fill();
      }
      E.fed.vignette(g, .64); E.fed.grain(g, t, .04);
      E.blurIn(eyebrow, t, A('oct') - 0.05, .3, 0);
      E.blurIn(holdEl, t, A('oct') + 0.25, .32, 0);
      E.blurIn(hikeEl, t, A('two') - 0.02, .32, 0);
      tags.forEach((el, j) => { E.blurIn(el, t, A('names') + j * 0.25, .32, 0); const w = el.querySelector('.w'), k = eOut(P(t, A('wanted') + j * 0.12, A('wanted') + j * 0.12 + 0.3)); css(w, { opacity: String(k), filter: `blur(${(1 - k) * 6}px)` }) });
    },
  };
});
