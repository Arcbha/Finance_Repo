// @shot {"props": ["title", "issuer", "shares", "price", "each", "pay", "stampLabel", "quota"], "anchors": ["in", "shares", "sharesEnd", "price", "priceEnd", "ril", "quota", "quotaEnd", "stamp"]}
// LotTicket — one tile flies out of the sliver and opens into a ticket: the retail lot. Twelve share tiles fill on
// "12 shares", the price prints line by line below the perforation and lands on the end of the spoken figure. Then a
// dashed "reserved" outline appears, the quota stamp hovers over it counting, and slams on "quota".
// props: title, issuer (micro-labels) · shares, price, each, quota (figures:KEY) · pay (micro) · stampLabel
'use strict';
E.shot('LotTicket', ctx => {
  const { props: p, at, cam, layer } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 6;
  const X = 110, Y = 340, W = 740, H = 720, PERF = 700;
  const FROM = { x: 877, y: 860 };                                   // the sliver tile it comes from
  let card, tiles = [], shareLbl, eachLbl, payLbl, price, ghost, ghostLbl, stamp, stampFig, cv, g;
  return {
    win: [T, N + 0.45],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.05]],
    fast: [[T, T + 0.45], [at.stamp - 0.12, at.stamp + 0.1]],
    events: [T, at.shares, at.sharesEnd, at.price, at.priceEnd, at.ril, at.quota, at.quotaEnd, at.stamp],
    build() {
      card = E.el(`<div class="abs surf" style="left:${X}px;top:${Y}px;width:${W}px;height:${H}px;border-radius:44px;transform-origin:0 0"></div>`);
      const mk = (h) => { const e = E.el(h); card.append(e); return e; };
      mk(`<div class="abs" style="left:50px;top:44px;color:var(--accentText);font-weight:600;font-size:24px;letter-spacing:.12em;text-transform:uppercase">${E.esc(p.title)}</div>`);
      mk(`<div class="abs" style="right:50px;top:44px;color:var(--sub);font-weight:600;font-size:24px;letter-spacing:.12em;text-transform:uppercase">${E.esc(p.issuer)}</div>`);
      const TS = 84, GAP = 20, gx = (W - (6 * TS + 5 * GAP)) / 2;
      for (let i = 0; i < 12; i++) {
        const c = i % 6, r = Math.floor(i / 6);
        tiles.push(mk(`<div class="abs" style="left:${gx + c * (TS + GAP)}px;top:${118 + r * (TS + GAP)}px;width:${TS}px;height:${TS}px;border-radius:16px;background:var(--track)"></div>`));
      }
      shareLbl = mk(`<div class="abs" style="left:${gx}px;top:340px;color:var(--ink);font-weight:550;font-size:44px;letter-spacing:-.02em"></div>`);
      eachLbl = mk(`<div class="abs" style="right:${gx}px;top:346px;color:var(--sub);font-weight:500;font-size:36px;letter-spacing:-.01em"></div>`);
      cv = E.el(`<canvas width="${W}" height="${H}" style="position:absolute;left:0;top:0"></canvas>`); card.append(cv); g = cv.getContext('2d');
      payLbl = mk(`<div class="abs" style="left:50px;top:${PERF - 260 + 20}px;color:var(--sub);font-weight:600;font-size:24px;letter-spacing:.12em;text-transform:uppercase">${E.esc(p.pay)}</div>`);
      price = mk(`<div class="abs d" style="left:44px;top:${PERF - 260 + 62}px;color:var(--ink);font-weight:450;font-size:168px;letter-spacing:-.045em;line-height:1;white-space:nowrap"></div>`);
      ghost = E.el(`<div class="abs" style="left:${X + W - 430}px;top:${Y + H - 40}px;width:400px;height:200px;border-radius:24px;border:3px dashed rgba(var(--accentRGB),.6);transform:rotate(-8deg)"></div>`);
      ghostLbl = E.el(`<div class="abs" style="left:0;top:66px;width:400px;text-align:center;color:var(--accentText);font-weight:600;font-size:26px;letter-spacing:.12em;text-transform:uppercase">${E.esc(p.stampLabel)}</div>`);
      ghost.append(ghostLbl);
      stamp = E.el(`<div class="abs" style="left:${X + W - 430}px;top:${Y + H - 40}px;width:400px;height:200px;border-radius:24px;border:7px solid var(--accent);color:var(--accent);text-align:center;transform:rotate(-8deg);box-sizing:border-box"></div>`);
      stamp.append(E.el(`<div style="margin-top:26px;font-weight:650;font-size:26px;letter-spacing:.12em;text-transform:uppercase">${E.esc(p.stampLabel)}</div>`));
      stampFig = E.el(`<div class="d" style="margin-top:6px;font-weight:600;font-size:76px;letter-spacing:-.035em;line-height:1"></div>`);
      stamp.append(stampFig);
      cam.append(card, ghost, stamp);
    },
    render(t) {
      // the tile becomes the ticket
      const k = E.eIO(E.P(t, T - 0.05, T + 0.5)), s = E.lerp(16 / W, 1, k);
      const x = E.lerp(FROM.x, X, k), y = E.lerp(FROM.y, Y, k);
      E.css(card, { transform: `translate(${x - X}px,${y - Y}px) scale(${s})`, opacity: E.P(t, T - 0.05, T + 0.1), borderRadius: `${E.lerp(200, 44, k)}px`, filter: `blur(${(1 - k) * 6}px)` });
      // perforation + notches
      g.clearRect(0, 0, W, H);
      g.save(); g.setLineDash([12, 12]); g.lineWidth = 3; g.strokeStyle = E.T.line || '#ecdfcf';
      g.beginPath(); g.moveTo(50, PERF - 280); g.lineTo(W - 50, PERF - 280); g.stroke(); g.restore();
      g.globalCompositeOperation = 'destination-out';
      [0, W].forEach(cx => { g.beginPath(); g.arc(cx, PERF - 280, 26, 0, 6.2832); g.fill(); });
      g.globalCompositeOperation = 'source-over';
      // twelve shares fill on "12 shares"
      tiles.forEach((el, i) => {
        const t0 = at.shares + (at.sharesEnd - at.shares) * i / 11, a = E.eOut(E.P(t, t0, t0 + 0.18));
        E.css(el, { background: a > 0.5 ? 'var(--accent)' : 'var(--track)', transform: `scale(${1 + 0.12 * Math.sin(Math.PI * a)})` });
      });
      E.blurIn(shareLbl, t, at.shares, .28, 10); shareLbl.textContent = E.figAny(p.shares, E.eOut(E.P(t, at.shares, at.sharesEnd)));
      E.blurIn(eachLbl, t, at.sharesEnd - 0.1, .3, 10); eachLbl.textContent = `× ${E.figAny(p.each, 1)}`;
      // the price prints: revealed top → bottom in four steps, counting
      E.blurIn(payLbl, t, at.price - 0.25, .28, 8);
      const pr = E.P(t, at.price - 0.05, at.priceEnd);
      price.textContent = E.figAny(p.price, E.eOut(pr));
      const steps = Math.min(1, Math.floor(pr * 4 + 1e-6) / 4 + E.P(t, at.priceEnd - 0.06, at.priceEnd) * 0.25);
      E.css(price, { clipPath: `inset(0 0 ${(1 - (pr > 0 ? Math.max(steps, 0.25) : 0)) * 100}% 0)`, opacity: pr > 0 ? 1 : 0 });
      // reserved outline, the hovering stamp, the slam
      const gh = E.eOut(E.P(t, at.ril, at.ril + 0.35)), sl = E.P(t, at.stamp - 0.12, at.stamp);
      E.css(ghost, { opacity: gh * (1 - sl), filter: `blur(${(1 - gh) * 10}px)` });
      const hv = E.eOut(E.P(t, at.quota - 0.1, at.quota + 0.3));
      const sc = E.lerp(1.45, 1.0, E.eExpIn ? E.eExpIn(sl) : sl * sl);
      stampFig.textContent = E.figAny(p.quota, E.eOut(E.P(t, at.quota, at.quotaEnd)));
      E.css(stamp, { opacity: hv * E.lerp(0.4, 0.94, sl), transform: `rotate(-8deg) scale(${sc})`, filter: `blur(${(1 - sl) * 3 + (1 - hv) * 10}px)`,
        boxShadow: sl < 1 ? `0 ${40 * (1 - sl)}px ${60 * (1 - sl)}px rgba(var(--shadowRGB, 60,30,10),${0.18 * (1 - sl)})` : 'none' });
      const out = E.P(t, N, N + 0.42);
      E.css(layer, { opacity: 1 - out, filter: `blur(${out * 16}px)` });
    },
  };
});
