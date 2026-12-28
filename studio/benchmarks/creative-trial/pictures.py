#!/usr/bin/env python3
"""The six cover pictures of the creative trial, once each, approved by Archit on 28 December 2026. Test branch only.

    pictures.py <out>     one request a cover, with production's model, size and fields. No retry: a failed one stays missing.
                          Prints no key and no prompt
"""
import base64, hashlib, json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "engine"))
MOST = 0.20                                     # US dollars for the whole run, by the engine's own estimate


def shown(path):
    return "data:image/jpeg;base64," + base64.b64encode((ROOT / path).read_bytes()).decode()


def main(out):
    import seedream
    key = os.environ.pop("SEEDANCE_API_KEYS", "").strip()
    if not key:
        sys.exit("no picture sign-in: stopped before any request")
    asks = json.loads((Path(__file__).parent / "pictures.json").read_text())
    cost = {n: seedream.estimate(1280 * 1600, len(a["ref"]), seedream.MODEL) for n, a in asks.items()}
    if len(asks) != 6 or sum(cost.values()) > MOST:
        sys.exit("not the six approved pictures: stopped before any request")
    out.mkdir(parents=True, exist_ok=True)
    made = {}
    for name, a in asks.items():
        payload = {"model": seedream.MODEL, "prompt": a["prompt"], "size": a["size"], "response_format": "url", "output_format": "png", "watermark": False}
        if a["ref"]:
            payload["image"] = [shown(r) for r in a["ref"]]
        made[name] = {"estimated_usd": cost[name], "made": False}
        try:
            result = seedream.request_image(key, payload)
            made[name].update(usage=result.get("usage"), size=(result.get("data") or [{}])[0].get("size"))
            content = seedream.download(result["data"][0]["url"])       # only the download may be tried again, never the purchase
            (out / f"{name}.png").write_bytes(content)
            made[name].update(made=True, sha256=hashlib.sha256(content).hexdigest())
        except seedream.AccessDenied as e:
            made[name]["error"] = str(e)
            print(f"{name}: {e} Nothing more is asked.")
            break
        except (seedream.ImageError, KeyError, IndexError, TypeError) as e:
            made[name]["error"] = f"{type(e).__name__}: {e}"
        finally:
            (out / "receipt.json").write_text(json.dumps(made, indent=1))
        print(f"{name}: made {made[name]['made']} {made[name].get('error', '')}")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
