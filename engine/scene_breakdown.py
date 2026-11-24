#!/usr/bin/env python3
"""engine/scene_breakdown.py — break a reference video into scenes and measure its structure (content category specs).

    python3 engine/scene_breakdown.py detect <video> <out_dir> [--thresh 0.30] [--min 0.25]
        → <out_dir>/scenes.json (start, end, dur per scene) + sheet-NN.jpg (numbered mid-frame thumbnails to label by eye)
    python3 engine/scene_breakdown.py stats <out_dir>/labels.json [more labels.json …]
        → per video: scenes per 30 s, share of each class by count and by screen time, text-overlay share; plus the mean

labels.json = {"video": "...", "duration": s, "scenes": [{"i": 1, "start": .., "end": .., "class": "b_roll", "text": "overlay|none|hero"}, …]}
Classes (one per scene, by what carries the frame):
  a_roll   — the story's own subject on camera: the person/company/product being talked about, speaking or in action
  b_roll   — cutaways that set mood or context: places, crowds, objects, archival/stock, machines, nature
  kinetic  — type IS the visual: a word/line on a plain or abstract field, animated (title cards, big words, intertitles)
  data     — charts, numbers-as-graphics, maps, diagrams, tickers
  ui       — product / app / website screens
  document — article, filing or headline crops
  logo     — brand mark / end card
text: "hero" (type is the subject — always for kinetic), "overlay" (a caption/word sits on the shot), "none".
"""
import sys, json, subprocess, re, os
from pathlib import Path

def probe_dur(v):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.strip())

def detect(video, out, thresh=0.30, min_len=0.25):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    dur = probe_dur(video)
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', video, '-vf', f"scale=480:-2,select='gt(scene,{thresh})',showinfo", '-an', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    cuts = [float(m) for m in re.findall(r'pts_time:([\d.]+)', log)]
    bounds = [0.0]
    for c in cuts:
        if c - bounds[-1] >= min_len: bounds.append(c)
    if dur - bounds[-1] < min_len: bounds.pop()
    bounds.append(dur)
    scenes = [{"i": k + 1, "start": round(a, 3), "end": round(b, 3), "dur": round(b - a, 3)} for k, (a, b) in enumerate(zip(bounds, bounds[1:]))]
    json.dump({"video": str(video), "duration": round(dur, 3), "thresh": thresh, "scenes": scenes}, open(out / 'scenes.json', 'w'), indent=1)
    # numbered thumbnails (mid-frame), 30 per sheet
    tdir = out / 'thumbs'; tdir.mkdir(exist_ok=True)
    for s in scenes:
        t = s['start'] + s['dur'] / 2
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-vf',
                        f"scale=320:-2,drawbox=x=0:y=0:w=iw:h=34:color=black@0.7:t=fill,drawtext=text='{s['i']}  {s['start']:.1f}s  {s['dur']:.2f}s':x=6:y=8:fontsize=18:fontcolor=white",
                        str(tdir / f"{s['i']:03d}.jpg")], check=True)
    files = sorted(tdir.glob('*.jpg'))
    for n in range(0, len(files), 30):
        chunk = files[n:n + 30]; lst = out / 'list.txt'
        args = ['ffmpeg', '-v', 'error', '-y']
        for f in chunk: args += ['-i', str(f)]
        cols = 6; rows = (len(chunk) + cols - 1) // cols
        layout = '|'.join(f'{(k % cols)}*w0_{(k // cols)}*h0'.replace('0*w0', '0').replace('_0*h0', '_0') for k in range(len(chunk)))
        layout = '|'.join(f"{'+'.join(['w0'] * (k % cols)) or '0'}_{'+'.join(['h0'] * (k // cols)) or '0'}" for k in range(len(chunk)))
        args += ['-filter_complex', f"xstack=inputs={len(chunk)}:layout={layout}:fill=black" if len(chunk) > 1 else 'null', str(out / f'sheet-{n // 30 + 1:02d}.jpg')]
        subprocess.run(args, check=True)
    print(f"{video}: {len(scenes)} scenes in {dur:.1f}s → {out}")

