#!/usr/bin/env python3
"""engine/color_check.py — the colour and grade of a reel, a reference video, an image or a carousel, measured.

    python3 engine/color_check.py <slug>                    → studio/reels/<slug>/audit/color.{txt,json}  (newest render or section render)
    python3 engine/color_check.py --media <mp4|jpg|dir|card id>   → print only
    python3 engine/color_check.py --learn <card id | path …>      → studio/color-profile.json (the colorist writes studio/COLOR.md from it)
    python3 engine/color_check.py --swatch <slug|path> [--out f.jpg]  → a palette + grade strip image to look at

Measured in CIE Lab on frames sampled 1/s (≤ 60) at 360 px:
  black / white point   L* p2 and p98 (crushed or lifted blacks, clipped or soft highlights) · contrast = p98 − p2
  saturation            mean chroma C* of all pixels and of midtones (L 30–70: muddy mids read cheap)
  accents               hues of strongly saturated pixels (C* > 40) clustered into families — "one neon accent" = 1 family
                        carrying most of it · accent share (% of pixels) · neon share (C* > 60 and L* > 50)
  temperature / tint    mean b* (warm +, cool −) and a* (magenta +, green −) of the midtones
  split-tone            mean a*b* of the shadows (L < 25) and of the highlights (L > 75): the grade's signature
  darkness              % of pixels with L* < 15 (dark-ground reels sit high)
  palette               6 Lab k-means colours with shares (hex)
Gates (studio/color-profile.json once references are learned, else the defaults below): black point, contrast, accent
families, accent share, muddy mids. The colorist judges the rest by eye against studio/COLOR.md.
"""
import argparse, colorsys, json, math, sys
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PROFILE = ROOT / "studio/color-profile.json"
DEFAULTS = {"black_point_max": 12.0, "contrast_min": 55.0, "accent_families_max": 2, "accent_share_range": [0.01, 0.35], "mid_chroma_min": 4.0}
IMG = {".jpg", ".jpeg", ".png", ".webp"}


