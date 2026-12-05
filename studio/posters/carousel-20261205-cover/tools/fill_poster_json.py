"""One-off: fill poster.json for the chosen option (a) of carousel-20261205-cover."""
import json

p = 'studio/posters/carousel-20261205-cover/poster.json'
d = json.load(open(p))
d.update({
    "title": "Jio Platforms’ $480 million software bet", "created": "2026-12-05", "mode": "learn",
    "references": ["bm-20261130-173110-shots-15"],
    "concepts": [{"id": "a",
                  "recipe": "editor-art reimagine: Real-ESRGAN ×4 → ×2, caricature faces painted in from photo references "
                            "(tools/caricature.py + tools/repaint_mukesh.py), jar labels relabelled in the art's own label grammar",
                  "ground": "ivory poster paper over the painted sky; sober, theatrical",
                  "display": "Fraunces 800 (opsz 144, SOFT 60, WONK 1)",
                  "focal": "the Mukesh Ambani showman holding up two jars of software",
                  "newMove": "caricature-painted-into-editor-art",
                  "why": "The editor's ringmaster ad already says 'look what I made'. Recast with the family that runs telecom and "
                         "retail and props that read made in Reliance, bound for US and Europe, it tells the deal in one glance."}],
    "moves": ["editor-art-reimagine", "upscale-x4-x2", "caricature-painted-into-editor-art", "relabelled-props",
              "poster-paper-header", "double-rule"],
    "newMove": "caricature-painted-into-editor-art",
    "fonts": {"display": "Fraunces", "body": "Satoshi"},
    "html": "poster.html",
    "facts": [
        {"text": "US$480 million combined initial capital; US$240 million each, 50:50 ownership",
         "cite": "Accenture newsroom 2 Dec 2026 + Jio Platforms NSE filing JPL 2 Dec 2026 (+ Mint 2 Dec)"},
        {"text": "First customers in the US and Europe", "cite": "Accenture newsroom 2 Dec 2026 + Economic Times 4 Dec 2026"},
        {"text": "Software built with Reliance group businesses (tested in Reliance)",
         "cite": "NSE filing JPL 2 Dec 2026 p.2 + Mint 2 Dec 2026"}],
    "credits": [
        {"what": "painted ringmaster artwork (editor bookmark bm-20261130-173110-shots-15)",
         "src": "studio/editor-assets/carousel-20261205/any-bm-20261130-173110-shots-15.jpg"},
        {"what": "Mukesh Ambani likeness reference (repainted)",
         "src": "https://commons.wikimedia.org/wiki/File:Shri_Mukesh_Ambani_on_25_October_2014.jpg"},
        {"what": "Akash Ambani likeness reference (repainted)",
         "src": "https://commons.wikimedia.org/wiki/File:Akash_Ambani_at_the_7th_Edition_of_the_India_Mobile_Congress_(IMC)_at_Bharat_Mandapam,_in_Pragati_Maidan,_New_Delhi.jpg"},
        {"what": "Isha Ambani likeness reference (repainted)", "src": "https://commons.wikimedia.org/wiki/File:Isha_Ambani_at_Hamleys_1.jpg"},
        {"what": "blue painted planks texture (option c, CC0)", "src": "https://polyhaven.com/a/blue_painted_planks"}],
    "caption": "Jio Platforms and Accenture put $480 million into a company that builds software inside Reliance and sells it abroad.",
    "coverTest": {
        "claim": "Jio Platforms’ $480 million software bet", "tension": "bet",
        "focal": "the grinning Mukesh Ambani showman presenting two jars of software",
        "oneThing": "Reliance's own businesses become the test bench for software Jio Platforms and Accenture want to sell abroad",
        "gap": "What can they make inside Reliance that another company will pay for?",
        "typePx": 124, "contrast": 14.6, "score": 5,
        "style": "painted vintage showman advertisement, poster-paper header (editor art, reimagined)",
        "route": "mix", "routeWhy": "the editor's painting kept in its own medium, recast with the Ambanis and relabelled props",
        "mode": "reimagine", "artMedium": "painting", "artIsDrawing": True, "base": "assets/magician-ambani.png",
        "upscale": "219×167 bookmark → Real-ESRGAN ×4 → ×2 (1752×1336) → faces painted in → ×1.5 (2628×2004)",
        "language": {"medium": "painted illustration (vintage ad, oil look)",
                     "kept": "the pose, navy coat and top hat, the tightrope cast, the jar-and-label prop grammar, the sky and the carved proscenium",
                     "fresh": "the showman is a Mukesh Ambani caricature, the rope walkers are Akash and Isha Ambani, the jars read SOFTWARE · tested in RELIANCE / bound for US · EUROPE"},
        "lineage": "bm-20261130-173110-shots-15 (painted ringmaster ad) → same medium and staging, faces and props recast for the venture; "
                   "editor's request (magician face as a cohesive Mukesh Ambani caricature, no photographic replacement; rear faces as Akash and Isha): taken",
        "artwork": {"offered": 1, "looked": "bm-20261130-173110-shots-15", "chose": "bm-20261130-173110-shots-15",
                    "why": "reserved by the run and named by the editor for this post",
                    "taste": {"from": ["bm-20261130-173110-shots-15"], "took": "painted showmanship, prop labels as the message"}},
        "story": {"news": "Jio Platforms and Accenture commit US$480 million (US$240 million each) to a 50:50 company that builds software with Reliance Industries' businesses and sells it in the US and Europe",
                  "shows": "Mukesh Ambani as a stage showman presenting two jars of SOFTWARE, one tested in Reliance, one bound for US and Europe, with Akash and Isha on the tightrope behind",
                  "mode": "metaphor",
                  "why": "a showman selling a home-made product to a foreign crowd is the deal's promise and its risk (will the act play abroad?) in one picture"},
        "world": {"place": "a travelling-show stage under a carved proscenium",
                  "number": "$480 million is the size of the bet named above the act",
                  "props": "two labelled jars (tested in Reliance / bound for US · Europe), the tightrope (a new venture's balance), the two heirs (telecom and retail)",
                  "headline": "Jio Platforms’ $480 million software bet"},
        "inspiration": [{"ref": "bm-20261130-173110-shots-15", "took": "the painted ringmaster, pose, cast, label grammar",
                         "ours": "Ambani caricatures, venture labels, poster-paper header, our type"}]}})
json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False)
