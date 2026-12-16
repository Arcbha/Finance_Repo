import json, os
c = {
 "chosen_by": "colorist",
 "signals": {
  "move": "AJAX Engineering (AJAXENGG) hit ₹670 on Monday 14 Dec, about 10% above Friday's ₹609.05 close, out of a ₹511–635 box held since late April",
  "news": "a seven-month ceiling gives way; underneath, retail SLCM share 70.7% → 75.5% and Q2 profit +30.4% on ₹487 crore revenue",
  "brand": "no AJAX brand colour carried; logos never in the picture",
  "sector": "concrete equipment: the mixer drum, safety-yellow formwork, wet grey concrete, toy-army green",
  "moment": "midday deep dive; no clock world, no sun disc",
  "hook_word": "OUT / CRACKED: raspberry #9C0038 as type (6.5:1 on lemon, 7.6:1 on the step)",
  "editor_request": None
 },
 "seeds": {
  "from": "editor-art + library",
  "art": "bookmarks/20261130-173110-shots-34/01.jpg",
  "used": ["p0016", "p0010", "p0015"],
  "how": "Relationship from the bookmark: glossy green vinyl toys and an orange prop on an acid-yellow sweep. p0016 (pink-red · sun yellow · mint · blue · deep teal) gives the ground and the ink: #FFD166 pushed to acid lemon #FFE14D (the bookmark's yellow), #073B4C deepened and cooled to ink #0A2E3F (10.9:1). p0010 (indigo · plum · neon red · orange · amber) gives the spike and the drum: #9E0059/#FF0054 pulled to raspberry #9C0038 (the breakout, the tension word) and #FF5400 shifted to drum orange #FF5A1F (picture only). p0015 (forest · leaf · lime · cream · brick) gives the counter: #386641 cleared to toy-army green #17663A (the business that was quietly winning). Cream and brick dropped (cream trips the earth band). No seed has more than one token within ΔE 6."
 },
 "theme": "acid-lemon-ground-raspberry-breakout-toy-green-business",
 "accent": "#9C0038", "accent_type": "#9C0038",
 "counter": "#17663A",
 "drum": "#FF5A1F", "drum_type": "#FF5A1F",
 "gain": "#17663A", "loss": "#9C0038",
 "ground": ["#FFE14D", "#FFF3B0"], "ground_step": "#FFF3B0", "ground_mid": "#FFF3B0",
 "type": "#0A2E3F", "type_soft": "#2F4A57",
 "paper": "#FFFFFF", "ink": "#0A2E3F", "plate": "#FFFFFF", "plate_type": "#0A2E3F",
 "hairline": "rgba(10,46,63,0.18)", "scrim": "rgba(255,225,77,0.90)",
 "grade_vf": "eq=contrast=1.05:saturation=1.08:gamma=1.0,colorbalance=rs=0.004:gs=0.002:bs=-0.006:rh=0.004:bh=-0.006,noise=alls=3:allf=t",
 "brightness_band": "every page ground is light and saturated: acid lemon #FFE14D (L*90) and lemon step #FFF3B0 (L*95), both outside the earth band (chroma > 26) and never noir. No dark page, follow slide included. #0A2E3F is ink and plate only, never a ground.",
 "roles": {
  "raspberry #9C0038": "the breakout and the price: the tension word, ₹670, +10%, the broken ceiling ₹635, the 14 Dec date",
  "toy green #17663A": "the business that was quietly winning: 75.5% retail SLCM share, +480 bps, ₹50.9 crore profit, +30.4%",
  "ink #0A2E3F": "all type, rules, the box outline (₹511–635) in the renderer's furniture",
  "drum orange #FF5A1F": "the mixer drum in the picture; as type only on an ink #0A2E3F plate (5.0:1), never on lemon (2.4:1)",
  "lemon #FFE14D / #FFF3B0": "page grounds: the bookmark's acid-yellow sweep, and a softer step for data pages"
 },
 "fonts_note": "route a: display a fat brush/retro script or chunky rounded display echoing the toy packaging (Sol picks from engine/runtime/fonts/library.css, not used in the last 10 covers), body Inter · route c: display a heavy condensed grotesk (site signage, not stencil), body Inter. Not colours, recorded for Sol.",
 "cover": {
  "a": {"ground": "picture (acid-lemon seamless sweep, #FFE14D)", "headline": "#0A2E3F", "tension": "#9C0038", "sub": "#0A2E3F on a #FFFFFF plate", "drum": "#FF5A1F", "toy": "#17663A glossy vinyl", "chromeColors": {"wm": "#0A2E3F", "brand": "#9C0038", "swipe": "#0A2E3F"}, "note": "glossy vinyl toy self-loading mixer pushing out through the torn top corner of its own collectible box; type on the still upper sweep"},
  "c": {"ground": "photo (pale grey concrete slab and haze, lemon-painted formwork #FFE14D)", "headline": "#0A2E3F on a #FFE14D plate", "tension": "#9C0038", "sub": "#0A2E3F on a #FFFFFF plate", "drum": "#FF5A1F", "chromeColors": {"wm": "#0A2E3F", "brand": "#9C0038", "swipe": "#0A2E3F"}, "note": "real photo: wet concrete overflowing the top board of a lemon-painted formwork box as a mixer's chute keeps pouring"}
 },
 "explainer": {"ground": ["#FFE14D", "#FFF3B0"], "type": "#0A2E3F", "accent_role": "raspberry = the price breaking out", "counter_role": "green = the business underneath"},
 "slides": {}
}
notes = {
 "1": ("#FFE14D", "cover, see cover{} for per-option chrome"),
 "2": ("#FFF3B0", "payoff: ₹609.05 → ₹670, +10%, box ₹511–635 in ink outline, the break in raspberry"),
 "3": ("#FFE14D", "signature + follow: coverEcho; 70.7% → 75.5% green; follow footer in #9C0038, no arrow"),
 "4": ("#FFF3B0", "share: two bars 70.7% → 75.5%, +480 bps green"),
 "5": ("#FFE14D", "profit: ₹487 crore ink, ₹50.9 crore / +30.4% green"),
 "6": ("#FFF3B0", "timeline: 4 Dec interim CFO in ink, 14 Dec ceiling breaks in raspberry; no cause claimed"),
 "7": ("#FFE14D", "closing line; 'broke out' raspberry, 'didn't' ink"),
 "8": ("#FFF3B0", "solo follow; light ground, never a dark card"),
}
for k, (g, n) in notes.items():
    c["slides"][k] = {"palette": {"ground": g, "accent": "#9C0038"}, "ink": "#0A2E3F", "counter": "#17663A",
                      "chromeColors": {"wm": "#0A2E3F", "brand": "#9C0038", "swipe": "#2F4A57"}, "note": n}
for p in ["studio/carousels/midday-2026-12-14/color.json", "studio/posters/midday-2026-12-14-cover/color.json"]:
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(c, open(p, "w"), indent=1, ensure_ascii=False)
print("ok")
