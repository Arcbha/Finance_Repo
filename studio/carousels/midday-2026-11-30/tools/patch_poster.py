from pathlib import Path
P = Path(__file__).resolve().parents[4] / "studio/posters/midday-2026-11-30-cover/poster.html"
s = P.read_text()
a = s.index(".tag{position:absolute;left:806px")
b = s.index("</style>")
css = (".tag{position:absolute;left:668px;top:430px;width:262px;height:112px;background:#FDEEF0;border-radius:4px;transform:rotate(-1.2deg);box-shadow:0 0 0 1px rgba(10,46,51,0.14)}\n"
       ".tag .t1{position:absolute;left:20px;top:12px;font-family:'Satoshi',Arial,sans-serif;font-weight:700;font-size:28px;line-height:1.1;color:#0A2E33;white-space:nowrap}\n"
       ".tag .t2{position:absolute;left:20px;top:68px;font-family:'Satoshi',Arial,sans-serif;font-weight:500;font-size:22px;line-height:1.2;color:#4A6468;white-space:nowrap}\n"
       ".tag .rule{position:absolute;left:20px;right:20px;top:54px;height:3px;background:#B8294A}\n")
s = s[:a] + css + s[b:]
a = s.index("  <!-- the hang tag on the strap")
b = s.index("</div>\n<script>")
html = ('  <!-- a flat customs label stuck on the bag: the shipment\'s own paperwork -->\n  <div class="tag" id="tag">\n'
        '    <div class="t1" data-t="object">Made in India</div>\n    <div class="rule"></div>\n    <div class="t2" data-t="object">Ship to: United States</div>\n  </div>\n')
s = s[:a] + html + s[b:]
# the string to the old hang tag
a = s.index("      <!-- the string from the near strap")
b = s.index("    </svg>", a)
s = s[:a] + s[b:]
for x, y in (("#FDEDE4", "#FDEEF0"), ("#F8E1D6", "#F9E0E6"), ("#C8372E", "#B8294A")):
    s = s.replace(x, y)
P.write_text(s)
