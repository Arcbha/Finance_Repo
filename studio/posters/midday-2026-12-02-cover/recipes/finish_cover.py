"""Finishes the chosen option a: concepts/a.html -> poster.html (asset paths fixed, ids for the loop, window.coverLoop for the one
loop shot at the end). Run: python3 studio/posters/midday-2026-12-02-cover/recipes/finish_cover.py"""
from pathlib import Path

D = Path(__file__).resolve().parent.parent
h = (D / "concepts" / "a.html").read_text().replace("../assets/", "assets/")
loop = """window.coverLoop = async (t) => {
  const s = Math.sin(Math.PI * 2 * t), e = (1 - Math.cos(Math.PI * 2 * t)) / 2;   // e: 0 -> 1 -> 0, t = 0 is the finished poster
  const r = document.getElementById('room');
  r.style.transformOrigin = '50% 70%';
  r.style.transform = `translate(${-70 * e}px, ${-90 * e}px) rotate(${-7 * e}deg) scale(${1 + .12 * e})`;
  document.getElementById('l2').style.transform = `translateX(${46 * s}px)`;
  document.getElementById('l1').style.transform = `translateX(${-36 * s}px)`;
};
</script>"""
i = h.rfind("</script>")
h = h[:i] + loop + h[i + len("</script>"):]
(D / "poster.html").write_text(h)
print("poster.html written")
