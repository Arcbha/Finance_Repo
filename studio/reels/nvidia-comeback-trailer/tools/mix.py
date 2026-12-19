#!/usr/bin/env python3
"""Mix for the trailer cut: the re-scored cue (studio/music/nvidia-trailer-v5) carries every hit; SFX only colour the edit
(glitch on the two datamosh cuts, soft ticks under the price counter). −14 LUFS by linear gain + true-peak limiter.
   python3 tools/mix.py → audio/master.wav"""
import json, subprocess, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
BEAT, DROP = 60 / 128, 6.30
g = lambda n: DROP + n * BEAT
cues = [('sfx-08-glitch', g(-8), -11, 'datamosh into the past'), ('sfx-08-glitch', g(10.5), -11, 'datamosh into the giant 31 %'),
        ('sfx-08-glitch', g(5.25) + 8 / 30, -9, 'colour zap 1'), ('sfx-08-glitch', g(5.25) + 13 / 30, -10, 'colour zap 2')]
# counter ticks: the counter steps through 79 real bars between DROP+0.5 and DROP+1.45 (in-out curve) — thin to ≥ 70 ms
def bez(x1, y1, x2, y2):
    def f(k):
        lo, hi, u = 0., 1., k
        for _ in range(40):
            u = (lo + hi) / 2; x = 3*(1-u)**2*u*x1 + 3*(1-u)*u*u*x2 + u**3; lo, hi = (u, hi) if x < k else (lo, u)
        return 3*(1-u)**2*u*y1 + 3*(1-u)*u*u*y2 + u**3
    return f
io = bez(.65, 0, .35, 1); n = 79; last = -1
for i in range(1, n):
    lo, hi = 0., 1.
    for _ in range(40):
        m = (lo + hi) / 2; lo, hi = (m, hi) if io(m) * (n - 1) < i else (lo, m)
    t = DROP + .45 + hi * .70
    if t - last >= .07: cues.append(('sfx-07-tick', t, -20, 'counter tick')); last = t
peak = {'sfx-08-glitch': .069, 'sfx-07-tick': 0}
json.dump([{'file': f'audio/{f}.mp3', 'at': round(a, 3), 'gain_db': gd, 'what': w} for f, a, gd, w in cues], open('audio/sfx.json', 'w'), indent=1)
inputs = ['-i', '../../music/nvidia-trailer-v5/track.wav']; chains = ['[0:a]aresample=48000[m]']; labels = ['[m]']
for k, (f, a, gd, w) in enumerate(cues, 1):
    ms = int(max(0, a - peak[f]) * 1000); inputs += ['-i', f'audio/{f}.mp3']
    chains.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gd}dB,adelay={ms}|{ms}[s{k}]'); labels.append(f'[s{k}]')
graph = ';'.join(chains) + f';{"".join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:15[out]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', graph, '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_f32le', 'audio/pre.wav'], check=True)
def lufs(f):
    o = subprocess.run(['ffmpeg', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])
gain = -14.0 - lufs('audio/pre.wav')
for _ in range(2):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/pre.wav', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.89:attack=1:release=60:level=disabled', '-ar', '48000', '-c:a', 'pcm_s16le', 'audio/master.wav'], check=True)
    gain += -14.0 - lufs('audio/master.wav')
os.remove('audio/pre.wav'); print(f'audio/master.wav · {len(cues)} cues · {lufs("audio/master.wav"):.1f} LUFS')
