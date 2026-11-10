// @shot {"props": ["fig", "aroll", "kinetic"], "anchors": ["in", "amd", "your", "nasdaq", "fund", "it", "jumped", "thirteen", "percent"]}
// PingHook — amd-google-epyc-rally-b hook (design language: ui-world). A push notification drops onto a light-mode phone
// mid-flight at frame 0 (AMD +13.3%, bigger than the phone); a thumb tap opens YOUR Nasdaq 100 fund; the holdings build
// with the AMD row leading; one scroll and a push into the row; on "jumped" the row lifts off the list and its price steps
// once 449.04 → 508.58; on "thirteen" the gain chip leaves the phone and lands in front of it at hero size.
// The world lives in fundworld.js (shared with HostSlot).
'use strict';
E.shot('PingHook', ctx => {
  const { props: p, at } = ctx, T = at.in, N = ctx.next ? ctx.next.at.in : T + 5;
  E.FW.a1 = at;
  let fw;
  const a = at;
  return {
    z: 5,
    win: [T, N],
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.006]],
    events: [0, .1, .28, .36, .58, a.your - .27, a.your, a.your + .04, a.your + .22, a.your + .28, a.nasdaq, a.nasdaq + .14, a.nasdaq + .27,
      a.fund, a.fund + .07, a.fund + .1, a.fund + .16, a.fund + .24, a.fund + .37, a.fund + .44, a.it - .07, a.it + .05, a.it + .3,
      a.jumped, a.jumped + .08, a.jumped + .16, a.jumped + .3, a.thirteen - .16, a.thirteen, a.thirteen + .22, a.percent + .03],
    build() { fw = E.FW.build(p.fig) },
    render(t) { fw.attach(ctx.cam); fw.render(t) },
  };
});
