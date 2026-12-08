import html
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

folder = Path(__file__).resolve().parents[1]
root = folder.parents[2]
build = folder / "build"
build.mkdir(exist_ok=True)
palette = json.loads((folder / "color.json").read_text())["slides"]
spec = json.loads((folder / "carousel.json").read_text())
headings = [
    "India cuts duty on eligible Scotch.", "A promise frees the cargo.", "Who still owes the bill?",
    "The cost reaches the blend.", "The bill depends on the rate.", "The bill is still open.",
    "The bill behind the blend.",
]
# Each tuple places a text block within the illustration's clear space.
blocks = {
    2: [(72,160,930,92,0,headings[0]), (700,408,310,56,2,"150% old duty"), (380,620,270,144,1,"75%"), (380,809,460,38,0,"Opening treaty duty"), (80,900,450,56,0,"40% by year ten"), (72,1010,930,36,0,"Bulk shipments are still under review."), (72,1115,930,40,0,"What did customs ease while it decides?")],
    3: [(72,160,930,90,0,headings[1]), (72,397,880,42,0,"India eased release of seized Scotch on 7 Dec. Importers can promise payment without a bank guarantee."), (72,1035,920,42,0,"Who still owes the bill?"), (81,1125,920,31,2,"Follow The Rupee Magazine for the costs behind Indian whisky.")],
    4: [(72,160,930,92,0,headings[2]), (72,930,275,42,0,"Temporary duty calculation"), (395,930,265,42,0,"Final customs decision"), (730,930,290,42,1,"Importer may owe extra duty and interest."), (72,1108,940,36,0,"Will customs count bulk Scotch as whisky or a blending ingredient?")],
    5: [(72,160,930,90,0,headings[3]), (72,397,570,39,0,"United Spirits Limited uses Scotch."), (72,770,936,40,0,"Allied Blenders and Distillers Limited told the exchange customs is probing bulk Scotch."), (72,925,936,43,2,"Extra duty leaves less profit per bottle."), (72,1030,936,34,0,"7 Dec NSE closes: UNITDSPR up 0.61%, ABDL down 1.89%."), (72,1110,930,35,0,"How far apart are the duties?")],
    6: [(72,160,930,92,0,headings[4]), (130,423,350,130,2,"₹150"), (600,423,360,130,1,"₹75"), (120,601,375,40,0,"Old duty on eligible Scotch"), (590,601,400,40,0,"Opening treaty duty"), (72,930,936,40,0,"Example on ₹100 of customs value, before other taxes. The final rate for disputed bulk Scotch is undecided."), (72,1120,936,38,0,"Where would a higher duty show up?")],
    7: [(72,160,936,92,0,headings[5]), (72,805,420,42,1,"Customs decides which category bulk Scotch falls under."), (553,805,454,42,0,"Whisky makers report what they pay for ingredients."), (72,1070,936,44,0,"A cleared Scotch shipment can still carry an open duty bill.")],
    8: [(90,246,900,108,0,headings[6]), (85,1011,910,62,1,"Follow The Rupee Magazine"), (110,1133,860,36,0,"See which import bills reach the bottling line.")],
}
pictures = {
    2: "A diagonal liquid gauge shows how far the treaty rates fall.",
    3: "The assessor returns a sealed guarantee envelope and retains the written promise.",
    4: "A release slip, open ledger and bill trace each stage of customs assessment.",
    5: "The overhead blending vat shows bulk Scotch entering the whisky blend.",
    6: "Two stacks of slips illustrate the two duties on the same customs value.",
    7: "The empty ledger row shows that the final bill is unsettled.",
    8: "A tied customs bill echoes the ingredient cost behind the blend.",
}
layouts = ["diagonal","full-bleed-caption","timeline-rail","annotated-object","split-horizontal","magazine-columns","centered-poster"]
kinds = ["data-art","character","steps","photo","versus","document"]
components = ["LOCK-IN","BODY 1","REHOOK 1","BODY 2","BODY 3","CLOSING","CTA"]
slots = ["data","signature-follow","explainer","wild","proof","explainer","end"]
motifs = ["ruler","figure","timeline","machine","split-screen","document","receipt"]
cites = ["F3","F1","F2","F4, F5, F7","F3, F6","F2, F4, F5","F4, F5"]
open_lines = {2: 6, 3: 2, 4: 4, 5: 5, 6: 6}

