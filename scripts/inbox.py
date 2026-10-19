#!/usr/bin/env python3
"""Process references/queue → references/inbox (run by .github/workflows/inbox.yml).

Queue item = references/queue/<stem>.json
  link:   {"url", "note", "tags", "added"}            → yt-dlp → references/inbox/<source>-<id>.mp4
  upload: {"file", "name", "note", "tags", "added"}   → references/queue/<file> moved to references/inbox/upload-<stem>.mp4
Success: queue files removed, references/inbox/<id>.json written (url + note for the studier).
Failure: references/queue/<stem>.error.txt in plain words; the item stays until Retry/Remove in RM Inbox.
Items that already have an .error.txt are skipped (Retry deletes it).
"""
import json, os, re, shutil, subprocess, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE, INBOX = ROOT / "references/queue", ROOT / "references/inbox"
SOURCES = {"twitter": "x", "instagram": "ig", "youtube": "yt"}
FMT = "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/bv*[height<=1080]+ba/b[height<=1080]/b"
UPLOAD_HINT = "Download the video on your phone and use “Or upload the video” in RM Inbox."


def plain_error(stderr: str) -> str:
    s = stderr.lower()
    last = next((l for l in reversed(stderr.strip().splitlines()) if l.startswith("ERROR")), stderr.strip()[-300:])
    if "429" in s or "rate-limit" in s or "rate limit" in s or "too many requests" in s:
        why = "X/Instagram rate-limited the download server (GitHub's machines share an IP)."
    elif "sign in to confirm" in s or "not a bot" in s:
        why = "YouTube blocked the download server with its “confirm you're not a bot” wall."
    elif "login" in s or "log in" in s or "cookies" in s or "private" in s or "age" in s and "restricted" in s:
        why = "This post sits behind a login wall (private, age-restricted or Instagram's login requirement)."
    elif "no video could be found" in s or "no video formats" in s or "there's no video" in s:
        why = "There is no video in this post (it may be images or a GIF)."
    elif "unsupported url" in s:
        why = "This link isn't a supported video page."
    elif "404" in s or "not found" in s or "deleted" in s or "unavailable" in s:
        why = "The post was not found — it may be deleted or the link is wrong."
    elif "max-filesize" in s or "larger than max" in s:
        why = "The video is bigger than 500 MB."
    else:
        why = "The download failed for a reason the studio didn't recognise."
    return f"{why}\n{UPLOAD_HINT}\n\nTechnical detail: {last.strip()}\n"


def probe(path: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                        "-of", "json", str(path)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("The file isn't a readable video.")
    j = json.loads(r.stdout)
    st = (j.get("streams") or [{}])[0]
    if not st.get("width"):
        raise RuntimeError("The file has no video track.")
    return {"width": st["width"], "height": st["height"], "duration": round(float(j["format"].get("duration", 0)), 2)}


def to_mp4(src: Path, dst: Path):
    """Copy mp4 as is; remux/transcode anything else to H.264 mp4 (≤1080p)."""
    if src.suffix.lower() == ".mp4":
        shutil.copyfile(src, dst)
        return
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "scale='min(1080,iw)':-2", "-c:v", "libx264", "-crf", "18",
                        "-preset", "veryfast", "-c:a", "aac", "-movflags", "+faststart", str(dst)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("The video couldn't be converted to MP4: " + r.stderr.strip()[-200:])


def download(url: str, tmp: Path) -> tuple[str, Path]:
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "--no-playlist", "--no-progress", "--max-filesize", "500M", "-f", FMT,
                        "--merge-output-format", "mp4", "-o", str(tmp / "%(extractor_key)s-%(id)s.%(ext)s"),
                        "--print", "after_move:filepath", url], capture_output=True, text=True, timeout=600)
    if r.returncode:
        raise RuntimeError(plain_error(r.stderr))
    f = Path(r.stdout.strip().splitlines()[-1])
    key, vid = f.stem.split("-", 1)
    src = SOURCES.get(key.lower(), re.sub(r"[^a-z0-9]", "", key.lower()) or "web")
    return f"{src}-{re.sub(r'[^A-Za-z0-9_-]', '_', vid)}", f


def process(stem: str, meta: dict, tmp: Path) -> str:
    if "file" in meta:
        src = QUEUE / meta["file"]
        if not src.exists():
            raise RuntimeError("The uploaded file is missing from the queue. Upload it again.")
        vid_id, origin = f"upload-{stem}", src
    else:
        vid_id, origin = download(meta["url"], tmp)
    dst = INBOX / f"{vid_id}.mp4"
    if dst.exists():
        info = {"duplicate": True}
    else:
        try:
            to_mp4(origin, dst)
            info = probe(dst)
        except BaseException:
            dst.unlink(missing_ok=True)  # never leave a half-made video behind
            raise
    rec = {"id": vid_id, "url": meta.get("url"), "file_name": meta.get("name"), "note": meta.get("note", ""), "tags": meta.get("tags", []),
           "added": meta.get("added"), "downloaded": datetime.now(timezone.utc).isoformat(timespec="seconds"), "queue_item": stem, **info}
    (INBOX / f"{vid_id}.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
    for p in QUEUE.glob(f"{stem}.*"):
        p.unlink()
    return vid_id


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
                vid_id = process(stem, meta, Path(td))
                done.append(vid_id)
                print(f"✓ {stem} → references/inbox/{vid_id}.mp4")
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
