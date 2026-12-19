"""Phase 6. Reuse the selected cover only on an explicitly planned slide-three echo."""
import json
import shutil
from pathlib import Path

import seedream


def echo(root: Path, slug, number, slide):
    if number != 3 or slide.get("coverEcho") is not True or slide.get("artworkReference"):
        return None
    cover = root / "studio/posters" / f"{slug}-cover"
    try:
        poster = json.loads((cover / "poster.json").read_text())
        name = poster["coverTest"]["base"]
        seedream.require_asset(root, name, cover / "assets/seedream")
    except (OSError, KeyError, ValueError, TypeError):
        return None
    src = root / name
    meta = seedream.verified_metadata(src)
    if not meta:
        return None
    folder = root / "studio/carousels" / slug / "assets/seedream"
    if folder.resolve() != folder:
        return None
    folder.mkdir(parents=True, exist_ok=True)
    dst = folder / f"echo-{meta['sha256'][:16]}.png"
    sidecar = dst.with_suffix(".seedream.json")
    if not dst.exists() and not sidecar.exists():
        for old, new in [(src, dst), (src.with_suffix(".seedream.json"), sidecar)]:
            with old.open("rb") as source, new.open("xb") as target:
                shutil.copyfileobj(source, target)
    if not dst.is_symlink() and not sidecar.is_symlink() and seedream.verified_metadata(dst) == meta:
        return dst.relative_to(root).as_posix()


def record(folder, number, action, path, usage=None):
    usage = usage or {}
    with (folder / "image-trial.jsonl").open("a") as log:
        print(json.dumps(dict(slide=number, action=action, path=path, model=usage.get("provider_model"),
                              spend=usage.get("spend", 0 if action != "generated" else None))), file=log)
