#!/usr/bin/env python3
"""An original hybrid-trailer cue, scored to the reel's shot clock (128 bpm, drop at 6.30 s). CC0, composed in code.
   python3 tools/trailer_cue.py → studio/music/nvidia-trailer-v5/track.wav (re-scored for the 19-scene trailer cut) + meta.json

Learned from the editor's trailer references (2026-11-24, measured with librosa — notes.md):
  loudness swing 11–12 dB (ours was 3.5) · 3–5 hits/s (ours 7.7) · sub 8–48 % (ours 59 %) · quiet open → peak at 60–75 % →
  a dip / silence before the last push → a final hit that rings out into silence. Sting · drone · ticking clock · solo piano ·
  a sub 'downer' · riser · hard silence · braam + impact on the drop · syncopated toms + 8th-note ostinato · a dip · the last hit."""
import sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / 'engine'))
from synthwave import SR, hz, lp, hp, saw, pulse, adsr, ir, reverb, place   # noqa: E402

DUR, BPM = 15.0, 128.0
BEAT = 60 / BPM; DROP = 6.30
N = int(DUR * SR)
rng = np.random.default_rng(23)
T = lambda n: np.arange(n) / SR
def st(x, pan=0.0, g=1.0):
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    return np.stack([x * l * g * 1.41, x * r * g * 1.41])
def glide(f0, f1, n, curve=2.0):
    k = np.linspace(0, 1, n) ** curve; f = f0 * (f1 / f0) ** k
    return np.sin(2 * np.pi * np.cumsum(f) / SR)
def xfade_lp(x, f_lo, f_hi, env):          # time-varying low-pass: crossfade two filtered copies by env (0..1)
    return lp(x, f_lo) * (1 - env) + lp(x, f_hi) * env

dry = np.zeros((2, N)); verb_send = np.zeros((2, N)); big_send = np.zeros((2, N))
def add(sig, t, send=0.0, big=0.0):
    place(dry, sig, t)
    if send: place(verb_send, sig * send, t)
    if big: place(big_send, sig * big, t)

# ── instruments ─────────────────────────────────────────────────────────────────────────────────────────────────
def braam(notes, dur=1.8, g=1.0, open_t=.08):
    n = int(dur * SR); x = np.zeros(n)
    for m in notes:
        for d in (-9, 0, 8): x += saw(hz(m), n, detune=d, phase=rng.random()) / 3
    t = T(n); env_f = np.clip(t / open_t, 0, 1) * np.exp(-np.maximum(t - open_t, 0) / .55)
    y = np.tanh(2.6 * xfade_lp(x / len(notes), 180, 2600, env_f))
    return y * adsr(n, .015, .35, .55, .9) * g
def impact(g=1.0, dur=2.2):
    n = int(dur * SR); t = T(n)
    thump = glide(62, 28, n, 1.2) * np.exp(-t / .55)
    crack = hp(rng.standard_normal(n), 2500) * np.exp(-t / .03) * .5
    boom = lp(rng.standard_normal(n), 220) * np.exp(-t / .35) * 1.6
    return np.tanh((thump * .7 + crack * 1.3 + boom * .8) * 1.4) * g
def tick(g=1.0, bright=3200):
    n = int(.05 * SR); t = T(n)
    return (hp(rng.standard_normal(n), bright) * np.exp(-t / .004) + np.sin(2 * np.pi * 2400 * t) * np.exp(-t / .006) * .4) * g
def piano(m, dur=2.6, g=1.0):
    n = int(dur * SR); t = T(n); f = hz(m); x = np.zeros(n)
    for k, a in enumerate((1, .62, .42, .28, .18, .12, .08), 1): x += a * np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * np.exp(-t * (1.1 + .55 * k))
    x += lp(rng.standard_normal(n), 1800) * np.exp(-t / .01) * .08
    return x * np.minimum(1, t / .004) * g
