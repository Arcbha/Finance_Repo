from pathlib import Path
p = Path(__file__).resolve().parents[1] / "build/slides.html"
s = p.read_text()
R = [
    ('<div class="abs" style="right:-170px;', '<div class="abs" data-t="object" data-bleed style="right:-170px;'),
    ('<svg class="abs" style="left:0;top:0" width="1080" height="1350" viewBox="0 0 1080 1350">\n    <defs>', '<svg class="abs" data-t="object" style="left:0;top:0" width="1080" height="1350" viewBox="0 0 1080 1350">\n    <defs>'),
    ('<svg class="abs" style="left:0;top:0" width="1080" height="1350" viewBox="0 0 1080 1350">\n    <line', '<svg class="abs" data-t="object" style="left:0;top:0" width="1080" height="1350" viewBox="0 0 1080 1350">\n    <line'),
    ('<div class="col" style="top:760px">\n    <div class="k" style="margin-bottom:20px">', '<div class="col" style="top:744px">\n    <div class="k" style="margin-bottom:28px">'),
    ('style="margin-bottom:24px;font-size:96px">Two prices', 'style="margin-bottom:32px;font-size:96px">Two prices'),
    ('<div style="margin-top:28px;font:700 28px/1.2', '<div style="margin-top:32px;font:700 28px/1.2'),
    ('<div style="width:936px;background:var(--paper)', '<div style="box-sizing:border-box;width:936px;background:var(--paper)'),
    ('padding-bottom:8px;border-bottom:3px solid var(--hl)">US tax', 'padding-bottom:20px;border-bottom:3px solid var(--hl);margin-bottom:12px">US tax'),
    ('class="tag${t[2]', 'data-t="object" class="tag${t[2]'),
    ('<div class="h" style="margin-bottom:28px">Read it', '<div class="h" style="margin-bottom:32px">Read it'),
]
for a, b in R:
    assert a in s, a
    s = s.replace(a, b)
p.write_text(s)