sections = []
slides = [spec["slides"][0]]
slides[0].update(palette=palette["1"]["palette"], chromeColors=palette["1"]["chromeColors"])
for number, items in blocks.items():
    index = number - 2
    colors = palette[str(number)]
    ground, accent = colors["palette"].values()
    ink, counter = colors["ink"], colors["counter"]
    src = folder / "assets" / "seedream" / ("slide-3-refined.png" if number == 3 else f"slide-{number}.png")
    assert src.is_file(), src
    text = [item[-1] for item in items]
    nodes = []
    for x, y, width, size, color, words in items:
        family = "Archivo" if "₹" in words else "Zodiak" if size >= 62 else "Satoshi"
        weight = 650 if size >= 62 else 600
        nodes.append(f'<p style="left:{x}px;top:{y}px;width:{width}px;font-family:{family},sans-serif;font-size:{size}px;font-weight:{weight};color:{[ink,accent,counter][color]}">{html.escape(words)}</p>')
    image_style = {
        7: "inset:370px 550px auto 72px;width:468px;height:364px",
        8: "inset:0;width:100%;height:100%",
    }.get(number, "inset:0;width:100%;height:100%")
    archive = ('<img class="archive" src="../assets/scotch-bond.jpg" alt="Scotch casks at Balgray Whisky Bond, Scotland">' if number == 7 else "")
    sections.append(f'<section id="s{number}" style="background:{ground};color:{ink}"><img style="{image_style}" src="../assets/seedream/{src.name}" alt="">{archive}<div class="scrim" style="--ground:{ground}"></div>{"".join(nodes)}</section>')
    frame = (build / f"slide-{number}.png").relative_to(root).as_posix()
    slide = dict(type="clip", src=frame, frame=0, copy=text, heading=headings[index], slot=slots[index], component=components[index], look=f"customs-{layouts[index]}", motif=motifs[index], layout=layouts[index], medium="editor-art", source=cites[index], cite=cites[index], art=pictures[number], artFact=pictures[number], seedreamAssets=[src.relative_to(root).as_posix()], palette=colors["palette"], chromeColors=colors["chromeColors"])
    if number < 8:
        slide["kind"] = kinds[index]
        slide["pays"] = ("Explains the rates the cover leaves open." if number == 2 else "Answers the preceding slide through the next stage of the shipment.")
    if number in open_lines:
        slide["openLine"] = text[open_lines[number]]
    if number == 2:
        slide.update(chartArea=.66, labels=text[1:5])
    if number == 3:
        slide.update(follow="own", followCarrier="Customs counter docket strip", textOn="scrim", coverEcho={"element":"Customs assessor","cover":"Seated and writing in a ledger","s3":"Standing, returning the guarantee envelope","context":"The guarantee is returned while customs retains the written promise"})
    if number == 5:
        slide.update(wild=True, labels=[text[4]], artFact=pictures[number])
    if number == 6:
        slide.update(chartArea=.58, labels=text[1:5])
    if number == 7:
        slide.update(closing=True, photo=(folder / "assets/scotch-bond.jpg").relative_to(root).as_posix())
    if number == 8:
        slide.update(type="end", clip={"src":frame,"frame":0}, line=text[0], cta=" ".join(text[1:]), follow="own")
        del slide["src"], slide["frame"]
    slides.append(slide)

spec.update(slides=slides, acronyms=["UNITDSPR","ABDL"], practical={"companies":["United Spirits Limited","Allied Blenders and Distillers Limited"],"effectSlide":5}, fonts={"head":"Zodiak","body":"Satoshi"}, supersample=2,
            structure={"HOOK":1, **{component:i for i,component in enumerate(components,2)}},
            insight={"line":blocks[3][1][-1], "slide":3},
            dinnerNumber={"text":"75%", "cite":"F3", "slide":2},
            rupeeMaths={"text":"₹100 of customs value", "slide":6},
            screenshot={"slide":6,"why":"Both duties are labelled with their shared customs value and assumptions."},
            artShelf={"bookmark":"20261128-191440-shots-23","why":"The artwork places the Scotch beside the assessor's still-open ledger."},
            editorOverrides={"coverOption":"Cover option a"})
(folder / "carousel.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n")
page = """<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="../../../../engine/runtime/fonts/library.css">
<style>
*{box-sizing:border-box}body{margin:0}
section{position:relative;width:1080px;height:1350px;overflow:hidden}
img,.scrim,p{position:absolute}
img{object-fit:cover}
.scrim{inset:0;background:linear-gradient(180deg,var(--ground),transparent 39%,transparent 58%,var(--ground));opacity:.91}
p{margin:0;line-height:1.1;text-wrap:balance;text-shadow:0 3px 12px #22110A}
#s8 p{text-align:center}
#s6 p:nth-child(n+6){background:rgba(34,17,10,.8);padding:8px 14px}
#s3 p:last-child{background:#22110A;padding:10px 16px;border-left:4px solid #9ED6CC;white-space:nowrap;text-wrap:nowrap}
#s7 .archive{inset:370px 72px auto 550px;width:468px;height:364px;object-position:50% 44%;filter:sepia(.25) brightness(.7)}
#s4 .scrim,#s5 .scrim{background:linear-gradient(180deg,var(--ground),transparent 38%,transparent 52%,var(--ground) 80%)}
#s6 .scrim{background:linear-gradient(180deg,var(--ground),transparent 25%,var(--ground) 41%,transparent 61%,var(--ground) 84%)}
#s8 .scrim{background:linear-gradient(180deg,var(--ground),transparent 36%,transparent 65%,var(--ground) 79%);opacity:.99}
</style>""" + "".join(sections)
page_path = build / "slides.html"
page_path.write_text(page)
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(args=["--no-sandbox"])
    tab = browser.new_page(viewport={"width":1080,"height":1350},device_scale_factor=2)
    tab.goto(page_path.as_uri())
    tab.evaluate("document.fonts.ready")
    for number in blocks:
        tab.locator(f"#s{number}").screenshot(path=build / f"slide-{number}.png")
