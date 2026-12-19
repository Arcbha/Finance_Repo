// @shot {"props": [], "anchors": ["in", "reports", "jensen", "china", "board", "investigation", "denies", "boardWords", "reason"]}
// WallCase — rows 6–11 (chapters 03 REPORTS and 04 BOARD): the wall dims, the camera eases right so the red tile sits
// left of frame, and the tile gathers cards on dashed tethers (tether draws 0.13 s, the card lands one frame later):
// REPORTED ALLEGATION on "reports", a CEO tag under the tile on "Jensen", INFO → CHINA? on "China" (the question mark
// keeps it an allegation), the board's card on "investigation", CHINA: DENIES on "denies", and the board's own words
// on "reason". Older cards dim, nothing is thrown away (T38). Zoom one way (out, 1.28 → 1.04).
'use strict';
E.shot('WallCase', ctx => {
  const { at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 19;
  const mod = {
    win: [T, N + 0.02],
    keys: [[T, 478, 878, 1.28], [T + 0.95, 640, 930, 1.10], [N, 650, 935, 1.04]],
    fast: [],
    events: [T, T + 0.3, T + 0.55, at.reports - 0.14, at.reports, at.reports + 0.36, at.jensen, at.jensen + 0.3, at.china - 0.4, at.china, at.china + 0.3,
      at.board, at.board + 0.2, at.board + 0.47, at.investigation - 0.14, at.investigation, at.investigation + 0.36, at.denies - 0.14, at.denies, at.denies + 0.25,
      at.boardWords - 0.1, at.boardWords, at.boardWords + 0.25, at.reason, at.reason + 0.34, at.reason + 1.1, at.reason + 1.9],
    build() { E.nv.ensure() }, render() {}, always(t) { E.nv.frame(t) },
  };
  E.nv.reg(ctx, mod, { ch3: T, reports: at.reports, jensen: at.jensen, china: at.china, ch4: at.board, investigation: at.investigation, denies: at.denies, boardWords: at.boardWords, reason: at.reason });
  return mod;
});