def heartbeat(g=1.0):
    n = int(.35 * SR); t = T(n); one = glide(70, 38, n, 1.0) * np.exp(-t / .09)
    out = np.zeros(int(.6 * SR)); out[:n] += one; out[int(.2 * SR):int(.2 * SR) + n] += one * .7
    return np.tanh(out * 1.6) * g
def tom(g=1.0, f0=96, f1=52):
    n = int(.6 * SR); t = T(n)
    return np.tanh((glide(f0, f1, n, .8) * np.exp(-t / .16) + lp(rng.standard_normal(n), 900) * np.exp(-t / .05) * .5) * 1.5) * g
def snare(g=1.0):
    n = int(.4 * SR); t = T(n)
    return (hp(lp(rng.standard_normal(n), 6500), 1200) * np.exp(-t / .12) + np.sin(2 * np.pi * 190 * t) * np.exp(-t / .05) * .5) * g
def bass_note(m, dur, g=1.0):
    n = int(dur * SR); t = T(n); x = saw(hz(m), n) * .6 + saw(hz(m), n, detune=7) * .4
    return np.tanh(lp(x, 420) * 1.8) * (np.exp(-t / .16) * .8 + .2) * np.minimum(1, t / .004) * np.minimum(1, (n - np.arange(n)) / 200) * g
def pad(notes, dur, g=1.0, cut=1800, a=.6, r=.6):
    n = int(dur * SR); x = np.zeros(n)
    for m in notes:
        for d in (-14, -6, 0, 7, 13): x += saw(hz(m), n, detune=d, phase=rng.random())
    return lp(x / (len(notes) * 5), cut) * adsr(n, a, .2, .9, r) * g
def pluck(m, dur=.22, g=1.0):
    n = int(dur * SR); t = T(n)
    return lp(pulse(hz(m), n, .3), 3500) * np.exp(-t / .07) * g
def noise_riser(dur, g=1.0):
    n = int(dur * SR); k = np.linspace(0, 1, n); x = rng.standard_normal(n)
    y = hp(x, 400) * (1 - k) + hp(x, 5000) * k                      # brightens as it rises
    return y * (k ** 2.2) * g
def pitch_riser(m0, m1, dur, g=1.0):
    n = int(dur * SR); k = np.linspace(0, 1, n); f = hz(m0) * (hz(m1) / hz(m0)) ** (k ** 1.4)
    ph = np.cumsum(f) / SR; x = (2 * (ph % 1) - 1) * .5 + (2 * ((ph * 1.005) % 1) - 1) * .5
    trem = 1 - .35 * (np.sin(2 * np.pi * np.cumsum(4 + 18 * k ** 2) / SR) * .5 + .5)
    return lp(x, 2200) * (k ** 1.6) * trem * g
def reverse_swell(dur=.9, g=1.0):
    n = int(dur * SR); t = T(n); x = lp(rng.standard_normal(n), 3000) * np.exp(-t / .35)
    return x[::-1] * g

E1, E2, B2, E3, G3, B3, E4 = 28, 40, 47, 52, 55, 59, 64
beats = lambda t0, t1: [t for t in np.arange(DROP - BEAT * 40, DUR, BEAT) if t0 - 1e-6 <= t < t1 - 1e-6]

# 0.00 · STING — the flash-forward "+32%"
add(st(braam([E2, B2, E3], 1.5, .95)), 0.0, send=.25)
add(st(impact(.9)), 0.0, send=.15)
# 0.6 → 6.0 · drone under the past (rises slowly), cut for the silence
dn = int(5.45 * SR); dt = T(dn)
drone = lp(saw(hz(E1), dn) * .5 + saw(hz(E1), dn, detune=6) * .5 + np.sin(2 * np.pi * hz(E2) * dt) * .3, 260)
drone *= np.minimum(1, dt / 1.2) * (.35 + .65 * dt / dt[-1]) * np.minimum(1, (dn - np.arange(dn)) / (.03 * SR))
add(st(drone, 0, .18), 0.6, send=.2)
# 0.67 → 5.83 · ticking clock on every beat through the cold open and the past (accent on the bar) + a soft off-beat
for b in beats(0.67, 5.60):
    add(st(tick(.42 if abs(((b - DROP) / BEAT) % 4) < .01 else .28), .25), b, send=.15)
    add(st(tick(.16, 4500), -.3), b + BEAT / 2)
