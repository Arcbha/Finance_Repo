"""Seedream image client and usage receipts for the shared Studio role server."""
import argparse
import base64
import fcntl
from datetime import datetime
from hashlib import sha256
from http.client import HTTPException
from io import BytesIO
import json
from pathlib import Path
import re
import socket
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from PIL import Image

import paid_calls
from usage_report import IST

MODEL = "dola-seedream-5-5-261028"
FLASH = "dola-seedream-5-0-flash-260915"
ENDPOINT = "https://ark.ap-southeast.bytepluses.com/api/v3/images/generations"
SIZES = ("1280x1600", "1536x1536", "1600x1280", "1152x2048", "2048x1152")
NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")
FORMAT = {"PNG": "png", "JPEG": "jpeg", "WEBP": "webp"}
LOG = "seedream-measurements.jsonl"


class ImageError(ValueError):
    pass


def reference(root, name):
    path = (root / name).resolve()
    parts = path.relative_to(root).parts
    if parts[:2] not in {
        ("news", "inbox"), ("studio", "artwork"), ("studio", "editor-assets"),
        ("studio", "carousels"), ("studio", "posters"), ("studio", "reels"),
        ("studio", "chat"), ("studio", "popculture"), ("studio", "library"),
    } and parts[:1] != ("references",):
        raise ImageError("Use an artwork or story reference inside the studio workspace.")
    if path.stat().st_size > 10_000_000:
        raise ImageError("Resize image references to 10 MB or less.")
    content = path.read_bytes()
    with Image.open(BytesIO(content)) as image:
        fmt = FORMAT.get(image.format)
    if not fmt:
        raise ImageError("Use PNG, JPEG or WebP references.")
    return f"data:image/{fmt};base64,{base64.b64encode(content).decode()}"


def estimate(pixels, inputs, model=MODEL):
    if model == FLASH:
        return 0.018
    if pixels <= 1536 ** 2 * 1.05 ** 2:
        output = 0.020
    elif pixels <= 2048 ** 2 * 1.05 ** 2:
        output = 0.035
    else:
        output = 0.079
    return round(output + 0.008 * inputs, 6)


def slide_route(spec):
    target, number, reason = spec.get("target"), spec.get("slide_number"), spec.get("refine")
    if target != "slide":
        if number is not None or reason is not None:
            raise ImageError("Slide number and 5.5 refinement apply to carousel slides only.")
        return MODEL, None
    if number is None:
        match = re.fullmatch(r"slide-0*([1-9]\d*)(?:-[a-z0-9-]+)?", spec["name"])
        number = int(match[1]) if match else None
    if type(number) is not int or number < 2:
        raise ImageError("Pass --slide-number with the actual slide number (2 or higher).")
    if reason is not None and (not isinstance(reason, str) or not reason.strip() or len(reason) > 300):
        raise ImageError("Give a short visual review reason when refining a slide with 5.5.")
    if number == 2 and not reason:
        import post_budget
        if post_budget.phase_on("6_image_trial"):
            return FLASH, number
    return (FLASH if number >= 3 and not reason else MODEL), number


class AccessDenied(ImageError):
    pass


class OutcomeUnknown(ImageError):
    """the request left and no answer came back: it may have been billed"""


class AnswerLost(OutcomeUnknown):
    """an answer came back but broke on the way (cut off or not JSON): the picture may be billed and can't be fetched again"""


class ModelNotOpen(ImageError):
    pass


def download(url, tries=4):
    """the made picture from its link, retried on a broken transfer (no purchase is repeated)"""
    import time
    last = None
    for i in range(tries):
        try:
            with urlopen(Request(url), timeout=120) as response:
                return response.read()
        except (HTTPException, OSError) as exc:
            last = exc
            time.sleep(2 * (i + 1))
    raise AnswerLost(f"Seedream made the picture but its download failed {tries} times ({type(last).__name__}); "
                     "the link is kept in the sent note.")


