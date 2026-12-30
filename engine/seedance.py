"""Seedance cover-motion client (editor 2026-12-08, E-090): the cover's picture comes from Seedream, its motion from Seedance.

The cover loop is a real image-to-video take of the finished art plate (the cover with its type hidden), first frame = the
type-free plate (and the last frame too on models that take one), camera locked, the brief a list of physical actions of the objects in the picture (the engine idles, smoke
curls, a glint crosses the glass, the two bell halves strike and rebound). engine/poster.py composites the poster's type back
over every frame, so text never warps. Runs inside the shared Studio role server (the BytePlus key never reaches the agent).
"""
import base64
from datetime import datetime
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import socket
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from PIL import Image

import paid_calls
from seedream import LOG, ImageError, NAME, OutcomeUnknown
from usage_report import IST

TASKS = "https://ark.ap-southeast.bytepluses.com/api/v3/contents/generations/tasks"
FAST = "seedance-1-0-pro-fast-251015"    # DEFAULT (editor 2026-12-08: "switch to Pro Fast"): first frame only, camera_fixed,
                                         # silent; ≈ $1.0 per M tokens = ≈ $0.09 a 4 s 720p take. The loop's tail is eased back
                                         # into the plate by poster.py, so the seam stays clean without a last frame.
PRO = "seedance-1-0-pro-250528"          # not used now (first + last frame, ≈ $2.5/M); kept for a later switch
PRO15 = "seedance-1-5-pro-251215"        # bake-off candidate only (first + last frame); ≈ $0.05 a second (resellers, unconfirmed)
MINI = "dreamina-seedance-2-0-mini-260615"   # last fallback; ≈ $0.08 a second at 720p, 4 s minimum
MODELS = (FAST, PRO, PRO15, MINI)
LAST_FRAME = {PRO, PRO15, MINI}          # models that take a last frame (seamless by themselves)
RATES = {FAST: 1.0e-6, PRO: 2.52e-6}     # per token; the others are estimated per second
PER_SECOND = {PRO15: 0.05, MINI: 0.08}
# editor 2026-12-08: "Lets just go with 1.0 flash for now" — Pro Fast only: no silent fallback to a pricier model; if it is
# unavailable the loop stops with the error and SHAPES §5's code fallback applies.
FALLBACK = {FAST: None, PRO: None, PRO15: None, MINI: None}
FRAMES = 97                              # 1.0 pro takes 25 + 4n frames at 24 fps: 97 = 4.04 s
SHORT = 49                               # 2.04 s for half the tokens at the same 720p (phase 19_short_clip, Archit 2026-12-23)
POLL_S, WAIT_S = 6, 20 * 60


class ModelNotOpen(ImageError):
    pass


class TaskGone(ImageError):
    """the provider will never deliver this task"""


RIGID_LOCK = ("Rigid objects keep their shape and attachments throughout. Never twist, bend, stretch or morph machinery. "
            "Only named moving parts may rotate about their actual fixed axes. ")


def video_prompt(action, still="", avoid="", short=False):
    """the action list + the house locks. `action` is the poster's motion.action (what moves and how); `still` names what must not;
    `avoid` is why the last take was refused (engine/repair_round.py). short: the two-second take, one cycle in it."""
    if not isinstance(action, str) or not action.strip() or len(action) > 1500:
        raise ImageError("Give a motion action of up to 1,500 characters: what moves in the picture and how.")
    keep = f" Everything else stays perfectly still: {still.strip().rstrip('.')}." if still and still.strip() else \
        " Everything else stays perfectly still."
    if avoid and avoid.strip():
        keep += f" The last take was refused, this must not happen again: {avoid.strip().rstrip('.')[:300]}."
    return (f"{action.strip().rstrip('.')}.{keep} The ground, the floor, the sky and the background never move or shake. "
            "The camera is locked off: no zoom, no pan, no tilt, no camera shake, no parallax. "
            f"{RIGID_LOCK}"
            "Keep the exact art style, colours, lighting and framing of the image. Nothing is cut out or slid across the frame. "
            "No new objects, no text, no letters. The action is continuous and clearly visible from the first second to the "
            "last, and it repeats in a steady rhythm: "
            + ("one full cycle in two seconds, ending" if short else "two full cycles in four seconds, each one ending")
            + " back in the exact pose and position of this picture, so the clip loops seamlessly. It never slows to a stop.")