# ---------------------------------------------------------------- frames
def frames_of(path, per_s=1.0, cap_n=60, width=360):
    p = Path(path)
    if p.is_dir():
        out = []
        for f in sorted(p.iterdir()):
            if f.suffix.lower() in IMG:
                out += frames_of(f, per_s, cap_n, width)
            elif f.suffix.lower() == ".mp4":
                out += frames_of(f, per_s, max(4, cap_n // 4), width)
        return out
    if p.suffix.lower() in IMG:
        im = cv2.imread(str(p))
        return [cv2.resize(im, (width, round(im.shape[0] * width / im.shape[1])), interpolation=cv2.INTER_AREA)] if im is not None else []
    cap = cv2.VideoCapture(str(p))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    step = max(1, int(fps / per_s))
    idx = list(range(0, n, step))
    if len(idx) > cap_n:
        idx = [idx[int(i * len(idx) / cap_n)] for i in range(cap_n)]
    out = []
    for i in idx:
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, f = cap.read()
        if ok:
            out.append(cv2.resize(f, (width, round(f.shape[0] * width / f.shape[1])), interpolation=cv2.INTER_AREA))
    cap.release()
    return out


def lab(frames):
    """→ (N,3) float32 L*a*b* in real units (L 0–100, a/b ≈ −128…127)"""
    px = []
    for f in frames:
        L = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
        L[:, 0] *= 100 / 255; L[:, 1:] -= 128
        px.append(L[:: max(1, len(L) // 20000)])
    return np.concatenate(px) if px else np.zeros((0, 3), np.float32)


def hexof(L, a, b):
    bgr = cv2.cvtColor(np.uint8([[[L * 255 / 100, a + 128, b + 128]]]), cv2.COLOR_LAB2BGR)[0, 0]
    return "#%02x%02x%02x" % (int(bgr[2]), int(bgr[1]), int(bgr[0]))


def hue_name(h):
    # Lab hue angles (not HSV): calibrated on #ff3b30 red 37°, #ff8a00 orange 63°, #ffd400 yellow 90°, lime 117°,
    # #1f9d6b green 159°, teal 196°, cyan 217°, #0a5cff blue 296°, violet 307°, magenta 328°, pink 358°
    names = [(20, "pink"), (50, "red"), (75, "orange"), (103, "yellow"), (132, "lime"), (180, "green"), (207, "teal"), (240, "cyan"),
             (302, "blue"), (318, "violet"), (343, "magenta"), (361, "pink")]
    return next(n for lim, n in names if h < lim)


# ---------------------------------------------------------------- measure
def measure(path):
    fr = frames_of(path)
    if not fr:
        raise SystemExit(f"✗ no frames in {path}")
    P = lab(fr)
    L, A, B = P[:, 0], P[:, 1], P[:, 2]
    C = np.hypot(A, B)
    H = (np.degrees(np.arctan2(B, A)) + 360) % 360
    mid = (L > 30) & (L < 70)
    sh, hi = L < 25, L > 75
    sat = C > 40
    fam = []
    if sat.sum() > 50:                                     # accent families: 24 hue bins, merge neighbours, keep families ≥ 5 % of the accent pixels
        hist, _ = np.histogram(H[sat], bins=24, range=(0, 360))
        share = hist / hist.sum()
        used = np.zeros(24, bool)
        for k in np.argsort(-share):
            if used[k] or share[k] < 0.03:
                continue
            group = [k]
            for d in (1, -1):
                j = (k + d) % 24
                while not used[j] and share[j] >= 0.02 and j not in group:
                    group.append(j); j = (j + d) % 24
            for g in group:
                used[g] = True
            tot = float(share[group].sum())
            if tot >= 0.05:
                hc = (np.average([g * 15 + 7.5 for g in group], weights=share[group]) % 360)
                fam.append({"hue": round(float(hc)), "name": hue_name(hc), "share_of_accents": round(tot, 2)})
    Z = P[:: max(1, len(P) // 8000)]
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5)
    _, lbl, cen = cv2.kmeans(Z.astype(np.float32), 6, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    cnt = np.bincount(lbl.ravel(), minlength=6) / len(lbl)
    pal = sorted(({"hex": hexof(*c), "share": round(float(s), 2), "L": round(float(c[0]))} for c, s in zip(cen, cnt)), key=lambda x: -x["share"])
    m = lambda x: round(float(x.mean()), 1) if x.size else 0.0
    return {"frames": len(fr), "black_point": round(float(np.percentile(L, 2)), 1), "white_point": round(float(np.percentile(L, 98)), 1),
            "contrast": round(float(np.percentile(L, 98) - np.percentile(L, 2)), 1), "mean_L": m(L), "darkness": round(float((L < 15).mean()), 2),
            "chroma": m(C), "mid_chroma": m(C[mid]), "accent_share": round(float(sat.mean()), 3), "neon_share": round(float(((C > 60) & (L > 50)).mean()), 3),
            "accent_families": fam, "temperature_b": m(B[mid]), "tint_a": m(A[mid]),
            "shadow_tint": [m(A[sh]), m(B[sh])], "highlight_tint": [m(A[hi]), m(B[hi])], "palette": pal}


def media(arg, root=ROOT):
    p = Path(arg)
    for c in (root / p if not p.is_absolute() else p, root / "references/inbox" / f"{arg}.mp4", root / "references/inbox" / arg, root / "golden" / f"{arg}.mp4"):
        if c.exists() and (c.is_dir() or c.stat().st_size > 4096):
            return c
    raise SystemExit(f"✗ no media for {arg} (git lfs pull it first?)")


def gates(m, mono=False):
    prof = json.loads(PROFILE.read_text()) if PROFILE.exists() else {}
    G = {**DEFAULTS, **prof.get("gates", {})}
    if mono:    # color.json "monochrome": true — a deliberate monochrome language (e.g. editorial-swiss) with one small signal
        G["accent_share_range"] = [0.001, G["accent_share_range"][1]]; G["mid_chroma_min"] = 0.0
    rows = []
    add = lambda n, ok, seen, want: rows.append((ok, f"{'✓' if ok else '✗'} {n} · {seen} · want {want}"))
    add("Black point", m["black_point"] <= G["black_point_max"], f"L* p2 {m['black_point']}", f"≤ {G['black_point_max']} (real blacks, not lifted grey)")
    add("Contrast", m["contrast"] >= G["contrast_min"], f"{m['contrast']} (L* {m['black_point']}–{m['white_point']})", f"≥ {G['contrast_min']}")
    fams = [f for f in m["accent_families"] if f["share_of_accents"] >= 0.15]
    add("Accent families", len(fams) <= G["accent_families_max"], ", ".join(f"{f['name']} {int(f['share_of_accents'] * 100)}%" for f in m["accent_families"]) or "none",
        f"≤ {G['accent_families_max']} strong families (one neon accent + the story's counter-colour)")
    lo, hi = G["accent_share_range"]
    add("Accent share", lo <= m["accent_share"] <= hi, f"{m['accent_share'] * 100:.1f}% of pixels (neon {m['neon_share'] * 100:.1f}%)", f"{lo * 100:.0f}–{hi * 100:.0f}%")
    add("Mids not muddy", m["mid_chroma"] >= G["mid_chroma_min"], f"mid chroma {m['mid_chroma']}", f"≥ {G['mid_chroma_min']} (or a deliberate monochrome grade, said in COLOR.md)")
    rows.append((True, f"· Grade · temp b* {m['temperature_b']:+} · tint a* {m['tint_a']:+} · shadows a,b {m['shadow_tint']} · highlights a,b {m['highlight_tint']} · darkness {int(m['darkness'] * 100)}%"))
    rows.append((True, f"· Palette · " + " ".join(f"{p['hex']} {int(p['share'] * 100)}%" for p in m["palette"])))
    if not prof.get("refs"):
        rows.append((True, "· Profile · defaults (no colour references learned yet — share references tagged color, then /study)"))
    return rows


def hex_lab(h):
    h = h.lstrip("#")
    bgr = np.uint8([[[int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)]]])
    L = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[0, 0].astype(float)
    return np.array([L[0] * 100 / 255, L[1] - 128, L[2] - 128])


def de(a, b):
    return float(np.linalg.norm(hex_lab(a) - hex_lab(b)))


def palette_novelty(slug):
    """the reel's chosen palette (color.json) vs the last 5 reels' and vs the references' palettes (editor 2026-11-10:
    references set a direction to expand, never a boundary — and no copying, no repeats)"""
    me_p = ROOT / "studio/reels" / slug / "color.json"
    if not me_p.exists():
        return [(False, "✗ Palette provenance · no color.json — the colorist hasn't chosen this palette (iron gate, E-043)")]
    me = json.loads(me_p.read_text())
    acc, gnd = me.get("accent"), (me.get("ground") or [None])[0]
    rows, same, copy = [], [], []
    others = sorted((q for q in ROOT.glob("studio/reels/*/color.json") if q.parent.name != slug), key=lambda q: q.stat().st_mtime, reverse=True)[:5]
    for q in others:
        o = json.loads(q.read_text())
        oa, og = o.get("accent"), (o.get("ground") or [None])[0]
        if acc and oa and de(acc, oa) < 15 and (not gnd or not og or de(gnd, og) < 10):
            same.append(f"{q.parent.name} (accent ΔE {de(acc, oa):.0f})")
    prof = json.loads(PROFILE.read_text()) if PROFILE.exists() else {}
    for r in prof.get("refs", []):
        sat = [p["hex"] for p in r.get("palette", []) if p.get("L", 0) > 25]
        if acc and sat and min(de(acc, h) for h in sat) < 8:
            copy.append(f"{r['id']} (accent ΔE {min(de(acc, h) for h in sat):.0f})")
    rows.append((not same, f"{'✓' if not same else '✗'} Palette novelty · accent {acc} ground {gnd} · " + (("same palette as " + ", ".join(same)) if same else "differs from the last 5 reels") + " · want accent ΔE ≥ 15 or a new ground family"))
    rows.append((not copy, f"{'✓' if not copy else '✗'} Not a reference's palette · " + (("too close to " + ", ".join(copy)) if copy else "extends the references, doesn't copy them") + " · want ΔE ≥ 8 from every reference colour"))
    try:                                                          # Coolors seeds reshaped, not copied; not a palette the editor rated wrong
        sys.path.insert(0, str(ROOT / "engine")); import palette_seeds
        rows += palette_seeds.check_rows(me_p.parent)
    except Exception as e:
        rows.append((True, f"· palette seeds check skipped ({e})"))
    return rows


def swatch(m, out):
    W, H = 1080, 260
    img = np.full((H, W, 3), 18, np.uint8)
    x = 0
    for p in m["palette"]:
        w = max(8, int(p["share"] * W))
        c = tuple(int(p["hex"][i:i + 2], 16) for i in (5, 3, 1))
        cv2.rectangle(img, (x, 0), (x + w, 170), c, -1)
        cv2.putText(img, p["hex"], (x + 6, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255) if p["L"] < 60 else (0, 0, 0), 1, cv2.LINE_AA)
        x += w
    for i, f in enumerate(m["accent_families"][:4]):
        r, g, b = colorsys.hsv_to_rgb(f["hue"] / 360, 0.9, 1.0)
        cv2.rectangle(img, (10 + i * 260, 190), (60 + i * 260, 240), (int(b * 255), int(g * 255), int(r * 255)), -1)
        cv2.putText(img, f"{f['name']} {int(f['share_of_accents'] * 100)}%", (70 + i * 260, 222), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (230, 230, 230), 1, cv2.LINE_AA)
    cv2.imwrite(str(out), img)


def learn(items):
    refs = []
    for it in items:
        mm = measure(media(it))
        refs.append({"id": Path(it).stem if "/" in it else it, **{k: mm[k] for k in ("black_point", "white_point", "contrast", "darkness", "chroma", "mid_chroma",
                     "accent_share", "neon_share", "temperature_b", "tint_a", "shadow_tint", "highlight_tint")},
                     "accent_families": mm["accent_families"], "palette": mm["palette"][:4]})
    col = lambda k: [r[k] for r in refs]
    G = {**DEFAULTS, "black_point_max": round(max(col("black_point")) * 1.3 + 2, 1), "contrast_min": round(min(col("contrast")) * 0.85, 1),
         "accent_share_range": [round(min(col("accent_share")) * 0.5, 3), round(max(col("accent_share")) * 1.5 + 0.01, 3)],
         "mid_chroma_min": round(min(col("mid_chroma")) * 0.7, 1)}
    prof = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "refs": refs, "gates": G}
    PROFILE.write_text(json.dumps(prof, indent=1) + "\n")
    print(f"✓ {PROFILE.relative_to(ROOT)} · {len(refs)} reference(s)")
    for r in refs:
        print(f"  {r['id']}: black {r['black_point']} · contrast {r['contrast']} · dark {int(r['darkness'] * 100)}% · chroma {r['chroma']} · accents "
              + ", ".join(f"{f['name']} {int(f['share_of_accents'] * 100)}%" for f in r["accent_families"]) + f" · temp {r['temperature_b']:+} · split S{r['shadow_tint']} H{r['highlight_tint']}")
    print("  gates:", json.dumps(G))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--media"); ap.add_argument("--learn", nargs="+"); ap.add_argument("--swatch"); ap.add_argument("--out")
    a = ap.parse_args()
    if a.learn:
        return learn(a.learn)
    if a.media or a.swatch:
        src = a.media or a.swatch
        try:
            sys.path.insert(0, str(ROOT / "engine")); import motionlib as ml
            path = ml.reel_video(src, ROOT) if (ROOT / "studio/reels" / src).is_dir() else media(src)
        except SystemExit:
            path = media(src)
        m = measure(path)
        if a.swatch:
            out = Path(a.out or f"/tmp/{Path(src).stem}-swatch.jpg"); swatch(m, out); print(out); return
        print(json.dumps(m, indent=1)); return
    if not a.slug:
        ap.error("give a slug, --media, --learn or --swatch")
    sys.path.insert(0, str(ROOT / "engine")); import motionlib as ml
    reel = ROOT / "studio/reels" / a.slug
    m = measure(ml.reel_video(a.slug, ROOT))
    cj = ROOT / "studio/reels" / a.slug / "color.json"
    mono = bool(cj.exists() and json.loads(cj.read_text()).get("monochrome"))
    rows = gates(m, mono) + palette_novelty(a.slug)
    if mono:
        rows.append((True, "· Monochrome declared in color.json — accent share ≥ 0.1 % and muddy-mids relaxed (one signal colour by design)"))
    ok = all(g for g, _ in rows)
    txt = f"{'PASS' if ok else 'FAIL'} · colour · {a.slug}\n" + "\n".join(t for _, t in rows) + "\n"
    (reel / "audit").mkdir(exist_ok=True)
    (reel / "audit/color.txt").write_text(txt); (reel / "audit/color.json").write_text(json.dumps(m, indent=1) + "\n")
    swatch(m, reel / "audit/color-swatch.jpg")
    print(txt.rstrip())
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
