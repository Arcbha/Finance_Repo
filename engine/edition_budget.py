"""Guard the existing Flash relay per run and worker stage, including cache reads."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY = json.loads((ROOT / "studio/model-routing.json").read_text())["primary"]["edition_limits"]


def family(slug, kind):
    if slug and Path(slug).name == slug:
        path = ROOT / "studio/carousels" / slug / "carousel.json"
        if path.is_file():
            try:
                value = json.loads(path.read_text()).get("edition")
                if value in POLICY["runs"]:
                    return value
            except (ValueError, OSError):
                pass
        for prefix, key in (
            ("premarket-", "pre"),
            ("postmarket-", "post"),
            ("stock-", "stock"),
            ("midday-", "explained"),
            ("evening-", "explained"),
        ):
            if slug.startswith(prefix):
                return key
    return {
        "carousel": "explained",
        "premarket": "pre",
        "postmarket": "post",
        "midday": "explained",
        "evening": "explained",
    }.get(kind)


def total(usage):
    return sum(int(usage.get(k) or 0) for k in ("input", "output", "cache_read", "cache_write"))


def stage_limit(stage):
    prefix = stage.lower().split("-")[0]
    return POLICY["stages"].get(prefix, POLICY["stages"]["default"])


def compact(messages):
    """Keep the brief, complete tool exchanges and latest ten turns. Remove old write payloads."""
    removed = 0
    for msg in messages[1:-20]:
        if msg["role"] != "assistant":
            continue
        for block in msg["content"]:
            if block.get("type") != "tool_use" or block.get("name") not in ("write", "edit"):
                continue
            args = block["input"]
            for key in ("content", "old", "new"):
                value = args.get(key)
                if isinstance(value, str) and len(value) > 512:
                    args[key] = value[:120] + " … [earlier payload omitted, read file if needed]"
                    removed += len(value) - len(args[key])
    return removed
