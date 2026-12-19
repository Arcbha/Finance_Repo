// @shot {"props": [], "anchors": ["in", "or", "fund", "comment"]}
// WallCta — rows 17–18: the wall dims behind two objects — a single red tile (STOCK) and a small green box with one red
// tile in it (FUND) — with a question mark between them; COMMENT BELOW lands on "Comment" over a bobbing chevron.
'use strict';
E.shot('WallCta', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 2;
  const mod = {
    win: [T, N + 1.0],
    keys: [[T, 478, 880, 0.98], [N, 478, 880, 1.02]],
    fast: [],
    events: [T, T + 0.2, at.or, at.fund, at.fund + 0.14, at.comment, at.comment + 0.3],
    build() { E.nv.ensure() }, render() {}, always(t) { E.nv.frame(t) },
  };
  E.nv.reg(ctx, mod, { ctaIn: T, or: at.or, fundQ: at.fund, comment: at.comment });
  return mod;
});
