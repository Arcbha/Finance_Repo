#!/usr/bin/env python3
"""An original hybrid-trailer cue, scored to the reel's shot clock (128 bpm, drop at 6.30 s). CC0, composed in code.
   python3 tools/trailer_cue7.py → studio/music/nvidia-trailer-v7/track.wav (30 s narrated cut) + meta.json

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

DUR, BPM = 30.0, 128.0
BEAT = 60 / BPM; G = lambda n: n * BEAT; DROP = G(35)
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

# ════ v7 arrangement — the music walks the same journey as the colour: cold cosmic (E minor, airy) → the past (clock, piano)
# ════ → silence → the drop (minor drive) → a bright G-major resolve under the colourful app screens → the last hit rings out.
E1, E2, B2, E3, G3, B3, E4 = 28, 40, 47, 52, 55, 59, 64
grid = lambda b0, b1, step=1.0: [G(b) for b in np.arange(b0, b1 - 1e-6, step)]

# 0 → G(17) · COSMIC OPEN: a deep boom, a wide airy pad that brightens, a soft heartbeat-pulse bass from the $951 billion
add(st(impact(.75, 2.6)), 0.0, big=.5)
add(st(pad([E2, B2, E3, G3], G(17), .2, 900, a=2.2, r=1.0), -.2), 0.0, big=.35)
add(st(pad([E3, B3, 66], G(17) - G(4), .12, 2600, a=1.6, r=.8), .25), G(4), big=.5)                # the shimmer layer joins at the arena
for b in grid(7, 17, .5): add(st(bass_note(E2, BEAT / 2 * .9, .22 if (b / BEAT) % 1 < .01 else .14)), b)
add(st(braam([E2, B2, E3], 1.6, .85)), G(7), send=.3); add(st(impact(.8, 1.8)), G(7), send=.15)  # "$951 billion"
for b in grid(7, 17): add(st(tick(.22), .25), b, send=.15)
for t, m in [(G(12), E4), (G(15), 67)]: add(st(piano(m, 2.6, .26), -.1), t, send=.6)
add(st(noise_riser(G(17) - G(14), .18)), G(14), send=.2)
add(st(impact(.7, 1.6)), G(17), send=.2); add(st(piano(E3, 3.0, .3)), G(17), big=.7)              # "For one man."

# G(20) → G(31.5) · THE PAST: the clock, a falling piano, a sub downer under −48 %
dn = int((G(34.5) - G(20)) * SR); dt = T(dn)
drone = lp(saw(hz(E1), dn) * .5 + saw(hz(E1), dn, detune=6) * .5 + np.sin(2 * np.pi * hz(E2) * dt) * .3, 260)
drone *= np.minimum(1, dt / 1.2) * (.35 + .65 * dt / dt[-1]) * np.minimum(1, (dn - np.arange(dn)) / (.03 * SR))
add(st(drone, 0, .2), G(20), send=.2)
for b in grid(20, 34.5):
    add(st(tick(.42 if round(b / BEAT) % 4 == 0 else .28), .25), b, send=.15); add(st(tick(.15, 4500), -.3), b + BEAT / 2)
for t, m in [(G(20), E4), (G(22), 62), (G(25), 60), (G(26.5), B3), (G(28.5), 57), (G(30), 55)]: add(st(piano(m, 2.4, .3), -.15), t, send=.55)
sn = int(2.2 * SR); stt = T(sn)
add(st(np.tanh(glide(98, 30, sn, 1.3) * 1.6) * np.sin(np.pi * np.clip(stt / 2.2, 0, 1)) ** .7, 0, .32), G(26.5))
# G(31.5) → G(34.5) · the black card: heartbeat, one high note, a riser into the silence
add(st(heartbeat(.45)), G(31.5)); add(st(heartbeat(.5)), G(33))
add(st(piano(76, 3.0, .22), .2), G(31.5), send=.8)
add(st(noise_riser(G(34.5) - G(32), .22), .1), G(32), send=.2); add(st(pitch_riser(E2, E4, G(34.5) - G(32), .22), -.1), G(32), send=.2)
LATE = [(st(reverse_swell(.42, .35)), G(34.5) + .05 - .42)]
SILENCE = (G(34.5) + .05, DROP)

# DROP → G(47) · the drive (E minor), toms + 8th ostinato + strings; hits on the zap, the chart
add(st(braam([E2, B2, E3, G3], 2.2, 1.0)), DROP, send=.3); add(st(impact(1.0, 2.6)), DROP, send=.2)
def drive(t0, t1, root, notes, i, padg=.16):
    for b in np.arange(t0, t1 - 1e-6, BEAT / 2): add(st(bass_note(root + 12, BEAT / 2 * .95, .42)), b)
    for bar0 in np.arange(t0, t1 - 1e-6, 4 * BEAT):
        for e in (0, 3, 4, 6, 7):
            tt = bar0 + e * BEAT / 2
            if tt < t1 - 1e-6: add(st(tom((.6 if e in (0, 4) else .38) * (1 + .15 * i)), (-.3 if e % 2 else .3)), tt, send=.12)
        for q in (1, 3):
            tt = bar0 + q * BEAT
            if tt < t1 - 1e-6: add(st(snare(.4)), tt, send=.25)
    add(st(pad(notes, t1 - t0, padg + .05 * i, 1400 + 400 * i), (-.2 if i % 2 else .2)), t0, send=.4)
drive(DROP, G(39), E2 - 12, [E2, G3, B3], 0); drive(G(39), G(43), 36, [48, 52, 55], 1); drive(G(43), G(47), 31, [43, 47, 50], 2)
for k, t in enumerate(np.arange(G(42), G(47) - 1e-6, BEAT / 4)):                                   # the climbing chart: 16th arpeggio up
    add(st(pluck([52, 55, 59, 64, 67, 71, 76, 79][min(k // 3, 7)], .18, .2), (.4 if k % 2 else -.4)), t, send=.35)
add(st(impact(.6, 1.0)), G(37) + 10 / 30, send=.1)                                                   # the colour zap
add(st(impact(.6, 1.4)), G(40), send=.15); add(st(impact(.75, 1.6)), G(42), send=.15)              # "Unanimously." · the chart
# G(47) → G(49) · "But zoom out." — the dip: pad + clock only
add(st(pad([50, 54, 57], G(49) - G(47), .2, 1100), 0), G(47), send=.5)
for b in grid(47, 49, .5): add(st(tick(.3), .2), b, send=.2)
# G(49) → G(53) · the giant 31 % — a braam, one bar of drive, a riser into the colour
add(st(braam([E2, B2, E3], 1.4, .8)), G(49), send=.2); add(st(impact(.85, 1.6)), G(49), send=.15)
drive(G(49), G(53), 38, [50, 54, 57], 3, .12)
add(st(noise_riser(G(53) - G(50.5), .2)), G(50.5), send=.2)

# G(53) → G(59.5) · THE COLOURFUL END — G major, bright: I–V–vi–IV pads, a sparkling 16th arpeggio, claps-like snares, warm bass
GM = [(G(53), [55, 59, 62], 31), (G(55), [50, 54, 57, 62], 38), (G(57), [52, 55, 59, 64], 40), (G(58.25), [48, 52, 55, 60], 36)]
add(st(braam([43, 50, 55, 59], 1.6, .7, .05)), G(53), send=.3); add(st(impact(.8, 1.4)), G(53), big=.2)
for j, (t0, notes, root) in enumerate(GM):
    t1 = GM[j + 1][0] if j + 1 < len(GM) else G(59.5)
    add(st(pad(notes, t1 - t0 + .3, .2, 3200, a=.08, r=.3), (-.15 if j % 2 else .15)), t0, send=.45)
    for b in np.arange(t0, t1 - 1e-6, BEAT / 2): add(st(bass_note(root + 12, BEAT / 2 * .9, .34)), b)
    for k, t in enumerate(np.arange(t0, t1 - 1e-6, BEAT / 4)):
        add(st(pluck(notes[k % len(notes)] + 12 + (12 if k % 8 >= 4 else 0), .16, .17), (.5 if k % 2 else -.5)), t, send=.4)
for b in grid(53, 59.5):
    add(st(tom(.38, 110, 60), .2), b, send=.1)
    if round(b / BEAT) % 2 == 0: add(st(snare(.42)), b + BEAT, send=.35)
LATE.append((st(reverse_swell(.4, .35)), G(59.5) - .4))
# G(59.5) · "He's back." — the last hit in G major, ringing out
add(st(braam([43, 50, 55, 59, 62], 2.6, 1.0, .05)), G(59.5), big=.6); add(st(impact(1.0, 2.0)), G(59.5), big=.3)
for m in (43, 50, 55, 59, 62, 67): add(st(piano(m, 3.0, .18)), G(59.5), big=.8)

mix = dry + reverb(verb_send, ir(2.2, .5, 5), 1.0) * .55 + reverb(big_send, ir(3.5, .9, 9), 1.0) * .8
mix = np.stack([hp(mix[0], 35, 4), hp(mix[1], 35, 4)])
gate = np.ones(N)
def mute(a, b, ramp=.012):
    i, j, r = int(a * SR), int(b * SR), int(ramp * SR); gate[i - r:i] = np.minimum(gate[i - r:i], np.linspace(1, 0, r)); gate[i:j] = 0; gate[j:j + r] = np.minimum(gate[j:j + r], np.linspace(0, 1, r))
mute(*SILENCE); mute(G(59.5) - .12, G(59.5) - .002)
mix *= gate
for sig, t in LATE: place(mix, sig * .9, t)
fade = np.ones(N); fade[-int(.3 * SR):] = np.linspace(1, 0, int(.3 * SR)); mix *= fade
mix = np.tanh(mix / np.abs(mix).max() * 1.15) / np.tanh(1.15) * .92
out = ROOT / 'studio/music/nvidia-trailer-v7'; out.mkdir(parents=True, exist_ok=True)
import wave
pcm = (np.clip(mix.T, -1, 1) * 32767).astype('<i2')
with wave.open(str(out / 'track.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
json.dump({"id": "nvidia-trailer-v7", "title": "Comeback — 30 s trailer cue (RM original)", "creator": "Rupee Mechanics (composed in code, studio/reels/nvidia-comeback-trailer/tools/trailer_cue7.py)",
           "genre": ["trailer", "hybrid orchestral"], "license": "cc0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/", "credit": "",
           "duration": DUR, "params": {"bpm": BPM, "key": "E minor → G major", "drop": round(DROP, 3)},
           "sections": {"cosmic open": [0, round(G(17), 3)], "the past": [round(G(20), 3), round(G(31.5), 3)], "card + riser": [round(G(31.5), 3), round(SILENCE[0], 3)],
                        "silence": [round(SILENCE[0], 3), round(DROP, 3)], "drop + drive (E minor)": [round(DROP, 3), round(G(47), 3)], "dip": [round(G(47), 3), round(G(49), 3)],
                        "31 % + build": [round(G(49), 3), round(G(53), 3)], "colourful end (G major)": [round(G(53), 3), round(G(59.5), 3)], "last hit": [round(G(59.5), 3), 30]}},
          open(out / 'meta.json', 'w'), indent=1)
print('✓', out / 'track.wav')
