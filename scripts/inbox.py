#!/usr/bin/env python3
"""Process references/queue → references/inbox (run by .github/workflows/inbox.yml).

A reference is one of three kinds:
  reel      one video                          → references/inbox/<id>.mp4
  image     one picture                        → references/inbox/<id>/01.jpg
  carousel  2+ slides, pictures and/or videos  → references/inbox/<id>/01.jpg, 02.mp4, 03.jpg … (in swipe order)
Every reference also gets references/inbox/<id>.json (kind, url, note, tags, slides) for the studier.

Queue item = references/queue/<stem>.json
  link:    {"url", "note", "tags", "added"}
           Instagram /p/ posts and X posts with photos go through gallery-dl (pictures + videos, in order), with
           yt-dlp as the fallback; reels, Shorts and YouTube go through yt-dlp. id = <source>-<post id>.
  upload:  {"files": [names in swipe order], "names": [original names], "note", "tags", "added"}  id = upload-<stem>
           (older single-video items: {"file", "name", …} — still accepted)
Success: queue files removed, references/inbox/<id>.json written.
Failure: references/queue/<stem>.error.txt in plain words; the item stays until Retry/Remove in RM Inbox.
Items that already have an .error.txt are skipped (Retry deletes it).
"""
import json, os, re, shutil, subprocess, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parent.parent
QUEUE, INBOX = ROOT / "references/queue", ROOT / "references/inbox"
SOURCES = {"twitter": "x", "instagram": "ig", "youtube": "yt"}
FMT = "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/bv*[height<=1080]+ba/b[height<=1080]/b"
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".gif"}          # an animated GIF is studied as a video


def public_src(url):
    """What a committed record may say about where a reference came from (editor 2026-12-08: the repo is public, so no
    Instagram links and no share-tracking query strings): Instagram → "instagram"; any other link loses its ?query."""
    if not url:
        return None
    host = (urlparse(url).hostname or "").lower()
    if host.endswith(("instagram.com", "instagr.am")):
        return "instagram"
    return url.split("?", 1)[0].split("#", 1)[0]


IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".avif", ".bmp", ".tif", ".tiff"}
MAX_SLIDES = 20
MAX_SIDE = 2000       # pictures are stored as JPEG, longest side ≤ 2000 px (same as RM Inbox's news screenshots)
UPLOAD_HINT = ("Quick fix: screenshot each slide and use “Or upload files” in RM Inbox. "
               "Lasting fix for Instagram: add the INBOX_COOKIES secret (studio/INBOX-COOKIES.md).")
COOKIES = os.environ.get("INBOX_COOKIES_FILE")          # Netscape cookies.txt from a logged-in (burner) account; set by the Action
COOKIES = COOKIES if COOKIES and Path(COOKIES).is_file() and Path(COOKIES).stat().st_size else None


def plain_error(stderr: str) -> str:
    s = stderr.lower()
    last = next((l for l in reversed(stderr.strip().splitlines()) if l.startswith("ERROR") or "error" in l.lower()), stderr.strip()[-300:])
    if "429" in s or "rate-limit" in s or "rate limit" in s or "too many requests" in s:
        why = "X/Instagram rate-limited the download server (GitHub's machines share an IP)."
    elif "sign in to confirm" in s or "not a bot" in s:
        why = "YouTube blocked the download server with its “confirm you're not a bot” wall."
    elif "login" in s or "log in" in s or "cookies" in s or "private" in s or "age" in s and "restricted" in s:
        why = ("Instagram asked the download server to log in" + (" — the saved INBOX_COOKIES login has expired; export a fresh one."
               if COOKIES else " (it does this to GitHub's servers at random)."))
    elif "no video could be found" in s or "no video formats" in s or "there's no video" in s or "no results" in s:
        why = "Nothing downloadable was found in this post."
    elif "unsupported url" in s:
        why = "This link isn't a supported post page."
    elif "404" in s or "not found" in s or "deleted" in s or "unavailable" in s:
        why = "The post was not found — it may be deleted or the link is wrong."
    elif "max-filesize" in s or "larger than max" in s:
        why = "The video is bigger than 500 MB."
    else:
        why = "The download failed for a reason the studio didn't recognise."
    return f"{why}\n{UPLOAD_HINT}\n\nTechnical detail: {last.strip()[-400:]}\n"