# solo piano, falling with the price
for t, m in [(2.55, E4), (3.49, 62), (4.66, 60), (5.13, B3)]:
    add(st(piano(m, 2.4, .32), -.15), t, send=.55)
# 4.43 → 5.9 · sub 'downer' under the −48 %
sn = int(1.5 * SR); stt = T(sn)
add(st(np.tanh(glide(98, 30, sn, 1.3) * 1.6) * np.sin(np.pi * np.clip(stt / 1.5, 0, 1)) ** .7, 0, .3), 4.66)
# 5.36 → 6.05 · heartbeat into the black card; one high piano note
add(st(heartbeat(.45)), 5.13); add(st(heartbeat(.5)), 5.60)
add(st(piano(76, 3.0, .22), .2), 5.60, send=.8)
# riser into the silence
add(st(noise_riser(1.05, .22), .1), 5.0, send=.2)
add(st(pitch_riser(E2, E4, 1.05, .22), -.1), 5.0, send=.2)
LATE = [(st(reverse_swell(.55, .35), 0), 6.05 - .55)]
# 6.05 → 6.30 · SILENCE (nothing placed; the drone and risers end at 6.05)

# 6.30 · THE DROP — braam + impact, then the drive
add(st(braam([E2, B2, E3, G3], 2.2, 1.0)), DROP, send=.3)
add(st(impact(1.0, 2.6)), DROP, send=.2)
chords = [(DROP, [E2, G3, B3], E2 - 12), (DROP + 4 * BEAT, [48, 52, 55], 36), (DROP + 8 * BEAT, [43, 47, 50], 31), (DROP + 12 * BEAT, [50, 54, 57], 38)]
DRIVE_END = DROP + 13.5 * BEAT                                   # 12.63 · the drums drop out for the honest line
for i, (t0, notes, root) in enumerate(chords):
    t1 = min(t0 + 4 * BEAT, DRIVE_END if i == 3 else t0 + 4 * BEAT)
    # 8th-note ostinato bass (pedal on the root)
    for b in np.arange(t0, t1 - 1e-6, BEAT / 2): add(st(bass_note(root + 12, BEAT / 2 * .95, .42)), b)
    # syncopated toms (8ths 0, 3, 4, 6, 7) + snare on 2 and 4
    for bar0 in np.arange(t0, t1 - 1e-6, 4 * BEAT):
        for e in (0, 3, 4, 6, 7):
            tt = bar0 + e * BEAT / 2
            if tt < t1: add(st(tom((.6 if e in (0, 4) else .38) * (1 + .22 * i)), (-.3 if e % 2 else .3)), tt, send=.12)
        for q in (1, 3):
            tt = bar0 + q * BEAT
            if tt < t1: add(st(snare(.4)), tt, send=.25)
    # strings pad builds from the second bar
    if i >= 1: add(st(pad(notes, (min(t0 + 4 * BEAT, 13.33) - t0), .16 + .06 * i, 1400 + 500 * i), (-.2 if i % 2 else .2)), t0, send=.4)
