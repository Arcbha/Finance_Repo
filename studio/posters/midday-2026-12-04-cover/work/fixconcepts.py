import json
p = '../concepts/concepts.json'
cs = json.load(open(p))
for c in cs['concepts']:
    k = c['id']
    c['slidesPlan'] = c.pop('slides') if isinstance(c.get('slides'), dict) else c.get('slidesPlan')
    c['slides'] = [f'{k}-2.html', f'{k}-3.html']
    c['html'] = f'{k}.html'
    c.pop('slidesHtml', None)
cs['stage'] = 'phase-b · 9 stills built (cover + slides 2-3 per option); loop code in a.html/b.html/c.html, not shot'
json.dump(cs, open(p, 'w'), indent=1, ensure_ascii=False)
print('ok')