def request_image(key, payload):
    request = Request(ENDPOINT, json.dumps(payload).encode(),
                      {"Authorization": f"Bearer {key.strip()}", "Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=180) as response:
            result = json.loads(response.read())
        if not isinstance(result, dict):
            raise ValueError
        return result
    except HTTPError as exc:
        if exc.code in (502, 504):
            raise OutcomeUnknown(f"Seedream returned HTTP {exc.code} after the request was sent.") from None
        try:
            code = (json.loads(exc.read(16_384)).get("error") or {}).get("code")
        except (OSError, ValueError, AttributeError):
            code = None
        if exc.code == 404 and code == "ModelNotOpen":
            raise ModelNotOpen(f"Seedream model {payload['model']} is not activated in BytePlus.") from None
        advice = {401: "check the repository secret", 403: "check model activation and project access",
                  429: "check the project's rate limit or available quota"}
        suffix = advice.get(exc.code)
        if exc.code in (401, 403):
            category = str(code).lower()
            if any(word in category for word in ("balance", "overdue", "arrears", "payment")):
                suffix = "check BytePlus billing and available credits"
            elif "quota" in category:
                suffix = "check model quota"
            elif exc.code == 403:
                suffix = "check BytePlus billing, model activation and project permissions"
            raise AccessDenied(f"Seedream returned HTTP {exc.code} · {suffix}.") from None
        raise ImageError(f"Seedream returned HTTP {exc.code}" + (f" · {suffix}." if suffix else ".")) from None
    except (HTTPException, ValueError) as exc:
        raise AnswerLost(f"Seedream's answer arrived broken ({type(exc).__name__}).") from None
    except OSError as exc:
        if isinstance(getattr(exc, "reason", exc), (ConnectionRefusedError, socket.gaierror)):
            raise ImageError("Seedream could not be reached; nothing was sent.") from None
        raise OutcomeUnknown("Seedream did not answer after the request was sent.") from None


def request_digest(root, model, size, prompt, refs):
    hashes = [sha256(reference(root, ref).encode()).hexdigest() for ref in refs]
    return sha256(json.dumps([model, size, prompt.strip(), hashes]).encode()).hexdigest()


def asset_name(root, folder, base, spec):
    """the file name for this brief: `base`, or base-<hash> when `base` already holds the picture of another brief. A post planned
    again kept its old picture, or failed on "Changed image brief", because the name was only the slide number (2026-12-23)."""
    meta = verified_metadata(folder / f"{base}.png")
    if not meta or not meta.get("request_sha256") or not spec["prompt"].strip():
        return base
    digest = request_digest(root, slide_route({**spec, "name": base})[0], spec.get("size", SIZES[0]), spec["prompt"], spec["refs"])
    # a picture bought on the fallback model keeps the asked model's digest, so the asked model is the right one to compare
    return base if digest == meta["request_sha256"] else f"{base[:73]}-{digest[:6]}"


def generate(root, directory, key, slug, spec, *, post_kind):
    # Concurrent workers can resume the same asset before a receipt is written.
    lock_name = sha256(json.dumps([slug, spec.get("target"), spec.get("name")]).encode()).hexdigest()
    with (directory / f".seedream-{lock_name}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return _generate(root, directory, key, slug, spec, post_kind=post_kind)


def _generate(root, directory, key, slug, spec, *, post_kind):
    if not key:
        raise ImageError("Seedream is unavailable. Check the SEEDANCE_API_KEYS repository secret.")
    name, target, prompt = spec.get("name"), spec.get("target"), spec.get("prompt")
    refs, size = spec.get("refs", []), spec.get("size", SIZES[0])
    if not isinstance(name, str) or not NAME.fullmatch(name):
        raise ImageError("Give the image a lowercase name with letters, digits and hyphens.")
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 6000:
        raise ImageError("Pass an image brief of up to 6,000 characters.")
    if not isinstance(refs, list) or len(refs) > 10 or not all(isinstance(ref, str) for ref in refs):
        raise ImageError("Pass at most ten local image references.")
    if size not in SIZES:
        raise ImageError("Use a supported Studio image size.")
    roots = {
        "cover": ("posters", slug if post_kind == "poster" else f"{slug}-cover"),
        "slide": ("carousels", slug),
        "reel": ("reels", slug),
    }
    if not isinstance(target, str) or target not in roots:
        raise ImageError("Select a cover, slide or reel image.")
    model, slide_number = slide_route(spec)
    folder = (root / "studio").joinpath(*roots[target], "assets", "seedream")
    path = folder / f"{name}.png"
    if folder.resolve() != folder or path.is_symlink():
        raise ImageError("Image output must stay inside the studio workspace.")
    provenance = path.with_suffix(".seedream.json")
    pending, sent = path.with_suffix(".tmp"), path.with_suffix(".seedream-sent.json")
    inputs_data = [reference(root, ref) for ref in refs]
    digest = request_digest(root, model, size, prompt, refs)
    if not path.exists() and pending.is_file() and provenance.is_file():     # died between the receipt and the rename: finish it
        try:
            whole = json.loads(provenance.read_text())["sha256"] == sha256(pending.read_bytes()).hexdigest()
        except (OSError, ValueError, KeyError):
            whole = False
        if whole:
            pending.replace(path)
    if path.exists() or provenance.exists():
        if (meta := verified_metadata(path)) is not None:
            if spec.get("refine") and meta["model"] != MODEL:
                raise ImageError("Give the 5.5 refinement a new asset name.")
            if meta.get("slide_number") not in (None, slide_number):
                raise ImageError("Give artwork for each slide its own asset name.")
            if meta.get("request_sha256") not in (None, digest):
                raise ImageError("Changed image brief. Choose a new name for the variant.")
            return {"model": meta["model"], "path": path.relative_to(root).as_posix(), "reused": True}
        raise ImageError("Use a fresh name for this image variant.")

    if target == "slide":
        for other in folder.glob("*.seedream.json"):
            record = verified_metadata(other.with_suffix("").with_suffix(".png"))
            if record and record.get("request_sha256") == digest:
                raise ImageError(f"Duplicate brief for {other.name}. Keep that asset or choose a distinct subject.")
    # a link, not the picture inside the JSON: a 2K picture as base64 was cut off in transit twice (premarket-2026-12-23-v9,
    # IncompleteRead) after it had been made — the link is saved first and only the download is retried, never the purchase
    payload = {"model": model, "prompt": prompt, "size": size, "response_format": "url",
               "output_format": "png", "watermark": False}
    if refs:
        payload["image"] = inputs_data
    # the note is on disk before the request leaves; it stays only when nobody knows whether the picture was made and billed
    try:
        before = json.loads(sent.read_text())
    except (OSError, ValueError):
        before = {}
    saved = before.get("url") if before.get("request_sha256") == digest and paid_calls.age_s(before) < 23 * 3600 else None
    if saved:                                    # made and paid in an earlier run, only its download broke: fetch, never buy
        try:
            content = download(saved, tries=2)
        except AnswerLost:
            content = None
        if content:
            return {**finish(root, path, pending, provenance, sent, content, before.get("model") or model, digest, slide_number),
                    "reused": True}              # its receipt was written when it was bought
    if before.get("request_sha256") == digest and not paid_calls.dead(before):
        raise ImageError(f"This {name} request already left at {before.get('at')} and its outcome is unknown. Not bought again in this run.")
    import art_direction
    if target in ("cover", "slide") and post_kind != "poster" and art_direction.on(art_direction.APPROACHES, slug):       # off: no limit but today's
        import picture_limits
        w, h = map(int, size.split("x"))
        if why := picture_limits.refuse(root, slug, target, slide_number, estimate(w * h, len(refs), model)):
            raise ImageError(f"Not bought: {why}.")

    def buy(body):                          # each request is approved against what is left of a guarded trial (engine/spend_guard.py), and only then sent
        import spend_guard
        w, h = map(int, size.split("x"))
        try:
            held = spend_guard.hold("seedream", estimate(w * h, len(refs), body["model"]), minutes=4, root=root)
        except spend_guard.Stop as exc:
            raise ImageError(str(exc)) from None
        try:
            return request_image(key, body)
        except (AnswerLost, OutcomeUnknown):
            raise                           # it may have been billed: it stays in the book at its full price
        except ImageError:
            spend_guard.settle(held, 0, root=root)
            raise

    folder.mkdir(parents=True, exist_ok=True)
    sent.write_text(json.dumps({"request_sha256": digest, **paid_calls.stamp()}) + "\n")
    fallback, lost = False, 0
    try:
        try:
            try:
                result = buy(payload)
            except AnswerLost as exc:           # known lost, unlike a timeout: the next run would buy it again anyway, so once more now
                print(f"{name}: {exc} Asked once more.", file=sys.stderr)
                lost = 1
                result = buy(payload)
        except ModelNotOpen:
            if model != FLASH:
                raise
            model, fallback = MODEL, True
            result = buy({**payload, "model": model})
    except AnswerLost:                          # answered (so probably billed) but unreadable: counted in the spend
        w, h = map(int, size.split("x"))
        with (directory / LOG).open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"model": "seedream", "provider_model": model, "role": target, "images": 0,
                                     "lost_answers": lost + 1, "spend": round(estimate(w * h, len(refs), model) * (lost + 1), 6),
                                     "currency": "USD", "spend_estimated": True, "at": datetime.now(IST).isoformat()}) + "\n")
        raise
    except OutcomeUnknown:
        raise
    except ImageError:                      # a refusal: nothing was made
        sent.unlink(missing_ok=True)
        raise
    usage = result.get("usage") or {}
    images = [item for item in result.get("data") or [] if item.get("b64_json") or item.get("url")]
    if images and images[0].get("url") and not images[0].get("b64_json"):
        try:
            sent.write_text(json.dumps({**json.loads(sent.read_text()), "url": images[0]["url"], "model": model}) + "\n")
        except (OSError, ValueError):
            pass
    if not images:
        sent.unlink(missing_ok=True)
        code = (result.get("error") or {}).get("code") or next(
            ((item.get("error") or {}).get("code") for item in result.get("data") or [] if item.get("error")), None)
        suffix = f" ({code})" if isinstance(code, str) and re.fullmatch(r"[a-zA-Z0-9_.-]{1,80}", code) else ""
        raise ImageError(f"Seedream returned no usable image{suffix}.")
    count = usage.get("generated_images") or len(images)
    tokens = usage.get("output_tokens", usage.get("total_tokens"))
    inputs = usage.get("input_images", len(refs))
    reported_size = images[0].get("size") or size
    width, height = map(int, reported_size.split("x"))
    receipt = {"model": "seedream", "provider_model": model, "role": target,
               "tokens": tokens if isinstance(tokens, int) else None, "tokens_partial": not isinstance(tokens, int),
               "images": count, "input_images": inputs, "spend": round(estimate(width * height, inputs, model) * (count + lost), 6),
               "currency": "USD", "spend_estimated": True, "at": datetime.now(IST).isoformat()}
    if slide_number is not None:
        receipt["slide_number"] = slide_number
    if lost:
        receipt["lost_answers"] = lost          # possibly billed, so counted in spend
    if fallback:
        receipt["routing_reason"] = "Flash model not activated"
    elif spec.get("refine"):
        receipt["routing_reason"] = "5.5 visual refinement"
    with (directory / LOG).open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(receipt) + "\n")
    content = base64.b64decode(images[0]["b64_json"], validate=True) if images[0].get("b64_json") else download(images[0]["url"])
    out = finish(root, path, pending, provenance, sent, content, model, digest, slide_number)
    return {**out, "usage": receipt}



