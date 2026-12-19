// @shot {"props": [], "anchors": ["in", "absorb", "company"]}
// WallRecap — row 15, the recap (T37/T38): the host bead runs the rail back to 01 and sweeps all five stations, each
// chip turning into a green tick as it passes (decelerating, ref ig-DfKFK7RJdjl recap); the fund box shrinks to the
// right as THE FUND ▲ on "absorb"; on "company's" the red tile steps out of the fund to the left — ONE STOCK ▼.
'use strict';
E.shot('WallRecap', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 3.2;
  const mod = {
    win: [T, N + 0.02],
    keys: [[T, 478, 850, 1.02], [N, 478, 860, 1.05]],
    fast: [],
    events: [T, T + 0.25, T + 0.4, T + 0.62, T + 0.9, T + 1.3, T + 2.0, at.absorb, at.absorb + 0.3, at.company, at.company + 0.45, at.company + 0.9],
    build() { E.nv.ensure() }, render() {}, always(t) { E.nv.frame(t) },
  };
  E.nv.reg(ctx, mod, { recapIn: T, absorb: at.absorb, company: at.company });
  return mod;
});
