"""Two offline editorial plates. No image generation, logo recolouring or network."""
import math
import random
import re
from pathlib import Path

from PIL import Image, ImageDraw


def tickets(d):
    """Four equal payment slips, three linked by a single stamp colour."""
    ink, paper, pop = "#122F32", "#FFF2C9", "#DD4028"
    d.rectangle((0, 0, 1080, 550), "#F6AE23")
    for y in range(2, 550, 9):
        d.line((0,y,1080,y-130), fill="#F9BC37", width=3)
    d.polygon([(0, 348), (1080, 193), (1080, 550), (0, 550)], ink)
    for i in range(4):
        x, y = 152+256*i, 290-28*i
        angle = -.15 if i != 3 else .12
        def pt(a,b):
            return (x+a*math.cos(angle)-b*math.sin(angle), y+a*math.sin(angle)+b*math.cos(angle))
        def line(a,b,c,w):
            d.line([pt(*a),pt(*b)], fill=c,width=w)
        edge = [(-100,-180),(100,-180)] + [(100-j*10,178-(j%2)*12) for j in range(21)]
        d.polygon([pt(a+20,b+26) for a,b in edge], "#071D1F")
        d.polygon([pt(a,b) for a,b in edge], paper)
        for j in range(5):
            line((-73,-147+j*14),(-3+(j%3)*18,-147+j*14),ink,5)
            line((46,-147+j*14),(73,-147+j*14),ink,5)
        for j in range(32):
            line((-76+j*5,103),(-76+j*5,137),ink,(1,4,2,3,1)[j%5])
        c=pop if i<3 else ink
        ring=[pt(62*math.cos(t/30),10+62*math.sin(t/30)) for t in range(190)]
        d.line(ring,fill=c,width=9)
        d.line([pt(-36,8),pt(-9,36),pt(39,-23)],fill=c,width=15)
        if i<3:
            line((-69,84),(72,84),c,6)


def seat(d):
    """An empty chair at the head of a board table. No invented board count."""
    ink, cream, red = "#201C22", "#F3E4C7", "#C73220"
    d.rectangle((0,0,1080,550),cream)
    d.ellipse((404,-102,1020,514),red)
    for x in range(-350,420,12):
        d.line((x,0,x+315,550),fill="#D1BC9B",width=3)
    for x in (64,154,244):
        d.rectangle((x,0,x+18,412),ink)
    d.polygon([(411,416),(398,98),(425,64),(767,64),(794,98),(781,416)],ink)
    d.rounded_rectangle((427,85,763,402),radius=30,outline=cream,width=4)
    for y in range(110,380,9):
        d.line((445,y,750,y),fill="#493D3A",width=3)
    for x in range(467,750,64):
        for y in range(128,364,66):
            d.ellipse((x-4,y-4,x+4,y+4),cream)
    for x in (335,784):
        d.rounded_rectangle((x,308,x+72,435),radius=21,fill=ink,outline=cream,width=4)
    d.polygon([(0,430),(1080,355),(1080,550),(0,550)],ink)
    d.line((0,430,1080,355),cream,6)
    d.polygon([(400,508),(447,426),(726,409),(791,480)],cream)
    d.polygon([(726,409),(731,487),(791,480)],"#B49E84")
    for x in (118,937):
        d.line((x,495,565 if x<500 else 640,248),cream,10)
        d.line((x,495,565 if x<500 else 640,248),ink,5)
        d.ellipse((x-50,485,x+50,510),fill=ink,outline=cream,width=4)
        a=565 if x<500 else 640
        d.rounded_rectangle((a-14,218,a+14,265),radius=14,fill=ink,outline=cream,width=3)


def plate(names, color, path, kind):
    import marks
    assets = [marks.usable(n) for n in names]
    if not assets or not all(assets) or kind not in ("tickets","seat"):
        return False
    if kind == "tickets" and len(names)!=2 or kind == "seat" and len(names)!=1:
        return False
    ground = (((color.get("slides") or {}).get("1") or {}).get("palette") or {}).get("ground") or color.get("base") or "#FFFFFF"
    im = Image.new("RGB",(1080,1350),ground)
    panel = Image.new("RGB",(1080,550))
    d=ImageDraw.Draw(panel)
    (tickets if kind=="tickets" else seat)(d)
    rng=random.Random(42)
    for _ in range(13500):
        x,y=rng.randrange(1080),rng.randrange(550)
        d.point((x,y),tuple(min(255,max(0,c+rng.randint(-38,38))) for c in panel.getpixel((x,y))))
    im.paste(panel,(0,126 if kind == "tickets" else 681))
    for i,m in enumerate(assets):
        with Image.open(marks.SHELF/m["file"]) as src:
            icon=src.convert("RGBA")
            if m.get("box"):
                icon=icon.crop(m["box"])
            icon.thumbnail((230,70),Image.Resampling.LANCZOS)
            im.paste(icon,(775 if kind=="seat" else 840+88*i,28),icon)
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    im.save(path)
    return True


def eligible(head, held, stake, facts):
    if held and len(held)==2 and 74 <= sum(held.values()) <= 77 and re.search(r"(?i)\b(?:about|roughly|nearly|around) three in four\b",head) and re.search(r"(?i)\b(?:payments|transactions)\b",head):
        return "tickets"
    if stake and stake.get("open") and float(stake["now"])<50<float(stake["then"]) and re.search(r"(?i)\bmajority\b",head) and "%" not in head and re.search(r"(?i)\b(?:could|may|propos\w*|would|plans?|seeks?)\b",head):
        if any(f.get("status")=="OK" and f.get("id")==stake.get("fact") and re.search(r"(?i)\bboard\b", f["text"]) for f in facts):
            return "seat"
    return ""