# ---------------------------------------------------------------- files
def probe(path: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                        "-of", "json", str(path)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("The file isn't a readable video.")
    j = json.loads(r.stdout)
    st = (j.get("streams") or [{}])[0]
    if not st.get("width"):
        raise RuntimeError("The file has no video track.")
    return {"width": st["width"], "height": st["height"], "duration": round(float(j["format"].get("duration", 0) or 0), 2)}


def to_mp4(src: Path, dst: Path):
    """Copy mp4 as is; remux/transcode anything else (mov, webm, gif …) to H.264 mp4 (≤1080 wide)."""
    if src.suffix.lower() == ".mp4":
        shutil.copyfile(src, dst)
        return
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "scale='min(1080,iw)':-2:flags=lanczos,format=yuv420p",
                        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-c:a", "aac", "-movflags", "+faststart", str(dst)],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{src.name}: the video couldn't be converted to MP4: " + r.stderr.strip()[-200:])


def to_jpg(src: Path, dst: Path) -> dict:
    """Any picture → RGB JPEG, longest side ≤ MAX_SIDE. Pillow first; ffmpeg for formats Pillow lacks (HEIC/AVIF)."""
    try:
        from PIL import Image, ImageOps
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im)
            if im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA")
                bg = Image.new("RGB", im.size, (255, 255, 255))
                bg.paste(im, mask=im.split()[-1])
                im = bg
            im = im.convert("RGB")
            im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
            im.save(dst, "JPEG", quality=88, optimize=True)
            return {"width": im.width, "height": im.height}
    except Exception:  # noqa: BLE001 — fall through to ffmpeg
        pass
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-frames:v", "1",
                        "-vf", f"scale='if(gt(iw,ih),min({MAX_SIDE},iw),-2)':'if(gt(iw,ih),-2,min({MAX_SIDE},ih))'", "-q:v", "3", str(dst)],
                       capture_output=True, text=True)
    if r.returncode or not dst.exists():
        raise RuntimeError(f"{src.name}: the picture couldn't be read. Export it as JPEG or PNG and upload again.")
    p = probe(dst)
    return {"width": p["width"], "height": p["height"]}


def kind_of(p: Path) -> str:
    e = p.suffix.lower()
    if e in VIDEO_EXT:
        return "video"
    if e in IMAGE_EXT:
        return "image"
    raise RuntimeError(f"{p.name}: not a video or picture (.{e.lstrip('.') or '?'}). Use MP4/MOV or JPEG/PNG.")


def natural(p: Path):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p.name)]


# ---------------------------------------------------------------- links
def post_id(url: str) -> str | None:
    """<source>-<post id> from the URL itself, so a link and its re-download always land on the same id."""
    u = urlparse(url)
    host = (u.hostname or "").lower().removeprefix("www.").removeprefix("m.")
    clean = lambda s: re.sub(r"[^A-Za-z0-9_-]", "_", s)
    if host.endswith("instagram.com"):
        m = re.search(r"/(?:p|reel|reels|tv)/([^/?#]+)", u.path)
        return f"ig-{clean(m.group(1))}" if m else None
    if host in ("x.com", "twitter.com", "mobile.twitter.com", "fxtwitter.com", "vxtwitter.com"):
        m = re.search(r"/status(?:es)?/(\d+)", u.path)
        return f"x-{m.group(1)}" if m else None
    if host.endswith("youtube.com"):
        m = re.search(r"/(?:shorts|live|embed)/([^/?#]+)", u.path)
        v = m.group(1) if m else (parse_qs(u.query).get("v") or [None])[0]
        return f"yt-{clean(v)}" if v else None
    if host == "youtu.be":
        return f"yt-{clean(u.path.strip('/'))}" if u.path.strip("/") else None
    return None


def gallery_first(url: str) -> bool:
    """Posts that can hold pictures (Instagram /p/, X statuses) go to gallery-dl first; reels and YouTube to yt-dlp."""
    u = urlparse(url)
    host = (u.hostname or "").lower()
    return ("instagram.com" in host and "/p/" in u.path) or (any(h in host for h in ("x.com", "twitter.com")) and "/status" in u.path)


