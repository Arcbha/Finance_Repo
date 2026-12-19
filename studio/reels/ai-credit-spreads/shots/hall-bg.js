// Background "hall-bokeh" — the reel never sits on a canvas: behind every card is the datacentre aisle, out of focus.
// LEDs become bokeh, the haze a soft glow; its light follows the story (calm green → the alarm's red after "ran" →
// split red / green on the payoff), so the headline and the end card hang inside the same world, lit by it.
'use strict';
E.background('hall-bokeh', {
  build(el) {
    const c = E.el(`<canvas width="1080" height="1920" style="position:absolute;left:0;top:0;width:1080px;height:1920px"></canvas>`);
    el.appendChild(c); el._g = c.getContext('2d');
  },
  render(el, t) {
    const g = el._g; if (!g || !E.hall) return;
    const s = E.hall.state(t);
    E.hall.soft(g, t, {
      cam: 0.14 * t, alarm: s.alarm, split: s.split, front: s.alarm > 0 ? -1 : 1e9, lights: 1 - 0.8 * s.alarm,
      beacon: 0.2 + 0.8 * Math.max(s.alarm, s.split), spin: s.alarm > 0 ? (t - s.quake) * 5.2 + 1.2 : null, haze: 1.1,
    });
    g.fillStyle = 'rgba(0,0,0,.22)'; g.fillRect(0, 0, 1080, 1920);   // a stop down, so the cards in front read
  },
});