def finish(root, path, pending, provenance, sent, content, model, digest, slide_number):
    """the picture to disk: verified, PNG, receipt-before-rename; the sent note (and any link in it) goes once it is saved"""
    with Image.open(BytesIO(content)) as image:
        image.verify()
    with Image.open(BytesIO(content)) as image:
        if image.format != "PNG":                       # a link may serve another format: the studio keeps PNG
            out = BytesIO()
            image.convert("RGB").save(out, format="PNG")
            content = out.getvalue()
    pending.write_bytes(content)
    meta = {"model": model, "sha256": sha256(content).hexdigest(), "request_sha256": digest}
    if slide_number is not None:
        meta["slide_number"] = slide_number
    provenance.write_text(json.dumps(meta) + "\n")       # the receipt first, then the rename: a crash here is finished above
    pending.replace(path)
    sent.unlink(missing_ok=True)
    return {"model": model, "path": path.relative_to(root).as_posix()}


def verified_metadata(path):
    try:
        meta = json.loads(path.with_suffix(".seedream.json").read_text())
        now = sha256(path.read_bytes()).hexdigest()
        if meta["model"] in (MODEL, FLASH) and (meta["sha256"] == now or retouched(path, meta) == now):
            return meta
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None


def retouched(path, meta):
    """the hash of a bought picture cleaned by hand (a mark or a stray object painted out, the house rule), when its record says what was
    done and the picture as it was bought still stands beside it as <name>-bought.png; else None (E-581)"""
    r = meta.get("retouched") or {}
    first = path.with_name(f"{path.stem}-bought.png")
    if r.get("what") and first.is_file() and sha256(first.read_bytes()).hexdigest() == meta["sha256"]:
        return r.get("sha256")
    return None


