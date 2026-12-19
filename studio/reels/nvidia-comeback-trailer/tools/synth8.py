#!/usr/bin/env python3
"""An original hybrid-trailer cue, scored to the reel's shot clock (128 bpm, drop at 6.30 s). CC0, composed in code.
   python3 tools/synth8.py → studio/music/nvidia-synth-v8/track.wav (49 s voiced cut, synthwave in a 2049 mood) + meta.json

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

DUR, BPM = 49.219, 128.0
BEAT = 60 / BPM; G = lambda n: n * BEAT; DROP = G(49)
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

# ════ v8 — original synthwave in a Blade Runner 2049 MOOD (no material from the film): CS-80-style brass swells that fall in
# ════ pitch, sub foghorns, fog-wide pads, then an 80s drive (4-on-the-floor, gated snare, 16th bass, ping-pong arps) after the drop.
E1, E2, B2, E3, G3, B3, E4 = 28, 40, 47, 52, 55, 59, 64
VO = .45; w = lambda x: x + VO                                      # a voice word's time in the reel
grid = lambda b0, b1, step=1.0: [G(b) for b in np.arange(b0, b1 - 1e-6, step)]
kn = int(.45 * SR); tk = np.arange(kn) / SR
K1 = np.sin(2 * np.pi * np.cumsum(42 + 110 * np.exp(-tk * 30)) / SR) * np.exp(-tk * 7) + .2 * hp(rng.standard_normal(kn), 3000) * np.exp(-tk * 200)
def gsnare(g=1.0):                                                  # gated-reverb snare: body + a dense burst cut at 230 ms
    n = int(.5 * SR); t = T(n); body = .6 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26) + .9 * hp(lp(rng.standard_normal(n), 7500), 900) * np.exp(-t * 14)
    burst = hp(lp(rng.standard_normal(n), 6000), 500) * .5 * (t < .23) * np.minimum(1, t / .01)
    return (body + burst) * g
def hat(g=1.0):
    n = int(.06 * SR); t = T(n); return hp(rng.standard_normal(n), 8000, 4) * np.exp(-t * 70) * g
def cs80(notes, dur, g=1.0, bend=-1.0, a=.9, cut0=500, cut1=3200):  # brass swell: slow bloom, vibrato, a fall in pitch at the end
    n = int(dur * SR); t = T(n); k = t / dur; x = np.zeros(n)
    fall = bend * np.clip((k - .72) / .28, 0, 1) ** 2; vib = .12 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 1.2, 0, 1)
    for m in notes:
        for d in (-10, -3, 4, 11):
            f = hz(m + fall + vib + d / 100); ph = np.cumsum(f) / SR; x += 2 * (ph % 1) - 1
    env = np.clip(t / a, 0, 1) ** 1.6 * np.minimum(1, (n - np.arange(n)) / (.5 * SR))
    y = xfade_lp(x / (4 * len(notes)), cut0, cut1, np.clip(t / (a * 1.5), 0, 1))
    return np.tanh(1.8 * y) * env * g
def foghorn(m, dur, g=1.0):                                         # sub + growl, slow filter sweep up and back
    n = int(dur * SR); t = T(n); k = t / dur
    x = saw(hz(m), n) * .5 + saw(hz(m), n, detune=7) * .5 + np.sin(2 * np.pi * hz(m - 12) * t) * .8
    env = np.sin(np.pi * np.clip(k, 0, 1)) ** .8
    return np.tanh(2.2 * xfade_lp(x, 120, 900, np.sin(np.pi * k))) * env * g
def bass16(root, t0, t1, g=.4, cut=900):
    for e, b in enumerate(np.arange(t0, t1 - 1e-6, BEAT / 4)):
        n = int(BEAT / 4 * SR * .92); note = root + (12 if e % 4 == 3 else 0)
        sig = (saw(hz(note), n) + .5 * saw(hz(note), n, detune=9)) * adsr(n, .004, .08, .55, .03)
        add(st(hp(lp(sig, cut + 700 * (e % 4 == 0)), 38) * (g if e % 2 == 0 else g * .65)), b)
ARP = [0, 1, 2, 3, 2, 1, 0, 2, 1, 3, 2, 0, 1, 2, 3, 1]
def arp(chord, t0, t1, g=.18, cut=4200, oct=24):
    tones = chord + [chord[0] + 12]
    for e, b in enumerate(np.arange(t0, t1 - 1e-6, BEAT / 4)):
        n = int(BEAT / 4 * SR * .8); v = lp(pulse(hz(tones[ARP[e % 16]] + oct), n, .35) * adsr(n, .003, .07, .35, .05), cut)
        add(st(v * g, .45 if e % 2 else -.45), b, send=.35)
        add(st(v * g * .45, -.6 if e % 2 else .6), b + BEAT * .75, send=.35)      # dotted-8th ping-pong echo
def drums(t0, t1, snare=True, hats=True, kick=True, g=1.0):
    for b in np.arange(t0, t1 - 1e-6, BEAT):
        if kick: add(st(K1 * .95 * g), b)
        q = round((b - t0) / BEAT) % 4
        if snare and q in (1, 3): add(st(gsnare(.5 * g)), b, send=.3)
        if hats:
            for h in range(4): add(st(hat((1.0 if h == 2 else .5) * .35 * g), .2), b + h * BEAT / 4)
def padc(notes, t0, t1, g=.16, cut=2200):
    add(st(pad([m + 12 for m in notes], t1 - t0 + .4, g, cut, a=.5, r=.4), 0), t0, send=.5, big=.15)

# 0 → 9.2 · THE OPEN: a sub boom, a CS-80 swell that falls; the pulse arrives with "$951 billion"; a foghorn on "ONE man"
add(st(impact(.8, 2.6)), 0.0, big=.5)
add(st(cs80([E2, B2, E3, G3], 4.6, .5, bend=-.6), -.1), 0.0, big=.45)
add(st(pad([E3, B3, 66], 9.2, .1, 1600, a=2.5, r=1.0), .2), 0.0, big=.5)
add(st(braam([E2, B2, E3], 1.4, .75)), w(1.30), send=.3); add(st(impact(.7, 1.6)), w(1.30), send=.15)
bass16(E2, G(3.5), G(19.5), .28, 500)                                 # the pulse, filtered, under the hook and lock-in
for b in grid(4, 19.5): add(st(tick(.18), .25), b, send=.12)
add(st(cs80([E2, G3, B3], 3.6, .42, bend=-.4), .15), w(4.28), big=.4)
add(st(foghorn(E1 + 12, 2.6, .5)), w(6.96), big=.3); add(st(impact(.65, 1.6)), w(6.96), send=.2)
add(st(noise_riser(w(8.76) - w(7.3), .16)), w(7.3), send=.2)

# 9.2 → 21.0 · THE PAST: a cold drone, the clock, a falling piano, a sub downer under −48 %, heartbeats into the card
dn = int((22.0 - 9.2) * SR); dt = T(dn)
drone = lp(saw(hz(E1), dn) * .5 + saw(hz(E1), dn, detune=6) * .5 + np.sin(2 * np.pi * hz(E2) * dt) * .3, 240)
drone *= np.minimum(1, dt / 1.0) * (.35 + .65 * dt / dt[-1]) * np.minimum(1, (dn - np.arange(dn)) / (.03 * SR))
add(st(drone, 0, .2), 9.2, send=.2)
for b in grid(19.75, 47):
    if b < 21.95: add(st(tick(.36 if round(b / BEAT) % 4 == 0 else .24), .25), b, send=.15); add(st(tick(.13, 4500), -.3), b + BEAT / 2)
for t, m in [(w(8.76), E4), (w(9.84), 62), (w(12.64), 60), (w(13.60), B3), (w(16.52), 57), (w(17.80), 55)]: add(st(piano(m, 2.6, .28), -.15), t, send=.55)
add(st(cs80([E2, B2, 50], 5.0, .3, bend=-1.2, cut1=1800), 0), w(9.84), big=.4)
sn = int(2.2 * SR); stt = T(sn)
add(st(np.tanh(glide(98, 30, sn, 1.3) * 1.6) * np.sin(np.pi * np.clip(stt / 2.2, 0, 1)) ** .7, 0, .32), w(13.60))
add(st(foghorn(E1 + 12, 3.0, .4)), w(16.52), big=.3)
add(st(heartbeat(.42)), w(18.26)); add(st(heartbeat(.48)), w(19.20))
# 21.0 → 22.97 · the black card: one high note, a riser, then SILENCE before the drop
add(st(piano(76, 3.0, .2), .2), w(20.52), send=.8)
add(st(noise_riser(1.0, .2), .1), 21.0); add(st(pitch_riser(E2, E4, 1.0, .2), -.1), 21.0, send=.2)
LATE = [(st(reverse_swell(.42, .35)), DROP - .42)]
SILENCE = (22.02, DROP - .42)

# 22.97 → 29.27 · THE DROP: synthwave drive in E minor (i–VI–III–VII), brass on top
add(st(braam([E2, B2, E3, G3], 2.2, 1.0)), DROP, send=.3); add(st(impact(1.0, 2.6)), DROP, send=.2)
add(st(cs80([E3, G3, B3, 64], 3.2, .3, bend=0, a=.3), 0), DROP, big=.3)
CH = [[E2, G3, B3], [48, 52, 55], [43, 47, 50], [50, 54, 57]]; RT = [E2 - 12, 36, 31, 38]
d_end = G(62.5)                                                          # "But zoom out" (29.27)
for i, b0 in enumerate(np.arange(DROP, d_end - 1e-6, 4 * BEAT)):
    j = i % 4; b1 = min(b0 + 4 * BEAT, d_end)
    bass16(RT[j] + 12, b0, b1, .4); padc(CH[j], b0, b1, .15 + .02 * i); arp(CH[j], b0, b1, .15, 3000 + 600 * i)
drums(DROP, d_end)
add(st(impact(.6, 1.0)), w(23.60) + 6 / 30, send=.1); add(st(impact(.55, 1.2)), w(24.66), send=.15)
add(st(braam([E2, B2, E3], 1.2, .6)), w(27.80), send=.2); add(st(impact(.8, 1.6)), w(27.80), send=.15)
# 29.27 → 30.97 · "But zoom out" — the breath: pad + clock, the filter closes
add(st(pad([50, 54, 57], 1.9, .2, 900), 0), d_end, send=.5)
for b in grid(62.5, 66, .5): add(st(tick(.26), .2), b, send=.2)
# 30.97 → 35.15 · the 31 %: half-time — bass, pads, hats, a brass hit on the word
for i, b0 in enumerate(np.arange(G(66), G(75) - 1e-6, 4 * BEAT)):
    j = (i + 2) % 4; b1 = min(b0 + 4 * BEAT, G(75)); bass16(RT[j] + 12, b0, b1, .32, 700); padc(CH[j], b0, b1, .14)
drums(G(66), G(75), snare=False, kick=False)
add(st(braam([E2, B2, E3], 1.4, .8)), w(31.64), send=.2); add(st(impact(.8, 1.6)), w(31.64), send=.15)
add(st(noise_riser(G(75) - G(72), .2)), G(72), send=.2)

# 35.15 → 40.43 · THE COLOURFUL END: G major (I–V–vi–IV), bright arps, lighter drums
GM = [[55, 59, 62], [50, 54, 57], [52, 55, 59], [48, 52, 55]]; GR = [31, 38, 40, 36]
add(st(braam([43, 50, 55, 59], 1.6, .65, .05)), G(75), send=.3); add(st(impact(.75, 1.4)), G(75), big=.2)
for i, b0 in enumerate(np.arange(G(75), G(86) - 1e-6, 2 * BEAT)):
    j = i % 4; b1 = min(b0 + 2 * BEAT, G(86)); bass16(GR[j] + 12, b0, b1, .3); padc(GM[j], b0, b1, .18, 3200); arp(GM[j], b0, b1, .16, 5200)
drums(G(75), G(86), g=.8)
LATE.append((st(reverse_swell(.45, .4)), w(39.98) - .45))
# 40.43 → 42.19 · "He's back." — a G-major brass bloom, drums out, the swell rings into the follow screen
add(st(braam([43, 50, 55, 59, 62], 2.4, .95, .05)), w(39.98), big=.6); add(st(impact(.95, 2.0)), w(39.98), big=.3)
add(st(cs80([55, 59, 62, 67], 3.4, .4, bend=0, a=.25, cut1=4500), 0), w(39.98), big=.5)
add(st(noise_riser(G(90) - w(40.8), .18)), w(40.8), send=.2)
# 42.19 → 49.2 · RUPEE MECHANICS: the full synthwave groove in G major — the brand moment
for i, b0 in enumerate(np.arange(G(90), G(104) - 1e-6, 2 * BEAT)):
    j = i % 4; b1 = min(b0 + 2 * BEAT, G(104)); bass16(GR[j] + 12, b0, b1, .38); padc(GM[j], b0, b1, .2, 3600); arp(GM[j], b0, b1, .2, 6000)
drums(G(90), G(104))
for k_, (t, m) in enumerate([(G(92), 74), (G(93.5), 71), (G(94), 74), (G(96), 76), (G(98), 79), (G(99.5), 78), (G(100), 74)]):   # a short lead hook
    n = int(BEAT * 1.4 * SR); add(st(lp(saw(hz(m), n) * .5 + saw(hz(m), n, detune=8) * .5, 3800) * adsr(n, .01, .2, .6, .3) * .16, .1), t, send=.45, big=.1)
add(st(braam([43, 50, 55, 59], 2.6, .8, .05)), G(104), big=.6); add(st(impact(.85, 2.0)), G(104), big=.3)
for m in (43, 50, 55, 59, 62, 67): add(st(piano(m, 3.0, .15)), G(104), big=.8)

mix = dry + reverb(verb_send, ir(2.2, .5, 5), 1.0) * .55 + reverb(big_send, ir(4.2, .92, 9), 1.0) * .85
mix = np.stack([hp(mix[0], 35, 4), hp(mix[1], 35, 4)])
gate = np.ones(N)
def mute(a, b, ramp=.012):
    i, j, r = int(a * SR), int(b * SR), int(ramp * SR); gate[i - r:i] = np.minimum(gate[i - r:i], np.linspace(1, 0, r)); gate[i:j] = 0; gate[j:j + r] = np.minimum(gate[j:j + r], np.linspace(0, 1, r))
mute(*SILENCE)
mix *= gate
for sig, t in LATE: place(mix, sig * .9, t)
fade = np.ones(N); fade[-int(.35 * SR):] = np.linspace(1, 0, int(.35 * SR)); mix *= fade
mix = np.tanh(mix / np.abs(mix).max() * 1.15) / np.tanh(1.15) * .92
out = ROOT / 'studio/music/nvidia-synth-v8'; out.mkdir(parents=True, exist_ok=True)
import wave
pcm = (np.clip(mix.T, -1, 1) * 32767).astype('<i2')
with wave.open(str(out / 'track.wav'), 'wb') as wv: wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(pcm.tobytes())
json.dump({"id": "nvidia-synth-v8", "title": "Comeback — synthwave cue (RM original, 2049 mood)", "creator": "Rupee Mechanics (composed in code, studio/reels/nvidia-comeback-trailer/tools/synth8.py)",
           "genre": ["synthwave", "trailer"], "license": "cc0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/", "credit": "",
           "duration": DUR, "params": {"bpm": BPM, "key": "E minor → G major", "drop": round(DROP, 3)},
           "note": "an original cue in the mood of neo-noir synth scores (brass swells, foghorns, fog pads) — no melody, sample or sound from any film",
           "sections": {"open (brass swells, pulse)": [0, 9.2], "the past (drone, clock, piano)": [9.2, 21.0], "silence": [round(SILENCE[0], 2), round(DROP, 2)],
                        "drop: synthwave drive": [round(DROP, 2), 29.27], "zoom-out breath": [29.27, 30.97], "31 % half-time": [30.97, 35.15],
                        "colourful end (G major)": [35.15, 40.43], "He's back bloom": [40.43, 42.19], "follow: full groove": [42.19, DUR]}}, open(out / 'meta.json', 'w'), indent=1)
print('✓', out / 'track.wav')