def _call(key, url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    request = Request(url, data, {"Authorization": f"Bearer {key.strip()}", "Content-Type": "application/json"},
                      method="POST" if payload is not None else "GET")
    try:
        with urlopen(request, timeout=120) as response:
            return json.loads(response.read(4_000_000))
    except HTTPError as exc:
        try:
            error = json.loads(exc.read(16_384)).get("error") or {}
        except (OSError, ValueError, AttributeError):
            error = {}
        code = error.get("code") if isinstance(error.get("code"), str) else None
        if exc.code == 404 and payload is None:
            raise TaskGone("Seedance no longer knows this task.") from None
        if exc.code in (502, 504):
            raise OutcomeUnknown(f"Seedance returned HTTP {exc.code} after the request was sent.") from None
        if exc.code == 404 and code == "ModelNotOpen":
            raise ModelNotOpen(f"Seedance model {payload and payload.get('model')} is not activated in BytePlus.") from None
        advice = {401: "check the repository secret", 403: "check model activation and project access",
                  429: "check the project's rate limit or available quota"}
        suffix = advice.get(exc.code) or (code if code and re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", code) else None)
        raise ImageError(f"Seedance returned HTTP {exc.code}" + (f" · {suffix}." if suffix else ".")) from None
    except OSError as exc:
        if isinstance(getattr(exc, "reason", exc), (ConnectionRefusedError, socket.gaierror)):
            raise ImageError("Seedance could not be reached.") from None
        raise OutcomeUnknown("Seedance did not answer.") from None


def payload(model, prompt, plate_uri, frames_wanted=FRAMES):
    roles = ("first_frame", "last_frame") if model in LAST_FRAME else ("first_frame",)
    frames = [{"type": "image_url", "image_url": {"url": plate_uri}, "role": role} for role in roles]
    body = {"model": model, "content": [{"type": "text", "text": prompt}, *frames], "resolution": "720p", "watermark": False}
    if model in (FAST, PRO):
        body.update(frames=frames_wanted, camera_fixed=True)
    elif model == PRO15:
        body.update(duration=4, generate_audio=False)
    else:
        body.update(duration=4, ratio="adaptive", generate_audio=False)
    return body


def estimate(model, tokens=None, seconds=4.04):
    if model in RATES:
        return round((tokens if isinstance(tokens, int) else 90_000) * RATES[model], 4)
    return round(PER_SECOND[model] * max(4.0, seconds), 4)


def wait(key, task_id, sleep=time.sleep, clock=time.monotonic):
    deadline = clock() + WAIT_S
    while True:
        task = _call(key, f"{TASKS}/{task_id}")
        status = task.get("status")
        if status == "succeeded":
            return task
        if status in {"failed", "expired", "cancelled"}:
            code = (task.get("error") or {}).get("code")
            suffix = f" ({code})" if isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", code) else ""
            raise TaskGone(f"Seedance task {status}{suffix}.")
        if clock() > deadline:
            raise ImageError("Seedance took longer than 20 minutes; the task is still queued at BytePlus.")
        sleep(POLL_S)


def download(url):
    if not isinstance(url, str) or not url.startswith("https://"):
        raise ImageError("Seedance returned no video URL.")
    try:
        with urlopen(Request(url), timeout=300) as response:
            return response.read(300_000_000)
    except (HTTPError, URLError):
        raise ImageError("The Seedance video could not be downloaded.") from None


def bought(out, plate_sha, prompts, model=FAST):
    """the receipt when the clip on disk was made from this plate by one of these prompts, else {}: such a clip is never paid again"""
    try:
        meta = json.loads(out.with_suffix(".seedance.json").read_text())
        # Changing house wording alone must never trigger a second paid take.
        known = {sha256(q.encode()).hexdigest() for p in prompts for q in (p, p.replace(RIGID_LOCK, "", 1))}
        same = meta["prompt_sha256"] in known and (meta["plate_sha256"], meta.get("asked", meta["model"])) == (plate_sha, model)
        return meta if same and meta["sha256"] == sha256(out.read_bytes()).hexdigest() else {}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def generate(root, directory, key, slug, spec, *, sleep=time.sleep):
    """spec: {"poster": <poster slug>, "name": <clip name>, "plate": <repo path>, "action": str, "still": str}.
    Writes studio/posters/<poster>/assets/seedance/<name>.mp4 + .seedance.json. The same plate and prompt are never paid twice."""
    if not key:
        raise ImageError("Seedance is unavailable. Check the SEEDANCE_API_KEYS repository secret.")
    poster, name, plate = spec.get("poster"), spec.get("name", "loop"), spec.get("plate")
    model = spec.get("model") or FAST
    if model not in MODELS:
        raise ImageError("Use a Studio Seedance model.")
    if poster not in (slug, f"{slug}-cover") and not str(poster).startswith(f"{slug}-cover"):
        raise ImageError("Animate this post's own cover or poster.")
    if not isinstance(name, str) or not NAME.fullmatch(name):
        raise ImageError("Give the clip a lowercase name with letters, digits and hyphens.")
    folder = root / "studio/posters" / poster
    plate_path = (root / str(plate)).resolve()
    if not plate_path.is_relative_to(folder.resolve()) or not plate_path.is_file():
        raise ImageError("The plate must be the poster's own rendered plate.")
    said, short = (spec.get("action"), spec.get("still") or "", spec.get("avoid") or ""), bool(spec.get("short")) and model in RATES
    prompt = video_prompt(*said, short=short)
    content = plate_path.read_bytes()
    with Image.open(BytesIO(content)) as image:
        fmt = {"PNG": "png", "JPEG": "jpeg", "WEBP": "webp"}.get(image.format)
        w, h = image.size
    if not fmt or not (0.4 <= w / h <= 2.5) or min(w, h) < 300:
        raise ImageError("The plate must be a PNG/JPEG/WebP of at least 300 px, aspect 0.4–2.5.")
    out_dir = folder / "assets/seedance"
    out = out_dir / f"{name}.mp4"
    meta_path = out.with_suffix(".seedance.json")
    plate_sha, prompt_sha = sha256(content).hexdigest(), sha256(prompt.encode()).hexdigest()
    meta = bought(out, plate_sha, [video_prompt(*said, short=x) for x in (True, False)], model)
    if meta:
        return {"model": meta["model"], "path": out.relative_to(root).as_posix(), "reused": True,
                "last_frame": meta["model"] in LAST_FRAME}
    uri = f"data:image/{fmt};base64,{base64.b64encode(content).decode()}"
    asked, fallback = model, False
    # the task is on disk from the moment it is asked for: a crash or a timeout while it renders picks the same task up again
    out_dir.mkdir(parents=True, exist_ok=True)
    sent = out.with_suffix(".seedance-sent.json")
    ask = {"plate_sha256": plate_sha, "prompt_sha256": prompt_sha, "asked": asked}
    try:
        before = json.loads(sent.read_text())
    except (OSError, ValueError):
        before = {}
    if {k: before.get(k) for k in ask} != ask or paid_calls.age_s(before) > 23 * 3600:      # clips are kept a day at BytePlus
        before = {}
    task = None
    if before.get("task"):
        try:
            task_id, model, fallback = before["task"], before["model"], before["model"] != asked
            task = wait(key, task_id, sleep=sleep)
        except TaskGone as exc:                       # failed, expired or unknown at the provider: a new take is the only way
            print(f"seedance: the earlier task did not deliver ({exc}); a new one is made")
            model, fallback = asked, False
    elif before and not paid_calls.dead(before):
        raise ImageError(f"This clip was already asked for at {before.get('at')} and no task id came back. Not bought again in this run.")
    if task is None:
        import cover_assess
        import spend_guard
        if why := cover_assess.clip_refused(slug, folder / "poster.png"):
            raise ImageError(why)
        while True:
            try:
                held = spend_guard.hold("seedance", estimate(model), minutes=20, root=root)
            except spend_guard.Stop as exc:
                sent.unlink(missing_ok=True)
                raise ImageError(f"{exc}. {cover_assess.KEPT}") from None
            sent.write_text(json.dumps({**ask, **paid_calls.stamp()}) + "\n")
            try:
                created = _call(key, TASKS, payload(model, prompt, uri, SHORT if short else FRAMES))
                break
            except ModelNotOpen:
                spend_guard.settle(held, 0, root=root)
                if spec.get("strict_model") or not FALLBACK.get(model):
                    sent.unlink(missing_ok=True)
                    raise
                model, fallback = FALLBACK[model], True
            except OutcomeUnknown:
                raise
            except ImageError:                        # a refusal: no task was made
                spend_guard.settle(held, 0, root=root)
                sent.unlink(missing_ok=True)
                raise
        task_id = created.get("id")
        if not isinstance(task_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,120}", task_id):
            raise ImageError("Seedance did not return a task id.")
        sent.write_text(json.dumps({**ask, **paid_calls.stamp(), "task": task_id, "model": model}) + "\n")
        task = wait(key, task_id, sleep=sleep)
    video = download((task.get("content") or {}).get("video_url"))
    tokens = (task.get("usage") or {}).get("completion_tokens")
    seconds = task["frames"] / 24 if task.get("frames") else float(task.get("duration") or 4)
    receipt = {"model": "seedance", "provider_model": model, "role": "cover-motion",
               "tokens": tokens if isinstance(tokens, int) else None, "tokens_partial": not isinstance(tokens, int),
               "videos": 1, "seconds": round(seconds, 2), "spend": estimate(model, tokens, seconds), "currency": "USD",
               "spend_estimated": True, "at": datetime.now(IST).isoformat()}
    if fallback:
        receipt["routing_reason"] = f"{asked} not activated"
    with (Path(directory) / LOG).open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(receipt) + "\n")
    pending = out.with_suffix(".tmp")
    pending.write_bytes(video)
    pending.replace(out)
    meta_path.write_text(json.dumps({"model": model, "asked": asked, "task": task_id, "sha256": sha256(video).hexdigest(),
                                     "plate_sha256": plate_sha, "prompt_sha256": prompt_sha, "prompt": prompt}) + "\n")
    sent.unlink(missing_ok=True)
    return {"model": model, "path": out.relative_to(root).as_posix(), "usage": receipt, "last_frame": model in LAST_FRAME}