def verified(path):
    return verified_metadata(path) is not None


def measurements(directory):
    log = directory / LOG
    if not log.is_file():
        return []
    return [json.loads(line) for line in log.read_text().splitlines() if line]


def require_asset(root, name, folder):
    if not isinstance(name, str):
        raise ImageError("Record the Seedream artwork path before finishing.")
    path = (root / name).resolve()
    if path.parent != folder.resolve() or not verified(path):
        raise ImageError(f"Use a verified Seedream source from {folder.relative_to(root)}.")


def require_editor_art(root, name, slug):
    if not isinstance(name, str):
        raise ImageError("Record the supplied artwork path.")
    folder = (root / "studio/editor-assets" / slug).resolve()
    path = (root / name).resolve()
    if path.is_file() and not path.is_relative_to(folder):
        # the artwork shelf copy (studio/artwork/<id>/) of the picture `art use` placed in editor-assets is the same
        # artwork: accept it when its bytes match a file there (postmarket-2026-12-08 failed on the path alone)
        import hashlib
        digest = hashlib.sha1(path.read_bytes()).hexdigest()
        if folder.is_dir() and any(f.is_file() and hashlib.sha1(f.read_bytes()).hexdigest() == digest for f in folder.iterdir()):
            folder = path.parent
    if not path.is_relative_to(folder) or not path.is_file():
        raise ImageError("Use artwork supplied in this post's editor-assets folder.")
    with Image.open(path) as image:
        image.verify()


