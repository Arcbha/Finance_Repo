"""Bind the desk's observations to the copy and final carousel exports."""
import json
import re
from hashlib import sha256


def template(directory):
    from carousel import is_video, FORMAT_SLUG
    source = (directory / "carousel.json").read_bytes()
    slides = json.loads(source)["slides"]
    digest = sha256(source)
    fields = {"readerTakeaway": "", "rulesApplied": ""}
    if len(slides) >= 2 and not FORMAT_SLUG.match(directory.name) and slides[1]["type"] != "news":
        if slides[1]["type"] in ("statement", "figure", "end"):
            raise ValueError("slide 2 needs visual evidence instead of a standalone text or number slide")
        fields.update(proofKind="", proofEvidence="", comparableFigures=None)
    for n, slide in enumerate(slides, 1):
        video = is_video(slide)
        path = directory / "out" / (f"{n:02d}.mp4" if video else f"{n:02d}.png")
        if not path.is_file() or not path.stat().st_size:
            raise ValueError(f"missing or empty export {path.name}")
        digest.update(sha256(path.read_bytes()).digest())
        if video:
            fields[f"motion{n}"] = ""
        if n == 3 and slide["type"] != "end":
            fields["slide3Visual"] = ""
    return {"export": digest.hexdigest(), **fields}


def from_review(directory):
    """slide-review.json from the combined review of these exports (cold_read.py): the reviewer's own sentences, put where
    jobs.py done reads them. Nothing is made up: what the review did not say stays empty, and problems() names it."""
    review = json.loads((directory / "cold-read.json").read_text())
    desk = review.get("desk") if isinstance(review.get("desk"), dict) else {}
    motion = review.get("motion") if isinstance(review.get("motion"), dict) else {}
    if not motion.get("review"):
        # the loop is asked about once: a second look at other slides says nothing of it, and the passing review stands in poster.json. Run 15
        # of premarket-2026-12-23 had everything else and stopped on "describe motion1" (E-184)
        import cold_read
        got = cold_read.motion_part(directory.name)
        kept = str((json.loads((got[0] / "poster.json").read_text()).get("motion") or {}).get("review") or "") if got else ""
        motion = {"review": kept} if got and cold_read.motion_passed(got[0]) else motion
    said = {"readerTakeaway": " ".join(str(review.get(k) or "") for k in ("what", "soWhat")).strip(),
            "rulesApplied": desk.get("rule"), "slide3Visual": desk.get("slide3"), "motion1": motion.get("review")}
    out = {k: said.get(k) or v for k, v in template(directory).items()}
    (directory / "slide-review.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    return problems(directory)


def problems(directory):
    try:
        expected = template(directory)
        path = directory / "slide-review.json"
        review = json.loads(path.read_text()) if path.exists() else {}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return [f"cannot verify slide review: {exc}"]
    if not isinstance(review, dict) or review.get("export") != expected["export"]:
        return ["missing or stale slide-review.json — inspect final exports per engine/SLIDE-REVIEW.md"]
    errors = []
    seen = set()
    for field in expected:
        value = review.get(field)
        if field == "export":
            continue
        if field == "comparableFigures":
            if not isinstance(value, bool):
                errors.append("state whether slide 2 has comparable figures (true or false)")
            elif value and review.get("proofKind") != "graph":
                errors.append("use a graph for comparable figures on slide 2")
            continue
        if field == "proofKind":
            if value not in ("graph", "diagram", "photo", "document"):
                errors.append("slide 2 needs visual evidence, use a graph for comparable figures")
            continue
        if not isinstance(value, str) or len(set(re.findall(r"\w+", value.lower()))) < 5 or value.strip() in seen:
            errors.append(f"describe {field} specifically in slide-review.json")
        else:
            seen.add(value.strip())
    return errors


if __name__ == "__main__":
    import sys
    from pathlib import Path
    folder = Path(__file__).resolve().parents[1] / "studio/carousels" / sys.argv[1]
    print(json.dumps(template(folder), indent=2))
