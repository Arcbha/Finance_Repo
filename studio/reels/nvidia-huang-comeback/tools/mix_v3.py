#!/usr/bin/env python3
"""Sound design mix: music window + SFX cue sheet (audio/sfx.json) → audio/master.wav (−14 LUFS, −1 dBTP).
   python3 tools/mix.py"""
import json, subprocess, os
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(here, '..'))
def bez(x1, y1, x2, y2):
    def f(k):
        lo, hi, u = 0., 1., k
        for _ in range(40):
            u = (lo + hi) / 2; x = 3*(1-u)**2*u*x1 + 3*(1-u)*u*u*x2 + u**3
            lo, hi = (u, hi) if x < k else (lo, u)
        return 3*(1-u)**2*u*y1 + 3*(1-u)*u*u*y2 + u**3
    return f
T = [0, 1.59, 2.54, 4.42, 5.83, 6.30, 9.11, 10.52, 11.93, 13.33, 15.0]
peak = {'sfx-01-whoosh': .058, 'sfx-02-whoosh': .070, 'sfx-03-whoosh-deep': .242, 'sfx-04-sub': 0, 'sfx-05-impact': .144,
        'sfx-06-riser': 1.765, 'sfx-07-tick': 0, 'sfx-08-glitch': .069, 'sfx-09-whoosh-low': .334}
cues = [  # (file, event time, gain dB, what)
    ('sfx-03-whoosh-deep', 0.10, -7, 'hook slam-zoom'),
    ('sfx-08-glitch', T[1], -9, 'datamosh cut'),
    ('sfx-02-whoosh', T[2], -7, 'push-through'),
    ('sfx-08-glitch', T[3], -9, 'datamosh cut'),
    ('sfx-06-riser', T[5] - .02, -7, 'riser into the flash'),
    ('sfx-01-whoosh', T[4], -10, 'cut to the stage insert'),
    ('sfx-05-impact', T[5], -3, 'the drop: flash + gap fires'),
    ('sfx-04-sub', T[5], -5, 'sub under the drop'),
    ('sfx-09-whoosh-low', T[6], -8, 'dolly-through'),
    ('sfx-01-whoosh', T[7], -6, 'whip-pan'),
    ('sfx-02-whoosh', T[8], -10, 'light wipe'),
    ('sfx-03-whoosh-deep', T[9], -10, 'dissolve to the end card'),
    ('sfx-05-impact', T[9] + .45, -5, '"back." lands, chip powers on'),
]
# counter ticks: one per real 5-minute bar the counter shows (same curve as the page), thinned to ≥ 70 ms apart
io = bez(.65, 0, .35, 1); n = 38; last = -1; t0, dur = T[5] + .55, 1.35
for i in range(1, n):
    # invert the in-out curve numerically: first t where index reaches i
    lo, hi = 0., 1.
    for _ in range(40):
        m = (lo + hi) / 2; lo, hi = (m, hi) if io(m) * (n - 1) < i else (lo, m)
    t = t0 + hi * dur
    if t - last >= .07: cues.append(('sfx-07-tick', t, -17, 'counter tick')); last = t
json.dump([{'file': f'audio/{f}.mp3', 'at': round(a, 3), 'gain_db': g, 'what': w} for f, a, g, w in cues], open('audio/sfx.json', 'w'), indent=1)
inputs = ['-ss', '25.575', '-t', '15', '-i', '../../music/nvidia-comeback/track.mp3']; chains = ['[0:a]volume=-2dB,afade=t=in:st=0:d=0.03,afade=t=out:st=14.1:d=0.9[m]']; labels = ['[m]']
for k, (f, a, g, w) in enumerate(cues, 1):
    inputs += ['-i', f'audio/{f}.mp3']; st = max(0, a - peak[f]); ms = int(st * 1000)
    extra = ',lowpass=f=160' if f == 'sfx-04-sub' else ''
    extra += ',aecho=0.8:0.7:120|260:0.35|0.22' if (f == 'sfx-05-impact' and a > 13) else ''
    chains.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB{extra},adelay={ms}|{ms}[s{k}]'); labels.append(f'[s{k}]')
graph = ';'.join(chains) + f';{"".join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:15,loudnorm=I=-14:TP=-1:LRA=11[out]'
os.makedirs('audio', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', graph, '-map', '[out]', '-ar', '48000', 'audio/master.wav'], check=True)
print(f'audio/master.wav · {len(cues)} cues ({sum(1 for c in cues if c[0]=="sfx-07-tick")} ticks)')