def cover_source(root, spec, folder):
    """The cover's Seedream source: `seedreamAsset`, else the path the page already uses (`art`, `art.src`,
    `coverTest.base`) when it sits in the cover's assets/seedream folder. Workers often record only the page's
    path; four posts on 18-19 Dec failed the finishing gate for that alone, after all their spend (E-115)."""
    if isinstance(spec.get("seedreamAsset"), str):
        return spec["seedreamAsset"]
    art = spec.get("art")
    candidates = [art.get("src") if isinstance(art, dict) else art, (spec.get("coverTest") or {}).get("base")]
    cover = folder.parent.parent                         # studio/posters/<cover>/assets/seedream → the cover folder
    for name in candidates:
        if not isinstance(name, str) or not name.strip():
            continue
        name = name.strip().lstrip("/")
        for path in ((root / name), (cover / name)):
            if path.resolve().parent == folder.resolve() and path.is_file():
                return str(path.resolve().relative_to(root.resolve()))
    return None


def require_cover_art(root, spec, folder, slug):
    if spec.get("artworkReference"):
        require_editor_art(root, spec["artworkReference"], slug)
    else:
        require_asset(root, cover_source(root, spec, folder), folder)


def leader_photo(root, name, carousel, spec):
    """a real photo of a business leader, as the house rule asks (E-097): the file engine/leaders.py saved, recorded in `leaderFace` and
    named after a person of studio/leaders.json. Vedanta's finished post was failed for not being generated (midday-2026-12-19-v2, E-344)"""
    import compose
    if not isinstance(name, str) or not compose.who_is_it(name):
        return False
    faces = json.loads(spec.read_text()).get("leaderFace") or []
    path = (root / name).resolve()
    return path.is_file() and any(path == (carousel / str(x.get("photo"))).resolve() for x in (faces if isinstance(faces, list) else [faces])
                                  if isinstance(x, dict))


