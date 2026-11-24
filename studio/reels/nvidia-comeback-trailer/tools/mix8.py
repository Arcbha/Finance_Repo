#!/usr/bin/env python3
"""v8 mix: the ElevenLabs voice leads (−16 LUFS alone), the synthwave cue (studio/music/nvidia-synth-v8) ducks under it by
sidechain, Epidemic Sound transition SFX on every cut (peak-aligned, 3 dB under v7). Master −14 LUFS, true peak ≤ −1 dBFS.
   python3 tools/mix8.py → audio/master.wav"""
import json, subprocess, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
BEAT = 60 / 128; G = lambda n: n * BEAT; VO = .45; DUR = G(105)
v = lambda x: round((x + VO) / (BEAT / 4)) * (BEAT / 4)
T = [0, v(.72), v(1.30), v(4.28), v(5.68), v(6.96), v(7.66), v(8.76), v(9.84), v(12.64), v(13.60), v(16.52), v(17.80), v(20.52), G(49),
     v(23.60), v(24.66), v(26.04), v(28.82), v(30.52), v(34.70), v(37.72), v(39.98), v(41.58)]                       # = index.html T
TR = {1: 'defocus', 2: 'ring', 3: 'bar', 4: 'smear', 5: 'neg', 6: 'leak', 7: 'neg', 8: 'smear', 9: 'bar', 10: 'defocus', 11: 'neg', 12: 'smear', 13: 'leak',
      14: 'drop', 15: 'shock', 16: 'bar', 17: 'ring', 18: 'smear', 19: 'neg', 20: 'shock', 21: 'push', 22: 'bloom', 23: 'bloom'}
KIT = {'bar': [('whoosh-medium', -17)], 'neg': [('shutter-flash', -16)], 'ring': [('riser-cymbal', -18), ('drum-stinger', -18)], 'smear': [('glitch', -18)],
       'defocus': [('whoosh-deep', -17)], 'leak': [('whoosh-airy', -16)], 'drop': [('taiko-hit', -12), ('whoosh-big', -15)], 'shock': [('low-boom', -14)],
       'push': [('ui-zap', -16)], 'bloom': [('shimmer-up', -15)]}
PEAK = {'whoosh-big': .625, 'whoosh-deep': 1.042, 'whoosh-medium': .863, 'whoosh-airy': 1.205, 'riser-cymbal': 1.504, 'taiko-hit': .012, 'drum-stinger': .493,
        'low-boom': .495, 'glitch': 1.012, 'shutter-flash': .279, 'ui-zap': .018, 'ui-bubbly': .020, 'shimmer-up': .453, 'riser-fast': 2.732}
cues = [(f, T[i], gd, f'{ty} into shot {i}') for i, ty in TR.items() for f, gd in KIT[ty]]
cues += [('glitch', T[15] + 6 / 30, -15, 'colour zap'), ('shimmer-up', T[15] + 15 / 30, -18, 'zap settles'), ('riser-fast', T[13] + .9, -20, 'into the silence'),
         ('ui-bubbly', 42.78 + VO, -14, 'Follow → Following ✓ tap'), ('ui-zap', 43.30 + VO, -18, 'next-story cards'), ('drum-stinger', 39.98 + VO, -16, "He's back.")]
json.dump([{'file': f'audio/es/es-{f}.mp3', 'peak_at': round(a, 3), 'gain_db': gd, 'what': w} for f, a, gd, w in sorted(cues, key=lambda c: c[1])], open('audio/sfx.json', 'w'), indent=1)
def lufs(f, extra=''):
    o = subprocess.run(['ffmpeg', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])
vo_gain = -16.0 - lufs('audio/vo-full.wav')
ms = int(VO * 1000)
inputs = ['-i', '../../music/nvidia-synth-v8/track.wav', '-i', 'audio/vo-full.wav']
chains = ['[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=-3dB[mus]',
          f'[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={vo_gain:.2f}dB,adelay={ms}|{ms},apad=whole_dur={DUR:.3f},asplit[vo][key]',
          '[mus][key]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=320:makeup=1[duck]']
labels = ['[duck]', '[vo]']
for k, (f, a, gd, w) in enumerate(cues, 2):
    lead = PEAK[f]; trim = max(0, lead - a); d = int(max(0, a - lead) * 1000); inputs += ['-i', f'audio/es/es-{f}.mp3']
    chains.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start={trim:.3f},asetpts=PTS-STARTPTS,volume={gd}dB,adelay={d}|{d}[s{k}]'); labels.append(f'[s{k}]')
graph = ';'.join(chains) + f';{"".join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:{DUR:.3f}[out]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', graph, '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_f32le', 'audio/pre.wav'], check=True)
gain = -14.0 - lufs('audio/pre.wav')
for _ in range(2):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/pre.wav', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.7:attack=1:release=60:level=disabled', '-ar', '48000', '-c:a', 'pcm_s16le', 'audio/master.wav'], check=True)
    gain += -14.0 - lufs('audio/master.wav')
os.remove('audio/pre.wav'); print(f'audio/master.wav · voice {vo_gain:+.1f} dB · {len(cues)} SFX · {lufs("audio/master.wav"):.1f} LUFS')