def run_ytdlp(url: str, out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    host = (urlparse(url).hostname or "").lower()
    playlist = ["--no-playlist"] if "youtu" in host else ["--yes-playlist", "--playlist-items", f"1:{MAX_SLIDES}"]
    # photo slides: yt-dlp has no "format" for a picture, but it knows the picture as the slide's thumbnail (full size) —
    # keep going past picture slides and save every slide's thumbnail; a slide with a video keeps its video instead
    stills = ["--ignore-no-formats-error", "--write-thumbnail", "--convert-thumbnails", "jpg", "--no-write-playlist-metafiles"] if gallery_first(url) else []
    cookies = ["--cookies", COOKIES] if COOKIES else []
    r = subprocess.run([sys.executable, "-m", "yt_dlp", *playlist, *stills, *cookies, "--no-progress", "--max-filesize", "500M", "-f", FMT,
                        "--merge-output-format", "mp4", "-o", str(out / "%(playlist_index|0)s-%(extractor_key)s-%(id)s.%(ext)s"), url],
                       capture_output=True, text=True, timeout=600)
    by_stem = {}
    for p in out.iterdir():
        if p.suffix.lower() in VIDEO_EXT | IMAGE_EXT:
            by_stem.setdefault(p.stem, []).append(p)
    files = sorted((next((p for p in ps if p.suffix.lower() in VIDEO_EXT), ps[0]) for ps in by_stem.values()), key=natural)
    if not files:
        raise RuntimeError(plain_error(r.stderr or "yt-dlp found nothing"))
    return files


def run_gallerydl(url: str, out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    cookies = ["--cookies", COOKIES] if COOKIES else []
    r = subprocess.run([sys.executable, "-m", "gallery_dl", *cookies, "--range", f"1-{MAX_SLIDES}", "-D", str(out),
                        "-f", "{num:?//>03}{filename}.{extension}", url], capture_output=True, text=True, timeout=600)
    files = sorted((p for p in out.iterdir() if p.suffix.lower() in VIDEO_EXT | IMAGE_EXT), key=natural)
    if not files:
        raise RuntimeError(plain_error((r.stderr or "") + (r.stdout or "") or "gallery-dl found nothing"))
    return files


def download(url: str, tmp: Path) -> tuple[str, list[Path]]:
    order = [run_gallerydl, run_ytdlp] if gallery_first(url) else [run_ytdlp, run_gallerydl]
    errors = []
    for k, fn in enumerate(order):
        try:
            files = fn(url, tmp / f"dl{k}")
            break
        except subprocess.TimeoutExpired:
            errors.append(f"{fn.__name__}: timed out after 10 minutes")
        except RuntimeError as e:
            errors.append(str(e))
    else:
        raise RuntimeError(errors[0] if len(errors) == 1 else errors[0].split("\n\nTechnical detail:")[0]
                           + "\n\nTechnical detail: " + " | ".join(e.split("Technical detail: ")[-1].strip() for e in errors) + "\n")
    rid = post_id(url)
    if not rid:  # unknown site: fall back to yt-dlp's extractor-id file name (old behaviour)
        m = re.match(r"\d+-([^-]+)-(.+)$", files[0].stem)
        key, vid = (m.group(1), m.group(2)) if m else ("web", files[0].stem)
        rid = f"{SOURCES.get(key.lower(), re.sub(r'[^a-z0-9]', '', key.lower()) or 'web')}-{re.sub(r'[^A-Za-z0-9_-]', '_', vid)}"
    return rid, files[:MAX_SLIDES]


# ---------------------------------------------------------------- one queue item
def place(rid: str, srcs: list[Path]) -> tuple[str, dict]:
    """Write the reference into references/inbox. One video → <id>.mp4 (reel); anything else → <id>/NN.ext (image/carousel)."""
    kinds = [kind_of(p) for p in srcs]
    if len(srcs) == 1 and kinds[0] == "video":
        dst = INBOX / f"{rid}.mp4"
        if dst.exists():
            return "reel", {"duplicate": True}
        try:
            to_mp4(srcs[0], dst)
            info = probe(dst)
        except BaseException:
            dst.unlink(missing_ok=True)  # never leave a half-made video behind
            raise
        return "reel", {**info, "slides": [{"file": f"{rid}.mp4", "type": "video", **info}]}
    kind = "image" if len(srcs) == 1 else "carousel"
    folder = INBOX / rid
    if folder.exists() and any(folder.iterdir()):
        return kind, {"duplicate": True}
    folder.mkdir(parents=True, exist_ok=True)
    slides = []
    try:
        for n, (p, k) in enumerate(zip(srcs, kinds), 1):
            if k == "video":
                dst = folder / f"{n:02d}.mp4"
                to_mp4(p, dst)
                slides.append({"file": dst.name, "type": "video", **probe(dst)})
            else:
                dst = folder / f"{n:02d}.jpg"
                slides.append({"file": dst.name, "type": "image", **to_jpg(p, dst)})
    except BaseException:
        shutil.rmtree(folder, ignore_errors=True)
        raise
    return kind, {"width": slides[0]["width"], "height": slides[0]["height"],
                  "duration": round(sum(s.get("duration", 0) for s in slides), 2), "slides": slides}


def process(stem: str, meta: dict, tmp: Path) -> str:
    queued = []
    if "files" in meta or "file" in meta:
        names = meta.get("files") or [meta["file"]]
        if len(names) > MAX_SLIDES:
            raise RuntimeError(f"{len(names)} files — the limit is {MAX_SLIDES} per reference.")
        queued = [QUEUE / n for n in names]
        missing = [p.name for p in queued if not p.exists()]
        if missing:
            raise RuntimeError(f"Uploaded file(s) missing from the queue: {', '.join(missing)}. Upload again.")
        rid, srcs = f"upload-{stem}", queued
    else:
        rid, srcs = download(meta["url"], tmp)
    kind, info = place(rid, srcs)
    originals = meta.get("names") or ([meta["name"]] if meta.get("name") else [])
    learn_for = meta.get("learn_for") or "auto"        # RM Inbox "Who learns from this?" — /study routes on it
    rec = {"id": rid, "kind": kind, "learn_for": learn_for, "url": public_src(meta.get("url")), "file_name": originals[0] if originals else None,
           "file_names": originals if len(originals) > 1 else None, "note": meta.get("note", ""), "tags": meta.get("tags", []),
           "added": meta.get("added"), "action": meta.get("action"), "downloaded": datetime.now(timezone.utc).isoformat(timespec="seconds"), "queue_item": stem, **info}
    rec = {k: v for k, v in rec.items() if v is not None}
    (INBOX / f"{rid}.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
    for p in [QUEUE / f"{stem}.json", QUEUE / f"{stem}.error.txt", *queued, *QUEUE.glob(f"{stem}.*")]:
        p.unlink(missing_ok=True)
    return rid if kind == "reel" else f"{rid} ({kind}, {len(info['slides'])} slide{'s' if len(info['slides']) > 1 else ''})" if "slides" in info else f"{rid} ({kind}, duplicate)"


def reroute(stem: str, meta: dict) -> str:
    """RM Inbox "Your references" → change who learns from a reference already in the library.
    Queue item {"route": "<card id>", "learn_for": "<agent>"} → updates references/inbox/<id>.json and the index card;
    the card gets "rerouted": true so /study runs that agent's learn pass on it (then clears the flag)."""
    rid, lf = meta["route"], meta.get("learn_for") or "auto"
    ix_p = ROOT / "references/index.json"
    ix = json.loads(ix_p.read_text()) if ix_p.exists() else {"cards": []}
    card = next((c for c in ix.get("cards", []) if c.get("id") == rid), None)
    if card is None:
        raise RuntimeError(f"No reference called {rid} in the library yet — wait for its download, then choose again.")
    card["learn_for"], card["rerouted"] = lf, True
    ix["cards"].sort(key=lambda c: c["id"])                       # same one-card-per-line format as engine/ingest.py
    ix_p.write_text('{"version":1,\n"cards":[\n' + ",\n".join("  " + json.dumps(c, ensure_ascii=False, separators=(",", ":")) for c in ix["cards"]) + "\n]}\n")
    rec_p = INBOX / f"{rid}.json"
    if rec_p.exists():
        rec = json.loads(rec_p.read_text()); rec["learn_for"] = lf
        rec["action"] = meta.get("action") or "reference-reroute"
        rec_p.write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
    for q in [QUEUE / f"{stem}.json", QUEUE / f"{stem}.error.txt"]:
        q.unlink(missing_ok=True)
    return rid


def main():
    INBOX.mkdir(parents=True, exist_ok=True)
    done, failed = [], []
    items = sorted(p for p in QUEUE.glob("*.json")) if QUEUE.exists() else []
    with tempfile.TemporaryDirectory() as td:
        for j in items:
            stem = j.stem
            if (QUEUE / f"{stem}.error.txt").exists():
                continue
            try:
                meta = json.loads(j.read_text())
                if meta.get("route"):                      # a re-route, not a download
                    print(f"↻ {stem}: {reroute(stem, meta)} → learn_for {meta.get('learn_for')}")
                    continue
                (Path(td) / stem).mkdir()
                rid = process(stem, meta, Path(td) / stem)
                done.append(rid)
                print(f"✓ {stem} → references/inbox/{rid}")
            except RuntimeError as e:  # a problem with the link or file — plain words for the Status tab
                msg = str(e) if "Technical detail" in str(e) else f"{e}\n{UPLOAD_HINT}\n"
                (QUEUE / f"{stem}.error.txt").write_text(msg)
                failed.append(stem)
                print(f"✗ {stem}: {msg.splitlines()[0]}")
            except Exception as e:  # noqa: BLE001 — the studio's own fault, not the link's
                msg = ("The studio's download server hit a problem (not your link). Tap Retry. "
                       f"If it fails again, ask Claude Code to fix the inbox Action.\n\nTechnical detail: {e!r}\n")
                (QUEUE / f"{stem}.error.txt").write_text(msg)
                failed.append(stem)
                print(f"✗ {stem}: {msg.splitlines()[0]}")
    Path(os.environ.get("INBOX_DONE", "/dev/null")).write_text("\n".join(done) + ("\n" if done else ""))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write(f"### Inbox\n- downloaded: {', '.join(done) or 'none'}\n- failed: {', '.join(failed) or 'none'}\n")


if __name__ == "__main__":
    main()