def verify_build(root, request, directory):
    """Require provider-produced artwork for new covers and newly rendered picture slides."""
    from build_now import cover_checkpoint

    slug, kind = request["slug"], request["kind"]
    cover_only = request.get("cover_only")
    selecting = kind == "revise" and (request.get("note") or "").startswith("Cover option ")
    carousel = root / "studio/carousels" / slug
    spec = carousel / "carousel.json"
    standalone = root / "studio/posters" / slug
    cover_name = slug if kind == "poster" or (not spec.is_file() and (standalone / "poster.json").is_file()) else f"{slug}-cover"
    cover_folder = root / "studio/posters" / cover_name
    cover_assets = cover_folder / "assets/seedream"
    roles = {item["role"] for item in measurements(directory)}
    checkpoint = spec.is_file() and cover_checkpoint(slug)
    start = datetime.fromisoformat(request["started"]).timestamp()
    first = any(p.is_file() and p.stat().st_mtime >= start for p in (carousel / "out/01.png", carousel / "out/01.mp4"))
    new_carousel = kind in {"carousel", "premarket", "postmarket", "midday", "evening"}
    if checkpoint and (new_carousel or cover_only or "cover" in roles):
        concepts = json.loads((cover_folder / "concepts/concepts.json").read_text())["concepts"]
        for option in concepts:
            require_cover_art(root, option, cover_assets, slug)
    elif cover_only or (new_carousel and first) or ("cover" in roles and not selecting) or kind == "poster":
        poster = json.loads((cover_folder / "poster.json").read_text())
        require_cover_art(root, poster, cover_assets, slug)

    if spec.is_file() and not checkpoint and (first or "slide" in roles) and not cover_only:
        for index, slide in enumerate(json.loads(spec.read_text())["slides"][1:], 2):
            paths = slide.get("seedreamAssets") or []
            output = [carousel / "out" / f"{index:02d}.{ext}" for ext in ("png", "mp4")]
            rendered = any(path.is_file() and path.stat().st_mtime >= start for path in output)
            requires_art = slide.get("image") or slide.get("type") in {"clip", "photo", "news", "meme"} or (
                slide.get("art") and slide.get("medium") not in {"type", "chart", "map"}
            )
            editor_art = slide.get("artworkReference")
            if editor_art:
                require_editor_art(root, editor_art, slug)
            if rendered and (new_carousel or selecting) and requires_art and not (paths or editor_art or slide.get("drawn")):
                raise ImageError(f"Slide {index} needs its Seedream artwork sources in seedreamAssets.")
            for name in paths:
                if not leader_photo(root, name, carousel, spec):
                    require_asset(root, name, carousel / "assets/seedream")


def budget(value):
    try:
        number = float(value)
    except (ValueError, TypeError):
        return None
    return number if 0 < number < float("inf") else None


def main():
    from studio_role import call_role_server

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=("cover", "slide", "reel"))
    parser.add_argument("name")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--ref", action="append", default=[])
    parser.add_argument("--size", choices=SIZES, default=SIZES[0])
    parser.add_argument("--slide-number", type=int, help="the position of this artwork in the carousel")
    parser.add_argument("--refine", metavar="REVIEW_REASON", help="retry a difficult slide with Seedream 5.5")
    args = parser.parse_args()
    reply = call_role_server("seedream-image", json.dumps({"target": args.target, "name": args.name,
                             "prompt": args.prompt, "refs": args.ref, "size": args.size,
                             "slide_number": args.slide_number, "refine": args.refine}))
    if reply.get("error"):
        sys.exit(reply["error"])
    print(json.dumps(reply))


if __name__ == "__main__":
    main()
