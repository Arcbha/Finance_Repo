"""Seedream image client and usage receipts for the shared Studio role server."""
import argparse
import base64
from datetime import datetime
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from PIL import Image
from usage_report import IST

MODEL = "dola-seedream-5-5-261028"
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


def estimate(pixels, inputs):
    if pixels <= 1536 ** 2 * 1.05 ** 2:
        output = 0.020
    elif pixels <= 2048 ** 2 * 1.05 ** 2:
        output = 0.035
    else:
        output = 0.079
    return round(output + 0.008 * inputs, 6)


def generate(root, directory, key, slug, spec, *, post_kind):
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
    folder = (root / "studio").joinpath(*roots[target], "assets", "seedream")
    path = folder / f"{name}.png"
    if folder.resolve() != folder or path.is_symlink():
        raise ImageError("Image output must stay inside the studio workspace.")
    provenance = path.with_suffix(".seedream.json")
    if path.exists() or provenance.exists():
        if verified(path):
            return {"model": MODEL, "path": path.relative_to(root).as_posix(), "reused": True}
        raise ImageError("Use a fresh name for this image variant.")

    payload = {"model": MODEL, "prompt": prompt, "size": size, "response_format": "b64_json",
               "output_format": "png", "watermark": False}
    if refs:
        payload["image"] = [reference(root, ref) for ref in refs]
    request = Request(ENDPOINT, json.dumps(payload).encode(),
                      {"Authorization": f"Bearer {key.strip()}", "Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=180) as response:
            result = json.loads(response.read(40_000_000))
    except HTTPError as exc:
        advice = {401: "check the repository secret", 403: "check model activation and project access",
                  429: "check the project's rate limit or available quota"}
        suffix = advice.get(exc.code)
        raise ImageError(f"Seedream returned HTTP {exc.code}" + (f" · {suffix}." if suffix else ".")) from None
    usage = result.get("usage") or {}
    images = [item for item in result.get("data", []) if item.get("b64_json")]
    if not images:
        code = (result.get("error") or {}).get("code") or next(
            ((item.get("error") or {}).get("code") for item in result.get("data", []) if item.get("error")), None)
        suffix = f" ({code})" if isinstance(code, str) and re.fullmatch(r"[a-zA-Z0-9_.-]{1,80}", code) else ""
        raise ImageError(f"Seedream returned no usable image{suffix}.")
    count = usage.get("generated_images") or len(images)
    tokens = usage.get("output_tokens", usage.get("total_tokens"))
    inputs = usage.get("input_images", len(refs))
    reported_size = images[0].get("size") or size
    width, height = map(int, reported_size.split("x"))
    receipt = {"model": "seedream", "provider_model": MODEL, "role": target,
               "tokens": tokens if isinstance(tokens, int) else None, "tokens_partial": not isinstance(tokens, int),
               "images": count, "input_images": inputs, "spend": estimate(width * height, inputs) * count,
               "currency": "USD", "spend_estimated": True, "at": datetime.now(IST).isoformat()}
    with (directory / LOG).open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(receipt) + "\n")
    content = base64.b64decode(images[0]["b64_json"], validate=True)
    with Image.open(BytesIO(content)) as image:
        if image.format != "PNG":
            raise ImageError("Seedream returned an unexpected image format.")
        image.verify()
    folder.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix(".tmp")
    pending.write_bytes(content)
    pending.replace(path)
    provenance.write_text(json.dumps({"model": MODEL, "sha256": sha256(content).hexdigest()}) + "\n")
    return {"model": MODEL, "path": path.relative_to(root).as_posix(), "usage": receipt}


def verified(path):
    try:
        meta = json.loads(path.with_suffix(".seedream.json").read_text())
        return meta["model"] == MODEL and meta["sha256"] == sha256(path.read_bytes()).hexdigest()
    except (OSError, ValueError, KeyError, TypeError):
        return False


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
            require_asset(root, option.get("seedreamAsset"), cover_assets)
    elif cover_only or (new_carousel and first) or ("cover" in roles and not selecting) or kind == "poster":
        poster = json.loads((cover_folder / "poster.json").read_text())
        require_asset(root, poster.get("seedreamAsset"), cover_assets)

    if spec.is_file() and not checkpoint and (first or "slide" in roles) and not cover_only:
        for index, slide in enumerate(json.loads(spec.read_text())["slides"][1:], 2):
            paths = slide.get("seedreamAssets") or []
            output = [carousel / "out" / f"{index:02d}.{ext}" for ext in ("png", "mp4")]
            rendered = any(path.is_file() and path.stat().st_mtime >= start for path in output)
            requires_art = slide.get("image") or slide.get("type") in {"clip", "photo", "news", "meme"} or (
                slide.get("art") and slide.get("medium") not in {"type", "chart", "map"}
            )
            if rendered and (new_carousel or selecting) and requires_art and not paths:
                raise ImageError(f"Slide {index} needs its Seedream artwork sources in seedreamAssets.")
            for name in paths:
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
    args = parser.parse_args()
    reply = call_role_server("seedream-image", json.dumps({"target": args.target, "name": args.name,
                             "prompt": args.prompt, "refs": args.ref, "size": args.size}))
    if reply.get("error"):
        sys.exit(reply["error"])
    print(json.dumps(reply))


if __name__ == "__main__":
    main()
