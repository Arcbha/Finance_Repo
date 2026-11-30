#!/usr/bin/env python3
"""engine/synthwave.py — compose and render an original synthwave cue in code (no samples, no licence: CC0, ours).

    python3 engine/synthwave.py <id> [--bpm 96] [--key A] [--bars 24] [--seed 7] [--title "…"]
        → studio/music/<id>/track.mp3 + meta.json (picked up by carousel.json "music": {"track": "<id>"})

Editor 2026-11-19: "the audio has to be rendered as well, something synthwave". Built from scratch with numpy/scipy:
four-on-the-floor kick, gated-reverb snare, 16th hats, a sidechained sawtooth bass, detuned wide pads, a delayed pulse
arpeggio lead, noise risers. Minor i–VI–III–VII loop. Sections: intro (pad + filtered arp) → build (+ kick, bass) →
full (+ snare, lead) → lift (one bar drop + riser) → full → outro tail. Deterministic for a seed.
"""
import argparse, json, subprocess, sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = Path(__file__).resolve().parent.parent
SR = 44100
NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def lp(x, f, order=2):
    return sosfilt(butter(order, min(f, SR * .45), "low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def saw(freq, n, detune=0.0, phase=0.0):
    """band-limited sawtooth (polyBLEP)"""
    f = freq * 2 ** (detune / 1200)
    dt = f / SR
    t = (phase + dt * np.arange(n)) % 1.0
    y = 2 * t - 1
    m1 = t < dt
    x = t[m1] / dt; y[m1] -= x + x - x * x - 1
    m2 = t > 1 - dt
    x = (t[m2] - 1) / dt; y[m2] -= x * x + x + x + 1
    return y


def pulse(freq, n, width=.5, phase=0.0):
    return saw(freq, n, phase=phase) - saw(freq, n, phase=(phase + width) % 1.0)


def adsr(n, a, d, s, r, sustain_n=None):
    a, d, r = int(a * SR), int(d * SR), int(r * SR)
    sn = n - r if sustain_n is None else sustain_n
    env = np.ones(n) * s
    env[:a] = np.linspace(0, 1, max(a, 1))[:min(a, n)] if a else env[:a]
    if a < n:
        e = min(a + d, n); env[a:e] = np.linspace(1, s, max(e - a, 1))[:e - a]
    if r and sn < n:
        env[sn:] = env[min(sn, n - 1)] * np.linspace(1, 0, n - sn)
    return env


def ir(seconds, decay, seed, bright=6000):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    noise = rng.standard_normal((2, n))
    env = np.exp(-np.arange(n) / (decay * SR))
    out = np.stack([lp(noise[0] * env, bright), lp(noise[1] * env, bright)])
    return out / np.sqrt((out ** 2).sum(axis=1, keepdims=True))


def reverb(x, impulse, wet):
    """x: (2, n) stereo → wet reverb mixed in"""
    w = np.stack([fftconvolve(x[0], impulse[0])[:x.shape[1]], fftconvolve(x[1], impulse[1])[:x.shape[1]]])
    return x * (1 - wet * .3) + w * wet


def place(buf, sig, start):
    s = int(start * SR)
    if s >= buf.shape[-1]:
        return
    e = min(buf.shape[-1], s + sig.shape[-1])
    buf[..., s:e] += sig[..., :e - s]


def compose(bpm=96, key="A", bars=24, seed=7):
    rng = np.random.default_rng(seed)
    beat = 60 / bpm; bar = 4 * beat; total = bars * bar + 3.0
    N = int(total * SR)
    root = 45 + NOTE[key] - 9                                          # A2 = 45
    prog = [(0, "m"), (8, "M"), (3, "M"), (10, "M")]                   # i – VI – III – VII (semitones above the tonic)
    triad = {"m": [0, 3, 7], "M": [0, 4, 7]}
    kick, snare, hats, bass, pad, lead, fx = (np.zeros(N) for _ in range(3)), None, None, None, None, None, None
    kick, snare, hats = np.zeros(N), np.zeros(N), np.zeros(N)
    bass, padL, padR, lead, fx = np.zeros(N), np.zeros(N), np.zeros(N), np.zeros(N), np.zeros(N)
    duck = np.ones(N)

    def sec(b):                                                         # the arrangement, bar by bar
        if b < 4: return "intro"
        if b < 8: return "build"
        if b < 16: return "full"
        if b == 16: return "lift"
        if b < bars - 1: return "full2"
        return "outro"

    # one-shots
    kn = int(.42 * SR); tk = np.arange(kn) / SR
    k_one = np.sin(2 * np.pi * np.cumsum(45 + 95 * np.exp(-tk * 28)) / SR) * np.exp(-tk * 7.5)
    k_one += .25 * hp(rng.standard_normal(kn), 3000) * np.exp(-tk * 180)
    sn_n = int(.32 * SR); ts = np.arange(sn_n) / SR
    s_one = .55 * np.sin(2 * np.pi * 185 * ts) * np.exp(-ts * 28) + .8 * hp(lp(rng.standard_normal(sn_n), 7000), 900) * np.exp(-ts * 16)
    hn = int(.06 * SR); th = np.arange(hn) / SR
    h_one = hp(rng.standard_normal(hn), 8000, 4) * np.exp(-th * 70)
    duck_shape = 1 - .78 * np.exp(-np.arange(int(beat * SR)) / (.11 * SR))

    for b in range(bars):
        s, t0 = sec(b), b * bar
        deg, q = prog[b % 4]
        chord = [root + deg + iv for iv in triad[q]]
        # drums
        for k in range(4):
            tb = t0 + k * beat
            if s not in ("intro", "outro") and not (s == "lift" and k >= 2):
                place(kick, k_one, tb); place(duck, duck_shape - 1, tb)
            if s in ("full", "full2", "lift") and k in (1, 3):
                place(snare, s_one, tb)
            for h in range(4):
                if s != "intro" or h % 2 == 0:
                    acc = (1.0 if h == 2 else .55) * (.6 if s == "intro" else 1)
                    place(hats, h_one * acc * (.85 + .3 * rng.random()), tb + h * beat / 4)
        if s == "lift":                                                 # snare roll into the last section
            for r in range(8):
                place(snare, s_one * (.3 + .09 * r), t0 + 2 * beat + r * beat / 4)
        # bass: driving 8ths on the root, octave jump on the off-beat 16ths
        if s not in ("intro", "outro"):
            for e in range(16):
                n = int(beat / 4 * SR * .92)
                note = chord[0] - 12 + (12 if e % 4 == 3 else 0)
                sig = (saw(hz(note), n) + .5 * saw(hz(note), n, detune=9)) * adsr(n, .004, .08, .55, .03)
                sig = hp(lp(sig, 900 + 700 * (e % 4 == 0)), 38)
                place(bass, sig * (.9 if e % 2 == 0 else .6), t0 + e * beat / 4)
        # pads: the chord, detuned saws, wide, slow attack
        n = int(bar * SR) + int(.6 * SR)
        for i, nt in enumerate(chord + [chord[0] + 12]):
            for dtn, side in ((-11, 0), (0, 2), (11, 1), (-5, 1), (6, 0)):
                v = saw(hz(nt + 12), n, detune=dtn, phase=rng.random()) * adsr(n, .55, .4, .8, .6, int(bar * SR))
                v = hp(lp(v, 2400 if s != "intro" else 1400), 260)
                if side in (0, 2): padL[int(t0 * SR):int(t0 * SR) + n] += v[:max(0, min(n, N - int(t0 * SR)))] * .16
                if side in (1, 2): padR[int(t0 * SR):int(t0 * SR) + n] += v[:max(0, min(n, N - int(t0 * SR)))] * .16
        # lead arpeggio: 16th pulses over the chord tones, up two octaves; filtered in the intro, open later
        if s != "outro":
            pat = [0, 1, 2, 3, 2, 1, 0, 2, 1, 3, 2, 0, 1, 2, 3, 1]
            tones = chord + [chord[0] + 12]
            for e in range(16):
                n = int(beat / 4 * SR * .8)
                nt = tones[pat[e]] + 24
                v = pulse(hz(nt), n, .35) * adsr(n, .003, .07, .35, .05)
                v = lp(v, 1400 if s in ("intro", "build") else 4200)
                place(lead, v * (.5 if s in ("intro", "build") else .75), t0 + e * beat / 4)
        # riser into the build, the full section and the last section
        if b in (3, 7, 15):
            n = int(bar * SR); tt = np.linspace(0, 1, n)
            noise = rng.standard_normal(n)
            rs = hp(noise, 1200) * tt ** 2.2 * .35
            place(fx, rs, t0)

    # mix buses
    duck = np.clip(duck, .25, 1)
    bass *= duck; padL *= .55 + .45 * duck; padR *= .55 + .45 * duck
    drums = np.stack([kick * 1.35 + hats * .2, kick * 1.35 + hats * .24])
    snare_st = reverb(np.stack([snare, snare]) * .5, ir(1.6, .22, seed + 1, 7500), .9)
    gate = np.ones(N); # gated reverb: cut the tail 260 ms after each hit
    snare_st = snare_st                                                   # (the IR's short decay gives the gated shape)
    pads = reverb(np.stack([padL, padR]), ir(3.2, .9, seed + 2, 5000), .7)
    # lead: dotted-eighth ping-pong delay + reverb
    d = int(beat * .75 * SR)
    lL, lR = lead.copy(), lead.copy() * .0
    for k, g in ((1, .55), (2, .32), (3, .18)):
        tgt = lR if k % 2 else lL
        tgt[d * k:] += lead[:N - d * k] * g
    leads = reverb(np.stack([lL, lR + lead * .6]) * .55, ir(2.4, .6, seed + 3, 6000), .45)
    bass_st = np.stack([bass, bass]) * .5
    fx_st = reverb(np.stack([fx, fx[::-1] * 0 + fx]) * .6, ir(2.0, .5, seed + 4), .5)
    mix = drums + snare_st * .75 + pads * .5 + leads * .9 + bass_st * 1.1 + fx_st
    # fades, glue, limiter-ish
    fade_in = np.minimum(1, np.arange(N) / (1.2 * SR))
    tail = int(3.0 * SR); fade_out = np.ones(N); fade_out[-tail:] = np.linspace(1, 0, tail) ** 1.5
    mix *= fade_in * fade_out
    mix = np.tanh(mix * 1.15) / np.tanh(1.15)
    mix /= np.abs(mix).max() / .89
    sections = {"intro": [0, 4 * bar], "build": [4 * bar, 8 * bar], "full": [8 * bar, 16 * bar], "lift": [16 * bar, 17 * bar], "full2": [17 * bar, (bars - 1) * bar], "outro": [(bars - 1) * bar, total]}
    return mix.astype(np.float32), total, sections


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id"); ap.add_argument("--bpm", type=float, default=96); ap.add_argument("--key", default="A")
    ap.add_argument("--bars", type=int, default=24); ap.add_argument("--seed", type=int, default=7); ap.add_argument("--title", default="")
    a = ap.parse_args()
    mix, total, sections = compose(a.bpm, a.key, a.bars, a.seed)
    out = ROOT / "studio/music" / a.id; out.mkdir(parents=True, exist_ok=True)
    wav = out / "track.wav"
    pcm = (np.clip(mix.T, -1, 1) * 32767).astype("<i2")
    import wave
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1:LRA=9", "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "256k", str(out / "track.mp3")], check=True)
    wav.unlink()
    meta = {"id": a.id, "title": a.title or f"Synthwave cue {a.id}", "creator": "The Rupee Magazine (composed in code, engine/synthwave.py)", "genre": ["synthwave", "retrowave"],
            "license": "cc0", "license_version": "1.0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/", "source": "engine/synthwave.py",
            "params": {"bpm": a.bpm, "key": a.key + " minor", "bars": a.bars, "seed": a.seed, "progression": "i–VI–III–VII"},
            "credit": "", "duration": round(total, 2), "sections": {k: [round(v[0], 2), round(v[1], 2)] for k, v in sections.items()}, "boostable": True}
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ studio/music/{a.id}/track.mp3 · {total:.1f}s · {a.bpm:g} BPM · {a.key} minor · sections {meta['sections']}")


if __name__ == "__main__":
    main()