# the rocket: a rising arpeggio over the launch (6.30 → 9.11), E minor pentatonic upward
scale = [52, 55, 57, 59, 62, 64, 67, 69, 71, 74, 76, 79, 81, 83, 86, 88]
for k, t in enumerate(np.arange(DROP + BEAT, DROP + 6 * BEAT, BEAT / 4)):
    add(st(pluck(scale[min(k * len(scale) // 20, len(scale) - 1)], .2, .26), (.4 if k % 2 else -.4)), t, send=.35)
# the build: a 16th-note string ostinato and a riser through the last two bars, into the dip
for k, t in enumerate(np.arange(DROP + 8 * BEAT, DRIVE_END - 1e-6, BEAT / 4)):
    add(st(pluck([67, 71, 74, 79][k % 4] + (12 if t > DROP + 12 * BEAT else 0), .16, .1 + .12 * (t - DROP - 8 * BEAT) / (6 * BEAT)), (.5 if k % 2 else -.5)), t, send=.3)
add(st(noise_riser(DRIVE_END - (DROP + 10 * BEAT), .2)), DROP + 10 * BEAT, send=.2)
# hits on the cuts
for t in (DROP + 4 * BEAT, DROP + 7 * BEAT, DROP + 9 * BEAT): add(st(impact(.5, 1.4)), t, send=.15)
add(st(impact(.6, 1.0)), DROP + 5.25 * BEAT + 8 / 30, send=.1)   # the colour zap on Huang
add(st(braam([E2, B2, E3], 1.2, .7)), DROP + 10.5 * BEAT, send=.2); add(st(impact(.85, 1.6)), DROP + 10.5 * BEAT, send=.15)   # the giant 31 %
# 12.86 → 13.33 · the dip: pad holds (above), the clock comes back softly
for b in beats(12.63, 13.33): add(st(tick(.3), .2), b + BEAT / 2 if b < 12.6 else b, send=.2)
# 13.33 → 13.80 · black: a reverse swell sucks into the last hit
LATE.append((st(reverse_swell(.45, .4)), 13.80 - .45))
# 13.80 · "back." — the last hit, ringing out into silence
add(st(braam([E2, B2, E3, G3, B3], 2.8, 1.0, .05)), 13.80, big=.6)
add(st(impact(1.0, 2.0)), 13.80, big=.3)
for m in (E2, B2, E3, G3): add(st(piano(m, 3.0, .2)), 13.80, big=.8)

# ── mix: room + a long hall for the last hit, then a soft limiter ────────────────────────────────────────────────
mix = dry + reverb(verb_send, ir(2.2, .5, 5), 1.0) * .55 + reverb(big_send, ir(3.5, .9, 9), 1.0) * .8
mix = np.stack([hp(mix[0], 35, 4), hp(mix[1], 35, 4)])
gate = np.ones(N)
def mute(a, b, ramp=.012):
    i, j, r = int(a * SR), int(b * SR), int(ramp * SR); gate[i - r:i] = np.minimum(gate[i - r:i], np.linspace(1, 0, r)); gate[i:j] = 0; gate[j:j + r] = np.minimum(gate[j:j + r], np.linspace(0, 1, r))
mute(6.05, DROP); mute(13.33, 13.80 - .002)
mix *= gate
for sig, t in LATE: place(mix, sig * .9, t)
fade = np.ones(N); fade[-int(.25 * SR):] = np.linspace(1, 0, int(.25 * SR))
mix *= fade
mix = np.tanh(mix / np.abs(mix).max() * 1.15) / np.tanh(1.15) * .92
out = ROOT / 'studio/music/nvidia-trailer-v5'; out.mkdir(parents=True, exist_ok=True)
import wave
pcm = (np.clip(mix.T, -1, 1) * 32767).astype('<i2')
with wave.open(str(out / 'track.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
json.dump({"id": "nvidia-trailer-v5", "title": "Comeback — trailer cue (RM original)", "creator": "Rupee Mechanics (composed in code, studio/reels/nvidia-comeback-trailer/tools/trailer_cue.py)",
           "genre": ["trailer", "hybrid orchestral"], "license": "cc0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/", "credit": "",
           "duration": DUR, "params": {"bpm": BPM, "key": "E minor", "drop": DROP, "progression": "i–VI–III–VII"},
           "sections": {"sting": [0, 1.5], "cold open (clock)": [0.67, 2.55], "past (clock, piano, downer)": [2.55, 5.60], "card + heartbeat + riser": [5.13, 6.05], "silence": [6.05, 6.30],
                        "drop + drive": [6.30, 12.63], "dip": [12.63, 13.33], "black": [13.33, 13.80], "last hit": [13.80, 15.0]}},
          open(out / 'meta.json', 'w'), indent=1)
print('✓', out / 'track.wav')
