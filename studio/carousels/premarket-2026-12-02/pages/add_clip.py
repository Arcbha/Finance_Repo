import json
p = 'studio/carousels/premarket-2026-12-02/carousel.json'
d = json.load(open(p))
d['slides'][0]['clip'] = {"src": "studio/posters/premarket-2026-12-02-cover/loop.mp4", "from": 0, "to": 4}
d['slides'][0]['hold'] = 2.5
json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False)
