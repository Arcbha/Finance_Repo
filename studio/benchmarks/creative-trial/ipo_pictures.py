#!/usr/bin/env python3
"""Slides 3 and 4 of the three-IPO storyboard, once more with a corrected order (Archit, 29 December 2026: buying needs no question tonight).
    Test branch only.

    ipo_pictures.py <out>     production's inner model with the bought cover as the reference, one request each. No retry. Prints no key or prompt
"""
import base64, hashlib, io, json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "engine"))
MOST = 0.15                                     # US dollars for the whole run, by the engine's own estimate


def main(out):
    import seedream
    from PIL import Image
    key = os.environ.pop("SEEDANCE_API_KEYS", "").strip()
    if not key:
        sys.exit("no picture sign-in: stopped before any request")
    asks = json.loads((Path(__file__).parent / "ipo-pictures-again.json").read_text())
    pixels = lambda a: int(a["size"].split("x")[0]) * int(a["size"].split("x")[1])  # noqa: E731
    cost = {n: seedream.estimate(pixels(a), len(a["ref"]), getattr(seedream, a["model"])) for n, a in asks.items()}
    if len(asks) != 2 or sum(cost.values()) > MOST:
        sys.exit("not the two corrected pictures: stopped before any request")
    out.mkdir(parents=True, exist_ok=True)
    made, cover = {}, (Path(__file__).parent / "ipo-cover.jpg").read_bytes()
    for name, a in asks.items():
        shown = []
        for r in a["ref"]:
            if r == "COVER":
                small = io.BytesIO()
                Image.open(io.BytesIO(cover)).convert("RGB").save(small, "JPEG", quality=92)
                shown.append(small.getvalue())
            else:
                shown.append((ROOT / r).read_bytes())
        payload = {"model": getattr(seedream, a["model"]), "prompt": a["prompt"], "size": a["size"], "response_format": "url", "output_format": "png",
                   "watermark": False, "image": ["data:image/jpeg;base64," + base64.b64encode(b).decode() for b in shown]}
        made[name] = {"estimated_usd": cost[name], "model": payload["model"], "made": False}
        try:
            result = seedream.request_image(key, payload)
            made[name].update(usage=result.get("usage"), size=(result.get("data") or [{}])[0].get("size"))
            content = seedream.download(result["data"][0]["url"])       # only the download may be tried again, never the purchase
            (out / f"{name}.png").write_bytes(content)
            made[name].update(made=True, sha256=hashlib.sha256(content).hexdigest())
        except (seedream.ImageError, KeyError, IndexError, TypeError) as e:
            made[name]["error"] = f"{type(e).__name__}: {e}"
        (out / "receipt.json").write_text(json.dumps(made, indent=1))
        print(f"{name}: made {made[name]['made']} {made[name].get('error', '')}")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
