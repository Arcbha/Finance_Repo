import json
p = 'studio/carousels/premarket-2026-12-21/carousel.json'
d = json.load(open(p))
S = d['slides']
S[0]['tensionWord'] = 'rose'
S[0]['picture'] = {"subject": "a white chalk doodle runner leaping off the third and highest of three real green ridges, a neon lime marker trail zig-zagging up all three from a doodle star, clear midday sky", "kind": "metaphor", "why": "a rally is a run: three up days are three ridges, the runner still going"}
S[1]['picture'] = {"subject": "three real grassy hills side by side scaled to +0.27, +0.52, +1.35 (Nifty 50, Nifty Bank, Nifty IT), lime marker line on the tallest, a white doodle flag on each top", "kind": "market", "why": "three Indian index gains of different sizes, IT the tallest"}
S[2]['picture'] = {"subject": "the cover's doodle runner at a green headland passing a white doodle baton across a narrow strait to a smaller doodle figure on the lower far shore, lime trail ending at his feet", "kind": "metaphor", "why": "the US run hands Asia its backdrop"}
S[2]['art'] = "The cover's doodle runner reaches the sea's edge and passes a baton across the strait to a smaller figure on the far shore: the US rally sets up Asia's open."
S[2]['coverEcho'] = {"element": "the white chalk doodle runner", "cover": "leaps off the third rising ridge along the neon lime trail", "s3": "stands at the headland's edge passing a doodle baton across a strait to a smaller figure on the far shore", "context": "Wall Street's third up day sets the backdrop for Asia and India's open"}
S[2]['followCarrier'] = "the follow line set in lime type on the deep ridge-green panel below the photo, the far-shore figure facing it"
S[3]['picture'] = {"subject": "a real rupee coin lying on a gravel mountain path, a white chalk doodle line showing it rolled a short way downhill", "kind": "literal", "why": "the rupee ended Friday at a one-week low"}
S[4]['picture'] = {"subject": "the doodle runner, smaller, carrying a real amber jerrycan up a steep green slope on a steeper lime trail", "kind": "wild", "why": "Brent climbs and fuel buyers carry the cost"}
S[5]['picture'] = {"subject": "an unbranded memory stick and an unbranded running shoe resting on a flat trail rock, a small white doodle droop line over each", "kind": "literal", "why": "a chip maker and a shoemaker, both flagging China weakness"}
S[6]['picture'] = {"subject": "a real wooden trail signpost on a ridge under clear sky, blank boards for typeset dates, the lime trail leading to it", "kind": "literal", "why": "the next marker on the route: US inflation data on Wednesday"}
S[7]['picture'] = {"subject": "the doodle runner sitting on the third crest tying his shoelace, the next ridge rising behind", "kind": "metaphor", "why": "pausing before the next leg"}
d['coverArt'] = {"artwork": "bm-20261207-172447-shots-12-premarket-2026-12-21", "mode": "reimagine", "strategy": "studio/carousels/premarket-2026-12-21/cover-strategy.md", "pick": "a"}
json.dump(d, open(p, 'w'), indent=2, ensure_ascii=False)
print("ok")
