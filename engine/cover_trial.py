"""Only the explicitly selected, running build can opt into the cover pilot."""
import json
import os
from pathlib import Path
import re

QUEUE = Path(__file__).resolve().parents[1] / "studio/schedule/build"
KINDS = {"premarket", "midday", "postmarket", "evening", "carousel"}


def active(slug):
    request = os.environ.get("REQ", "")
    if not slug or slug != os.environ.get("SLUG") or not re.fullmatch(r"build-[A-Za-z0-9_-]+", request):
        return False
    try:
        data = json.loads((QUEUE / f"{request}.json").read_text())
    except (ValueError, OSError):
        return False
    return (isinstance(data, dict) and data.get("status") == "running" and data.get("slug") == slug
            and data.get("kind") in KINDS and data.get("trial") == "4_cover_build")


def brief(slug):
    if not active(slug):
        return ""
    return (f"\nFor this request only, the engine owns cover composition. In the existing poster-artist call write "
            f"studio/posters/{slug}-cover/cover-spec.json alongside the strategy and palette. "
            "Use the contract at the top of engine/cover_build.py. Keep approved copy, two distinct ideas and palette. "
            "Reuse one approved picture via art.src for one option. At most one new Seedream image across both options. "
            "Preserve the existing cover selection checkpoint.\n")


def planner(slug):
    text = brief(slug)
    if not text:
        return ""
    return (text + f"Run python3 engine/cover_build.py check {slug}, then python3 engine/cover_build.py options {slug}. "
            "Skip the normal cover-options worker. Keep all audits and review. On failure, preserve files and report "
            "the failing check. Never retry purchases or force switches. All other stages stay unchanged.\n")
