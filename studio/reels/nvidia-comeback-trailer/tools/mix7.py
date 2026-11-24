#!/usr/bin/env python3
"""v7 mix: the 30 s cue (studio/music/nvidia-trailer-v7) + an Epidemic Sound transition SFX on every cut (mnowak's kit, one
sound family per transition type), each aligned by its measured transient peak. −14 LUFS by linear gain + limiter.
   python3 tools/mix7.py → audio/master.wav   (the Epidemic files live in audio/es/, gitignored — ids in audio/es/manifest.json)"""
import json, subprocess, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
BEAT = 60 / 128; G = lambda n: n * BEAT; DROP = G(35)
CUTS = [0, 2.5, 4, 5.5, 7, 12, 13.5, 15, 17, 20, 22, 25, 26.5, 28.5, 30, 31.5, 35, 37, 40, 42, 47, 49, 53, 55.5, 57.5, 59.5]   # = index.html T (beats)
TR = {1: 'defocus', 2: 'bar', 3: 'neg', 4: 'ring', 5: 'flash', 6: 'smear', 7: 'bar', 8: 'defocus', 9: 'neg', 10: 'leak', 11: 'smear', 12: 'bar', 13: 'neg',
      14: 'defocus', 15: 'leak', 16: 'drop', 17: 'shock', 18: 'bar', 19: 'ring', 20: 'smear', 21: 'neg', 22: 'shock', 23: 'push', 24: 'push', 25: 'morph'}
KIT = {'bar': [('whoosh-medium', -14)], 'neg': [('shutter-flash', -13)], 'ring': [('riser-cymbal', -15), ('drum-stinger', -15)], 'flash': [('whoosh-big', -13)],
       'smear': [('glitch', -15)], 'defocus': [('whoosh-deep', -14)], 'leak': [('whoosh-airy', -13)], 'drop': [('taiko-hit', -9), ('whoosh-big', -12)],
       'shock': [('low-boom', -11)], 'push': [('ui-zap', -13)], 'morph': [('shimmer-up', -13)]}
PEAK = {'whoosh-big': .625, 'whoosh-deep': 1.042, 'whoosh-medium': .863, 'whoosh-airy': 1.205, 'riser-cymbal': 1.504, 'taiko-hit': .012, 'drum-stinger': .493,
        'low-boom': .495, 'glitch': 1.012, 'shutter-flash': .279, 'ui-zap': .018, 'ui-bubbly': .020, 'shimmer-up': .453, 'riser-fast': 2.732}
cues = []
for i, ty in TR.items():
    for f, gd in KIT[ty]: cues.append((f, G(CUTS[i]), gd, f'{ty} into shot {i + 1}'))
cues += [('glitch', G(37) + 10 / 30, -12, 'colour zap (split)'), ('shimmer-up', G(37) + 19 / 30, -15, 'colour zap settles'),
         ('ui-bubbly', G(57.5) + .05, -14, 'app tiles pop'), ('riser-fast', G(34.5), -17, 'into the silence before the drop')]
json.dump([{'file': f'audio/es/es-{f}.mp3', 'peak_at': round(a, 3), 'gain_db': gd, 'what': w} for f, a, gd, w in sorted(cues, key=lambda c: c[1])], open('audio/sfx.json', 'w'), indent=1)
inputs = ['-i', '../../music/nvidia-trailer-v7/track.wav']; chains = ['[0:a]aresample=48000[m]']; labels = ['[m]']
for k, (f, a, gd, w) in enumerate(cues, 1):
    lead = PEAK[f]; trim = max(0, lead - a); ms = int(max(0, a - lead) * 1000); inputs += ['-i', f'audio/es/es-{f}.mp3']
    chains.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start={trim:.3f},asetpts=PTS-STARTPTS,volume={gd}dB,adelay={ms}|{ms}[s{k}]'); labels.append(f'[s{k}]')
graph = ';'.join(chains) + f';{"".join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:30[out]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', graph, '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_f32le', 'audio/pre.wav'], check=True)
def lufs(f):
    o = subprocess.run(['ffmpeg', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])
gain = -14.0 - lufs('audio/pre.wav')
for _ in range(2):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/pre.wav', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.7:attack=1:release=60:level=disabled', '-ar', '48000', '-c:a', 'pcm_s16le', 'audio/master.wav'], check=True)
    gain += -14.0 - lufs('audio/master.wav')
os.remove('audio/pre.wav'); print(f'audio/master.wav · {len(cues)} SFX · {lufs("audio/master.wav"):.1f} LUFS')