CLASSES = ['a_roll', 'b_roll', 'kinetic', 'data', 'ui', 'document', 'logo']
def stats(paths):
    rows = []
    for p in paths:
        L = json.load(open(p)); S = L['scenes']; dur = L['duration']; n = len(S)
        cnt = {c: sum(1 for s in S if s['class'] == c) for c in CLASSES}
        tim = {c: sum(s['end'] - s['start'] for s in S if s['class'] == c) for c in CLASSES}
        over = sum(1 for s in S if s.get('text') in ('overlay', 'hero'))
        r = {"video": L['video'], "duration": dur, "scenes": n, "per_30s": round(n / dur * 30, 1), "avg_scene_s": round(dur / n, 2),
             "count_per_30s": {c: round(cnt[c] / dur * 30, 1) for c in CLASSES}, "share_count": {c: round(cnt[c] / n * 100) for c in CLASSES},
             "share_time": {c: round(tim[c] / dur * 100) for c in CLASSES}, "text_on_screen_share": round(over / n * 100)}
        # the editor's three buckets: A-roll (the subject itself — its people, events, product UI) · B-roll · kinetic type · other
        BK = {'a_roll': 'A-roll', 'ui': 'A-roll', 'b_roll': 'B-roll', 'kinetic': 'Kinetic type', 'data': 'Other (data/docs/logo)', 'document': 'Other (data/docs/logo)', 'logo': 'Other (data/docs/logo)'}
        bk = {}
        for x in S: bk.setdefault(BK[x['class']], [0, 0.0]); bk[BK[x['class']]][0] += 1; bk[BK[x['class']]][1] += x['end'] - x['start']
        r['buckets'] = {k: {'per_30s': round(v[0] / dur * 30, 1), 'share_count': round(v[0] / n * 100), 'share_time': round(v[1] / dur * 100)} for k, v in bk.items()}
        # where things sit: thirds of the runtime (opening / middle / close)
        r['thirds'] = []
        for q in range(3):
            a0, a1 = dur * q / 3, dur * (q + 1) / 3; inq = [x for x in S if a0 <= (x['start'] + x['end']) / 2 < a1]
            r['thirds'].append({k: sum(1 for x in inq if BK[x['class']] == k) for k in ['A-roll', 'B-roll', 'Kinetic type', 'Other (data/docs/logo)']})
        print('   buckets: ' + ' · '.join(f"{k} {v['per_30s']}/30s ({v['share_count']}% scenes, {v['share_time']}% time)" for k, v in r['buckets'].items()))
        print('   thirds (A/B/K/O): ' + ' | '.join('/'.join(str(t[k]) for k in ['A-roll', 'B-roll', 'Kinetic type', 'Other (data/docs/logo)']) for t in r['thirds']))
        rows.append(r)
        print(f"\n{Path(L['video']).name}: {n} scenes / {dur:.1f}s → {r['per_30s']} per 30 s (avg {r['avg_scene_s']} s) · text on screen {r['text_on_screen_share']}%")
        for c in CLASSES:
            if cnt[c]: print(f"   {c:9s} {cnt[c]:3d} scenes · {r['count_per_30s'][c]:4.1f} per 30 s · {r['share_count'][c]:3d}% of scenes · {r['share_time'][c]:3d}% of time")
    if len(rows) > 1:
        print("\nmean of the references:")
        m = lambda k, c: round(sum(r[k][c] for r in rows) / len(rows), 1)
        print(f"   {round(sum(r['per_30s'] for r in rows) / len(rows), 1)} scenes per 30 s · text on screen {round(sum(r['text_on_screen_share'] for r in rows) / len(rows))}%")
        for c in CLASSES:
            print(f"   {c:9s} {m('count_per_30s', c):4.1f} per 30 s · {m('share_count', c):5.1f}% of scenes · {m('share_time', c):5.1f}% of time")
        for k in ['A-roll', 'B-roll', 'Kinetic type', 'Other (data/docs/logo)']:
            g = lambda f: round(sum(r['buckets'].get(k, {}).get(f, 0) for r in rows) / len(rows), 1)
            print(f"   [{k}] {g('per_30s')} per 30 s · {g('share_count')}% of scenes · {g('share_time')}% of time")
    return rows

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'detect':
        th = float(a[a.index('--thresh') + 1]) if '--thresh' in a else 0.30
        mn = float(a[a.index('--min') + 1]) if '--min' in a else 0.25
        detect(a[1], a[2], th, mn)
    elif a and a[0] == 'stats':
        jp = a[a.index('--json') + 1] if '--json' in a else None
        rows = stats([x for x in a[1:] if not x.startswith('--') and x != jp])
        if '--json' in a: json.dump(rows, open(a[a.index('--json') + 1], 'w'), indent=1)
    else:
        print(__doc__)
