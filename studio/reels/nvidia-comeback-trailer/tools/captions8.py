#!/usr/bin/env python3
"""v8 subtitles: script clauses (display text, *emphasis*) × the take's word timestamps (faster-whisper on audio/vo-full.wav)
→ audio/captions8.json  [{t0, t1, words:[{w, t, acc}], beat}]  — every word lands on the moment it is spoken; times are VO-relative."""
import json, re
from pathlib import Path
D = Path(__file__).resolve().parents[1]
clauses = json.loads((D / 'audio/clauses.json').read_text())
ws = json.loads((D / 'audio/vo-words.json').read_text())
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
cues, k = [], 0
for c in clauses:
    toks = re.findall(r'\*[\^_]?[^*]+\*|\S+', c['text'])
    words = []
    for tok in toks:
        acc = '^' if tok.startswith('*^') else '_' if tok.startswith('*_') else ''
        disp = re.sub(r'^\*[\^_]?|\*$', '', tok)
        for piece in disp.split():
            target, got, t = norm(piece), '', None
            while k < len(ws) and len(got) < len(target):
                if t is None: t = ws[k]['s']
                got += norm(ws[k]['w']); k += 1
            words.append({'w': piece, 't': round(t if t is not None else words[-1]['t'] + .2, 3), 'acc': acc, 'ok': got == target})
    cues.append({'beat': c['beat'], 'words': words})
# flatten → full sentences (the editor: subtitles carry the whole spoken sentence); punctuation sticks to its word
flat = []
for q in cues:
    for w in q['words']:
        if not norm(w['w']) and flat: flat[-1]['w'] += w['w']
        else: flat.append(dict(w, beat=q['beat']))
ends = {i for i, w in enumerate(flat) if re.search(r'[.!?…]$', w['w'])}
pause = {i for i in range(len(flat) - 1) if flat[i + 1]['t'] - flat[i]['t'] > 1.15 and flat[i]['w'].endswith(',')}   # a held breath (≥ 0.7 s gap)
groups, cur = [], []
for i, w in enumerate(flat):
    cur.append(w)
    if i in ends or i in pause: groups.append(cur); cur = []
if cur: groups.append(cur)
def split(g, cap=70):
    txt = lambda ws: ' '.join(x['w'] for x in ws)
    if len(txt(g)) <= cap: return [g]
    commas = [i for i, x in enumerate(g[:-1]) if x['w'].endswith(',')]
    if not commas: return [g]
    mid = len(txt(g)) / 2
    i = min(commas, key=lambda i: abs(len(txt(g[:i + 1])) - mid))
    return split(g[:i + 1]) + split(g[i + 1:])
groups[-1:] = [groups[-1]]   # the CTA is the closing sentence: one cue (≤ 90 chars, 3 lines)
cues = [{'beat': g[0]['beat'], 'words': g} for j, G in enumerate(groups) for g in split(G, 90 if j == len(groups) - 1 else 70)]
for q in cues:
    for w in q['words']:
        if w['w'] == 'ONE': w['w'], w['acc'] = 'one', '*'   # voice emphasis → bold in the subtitle
for i, q in enumerate(cues):
    q['t0'] = q['words'][0]['t']
    q['t1'] = cues[i + 1]['words'][0]['t'] if i + 1 < len(cues) else ws[-1]['e'] + 2.0
bad = [w['w'] for q in cues for w in q['words'] if not w['ok']]
(D / 'audio/captions8.json').write_text(json.dumps(cues, indent=1))
print(f'{len(cues)} cues · {sum(len(q["words"]) for q in cues)} words · unmatched: {bad}')
for q in cues: print(f"{q['t0']:6.2f}–{q['t1']:6.2f}  {' '.join(w['w'] for w in q['words'])}")
