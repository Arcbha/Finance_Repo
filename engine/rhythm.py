#!/usr/bin/env python3
"""engine/rhythm.py — the SOUND clock of a reel: music beats (librosa) and spoken words (WhisperX), so the pacer can learn
how a reference lands its visual hits on the beat and on the words — not only how often it hits.

    python3 engine/rhythm.py beats <card id|mp4> [...]   → references/cards/<id>/audio.json  {tempo, beats, downbeats, onsets}
    python3 engine/rhythm.py words <card id|mp4> [...]   → references/cards/<id>/words.json  [{w, at, end}]  (WhisperX word timing)
    python3 engine/rhythm.py all <card id> [...]         → both

Setup once per machine: npm run studio:media-setup (requirements-media.txt). Words use WhisperX when it is installed
(forced alignment, ±20 ms) and fall back to faster-whisper word timestamps (±80 ms). Models download from Hugging Face the
first time. Both are free and run locally — no paid API.
Our own reels never need this: their word clock is the ElevenLabs alignment in timings.json.
"""
import json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import motionlib as ml  # noqa: E402


def card_dir(card):
    p = Path(card)
    d = ROOT / "references/cards" / (p.stem if p.suffix == ".mp4" else card)
    d.mkdir(parents=True, exist_ok=True)
    return d


def wav(video, sr=22050):
    out = Path(tempfile.mkdtemp()) / "a.wav"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", str(sr), str(out)], capture_output=True, text=True)
    if r.returncode or not out.exists() or out.stat().st_size < 1000:
        raise SystemExit(f"✗ {video}: no audio track ({r.stderr.strip()[-200:]})")
    return out


def beats(video):
    try:
        import librosa
        import numpy as np
    except ImportError:
        raise SystemExit("✗ librosa is not installed — npm run studio:media-setup")
    y, sr = librosa.load(str(wav(video)), sr=22050, mono=True)
    if float(np.abs(y).max()) < 1e-3:
        return {"tempo": None, "beats": [], "downbeats": [], "onsets": [], "silent": True}
    oenv = librosa.onset.onset_strength(y=y, sr=sr)
    tempo, bf = librosa.beat.beat_track(onset_envelope=oenv, sr=sr)
    bt = librosa.frames_to_time(bf, sr=sr)
    # downbeats: the strongest of every 4 beats, phase chosen by summed onset strength (no meter model needed for reels)
    down = []
    if len(bf) >= 8:
        phase = max(range(4), key=lambda k: float(oenv[bf[k::4]].sum()))
        down = bt[phase::4]
    of = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, backtrack=False)
    ot = librosa.frames_to_time(of, sr=sr)
    st = oenv[of] if len(of) else np.array([])
    strong = ot[st >= np.percentile(st, 75)] if len(st) else []
    r3 = lambda a: [round(float(x), 3) for x in a]
    return {"tempo": round(float(np.atleast_1d(tempo)[0]), 1), "beats": r3(bt), "downbeats": r3(down), "onsets": r3(ot), "strong_onsets": r3(strong),
            "duration": round(len(y) / sr, 2)}


def pcm16k(video):
    """mono float32 at 16 kHz straight from ffmpeg (no PyAV: faster-whisper's own decoder breaks on newer av releases)."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True)
    if r.returncode or len(r.stdout) < 16000:
        raise SystemExit(f"✗ {video}: no audio track")
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def words(video):
    a = pcm16k(video)
    try:
        import whisperx
        dev = "cpu"
        model = whisperx.load_model("small", dev, compute_type="int8")
        audio = a
        res = model.transcribe(audio, batch_size=8)
        al, meta = whisperx.load_align_model(language_code=res["language"], device=dev)
        res = whisperx.align(res["segments"], al, meta, audio, dev)
        out = [{"w": w["word"].strip(), "at": round(w["start"], 3), "end": round(w["end"], 3)} for s in res["segments"] for w in s.get("words", []) if "start" in w]
        return {"engine": "whisperx", "language": res.get("language"), "words": out}
    except ImportError:
        pass
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise SystemExit("✗ neither whisperx nor faster-whisper is installed — npm run studio:media-setup")
    m = WhisperModel("small", device="cpu", compute_type="int8")
    segs, info = m.transcribe(a, word_timestamps=True, vad_filter=True)
    out = [{"w": w.word.strip(), "at": round(w.start, 3), "end": round(w.end, 3)} for s in segs for w in (s.words or [])]
    return {"engine": "faster-whisper", "language": info.language, "words": out}


def sync(hits, marks, tol):
    """share of visual hits within tol seconds of a mark (beat, onset or word start)."""
    if not hits or not marks:
        return None
    return round(sum(1 for h in hits if min(abs(h - m) for m in marks) <= tol) / len(hits), 2)


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("beats", "words", "all"):
        print(__doc__)
        sys.exit(1)
    mode = sys.argv[1]
    for card in sys.argv[2:]:
        video, d = ml.ref_video(card, ROOT), card_dir(card)
        if mode in ("beats", "all"):
            b = beats(video)
            (d / "audio.json").write_text(json.dumps(b, indent=1) + "\n")
            print(f"✓ {d.relative_to(ROOT)}/audio.json · tempo {b['tempo']} · {len(b['beats'])} beats · {len(b['onsets'])} onsets")
        if mode in ("words", "all"):
            w = words(video)
            (d / "words.json").write_text(json.dumps(w, indent=1, ensure_ascii=False) + "\n")
            n, dur = len(w["words"]), (w["words"][-1]["end"] if w["words"] else 0)
            print(f"✓ {d.relative_to(ROOT)}/words.json · {w['engine']} · {n} words · {round(n / dur * 60) if dur else 0} wpm")


if __name__ == "__main__":
    main()
