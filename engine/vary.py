#!/usr/bin/env python3
"""engine/vary.py <slug> [--dry] — a slide that would look like a recent post gets its picture moved, before any review is paid for.

The page builder has few arrangements, so our posts measure close to each other: six saved posts of December 2026 stood at 0.74 to 0.85
against the last five (sameness.py calls 0.75 an echo). It was measured in the render's audit only as a taste signal, and as a stop at the
sign-off, after the review had been bought (premarket-2026-12-24, E-203, E-205). Here the slides are composed with the picture above and
below the words (free, about 15 s), measured against the last posts' slides, and the fewest slides that settle it are changed.

Left alone: slide 3 (its follow line and signature picture), the follow slide, slides made by hand, and any post a review has looked at.
"""
import copy
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import compose  # noqa: E402
import sameness  # noqa: E402

MOVES = ("top", "bottom")                      # both keep the picture's box wide, so a bought picture still fits
UNDER = sameness.ECHO_POST - 0.01              # the export adds the wordmark: a hair of room


def loudness(pick, sim, others):
    """how close the post would stand to the nearest recent one: the mean of its three closest slide pairs, as sameness.echo has it"""
    return max((sum(sorted((x for n, c in pick.items() for x in sim[n, c, o]), reverse=True)[:3]) / 3 for o in others), default=0)


def in_a_row(pick, start):
    """slides that stand beside one of the same arrangement"""
    at = {n: c if c != "now" else start[n] for n, c in pick.items()}
    return sum(at[n] == at.get(n + 1) for n in at)


def choose(start, free, sim, others, fits=lambda moves: True):
    """{slide: new arrangement}, as few as settle it; {} when nothing is loud or no move helps"""
    now = {n: "now" for n in start}
    base = loudness(now, sim, others)
    if base < UNDER:
        return {}, base, base
    tried = []
    for moves in itertools.product(("now", *MOVES), repeat=len(free)):
        pick = {**now, **{n: c for n, c in zip(free, moves) if c != start[n]}}
        changed = sum(c != "now" for c in pick.values())
        if changed and in_a_row(pick, start) <= in_a_row(now, start) + 1 and fits({n: c for n, c in pick.items() if c != "now"}):
            tried.append((loudness(pick, sim, others), changed, pick))
    good = [t for t in tried if t[0] < UNDER]
    if good:                                   # as few slides as will do, then the livelier order, then the least alike
        best = min(good, key=lambda t: (t[1], in_a_row(t[2], start), t[0]))
    else:
        best = min(tried, key=lambda t: (round(t[0], 2), t[1]), default=(base, 0, now))
        if best[0] > base - 0.02:
            return {}, base, base
    return {n: c for n, c in best[2].items() if c != "now"}, base, best[0]


def names_for(slides, moves):
    """{slide: `layout` name} for the moved slides: no name on more than two slides or on neighbours (carousel.layout_problems), or None"""
    have = {i: s.get("layout") for i, s in enumerate(slides, 1) if i not in moves}
    todo = sorted(moves)

    def go(k):
        if k == len(todo):
            return {n: have[n] for n in todo}
        n, used = todo[k], list(have.values())
        for x in sorted((x for x, comp in compose.COMPOSITION.items() if comp == moves[n]), key=used.count):
            if used.count(x) < 2 and x not in (have.get(n - 1), have.get(n + 1)):
                have[n] = x
                if got := go(k + 1):
                    return got
                del have[n]
        return None
    return go(0)


def others_of(slug):
    got = {o: [f for f in sorted((sameness.CAR / o / "out").glob("*.png")) if f.stem != "01"][:-1] for o in sameness.recent(slug, sameness.WINDOW)}
    return {o: [sameness._desc(f) for f in fs] for o, fs in got.items() if fs}


def forms_of(slug):
    """{post: [(page form, where its busy and calm parts are)]} of the last posts, for the pages code sets"""
    import likeness
    out = {}
    for o in sameness.recent(slug, sameness.WINDOW):
        ways = likeness.ways(ROOT, o)
        out[o] = [(ways[int(f.stem)]["form"], likeness.place(f)) for f in sorted((sameness.CAR / o / "out").glob("*.png")) if f.stem.isdigit() and int(f.stem) > 1 and ways.get(int(f.stem), {}).get("form")]
    return out


def shoot(d, spec, nums):
    """the slides as this spec sets them → {slide: descriptor}"""
    (d / "build/slides.html").write_text(compose.page(spec, d, nums))
    compose.render(d, nums, spec)
    return {n: sameness._desc(d / f"build/slide-{n}.png") for n in nums}


def crowded(d, spec, n):
    """a slide that does not fit its page as it is set now: compose.py's own check stops it"""
    try:
        shoot(d, spec, [n])
        return False
    except (SystemExit, ValueError):
        return True


def turned(slug):
    """bars that stand as a recent post's do, set another way (only a post with the drawn settings on, engine/art_direction.py) → one line, or ''"""
    import art_direction
    if not art_direction.on(art_direction.INNER, slug) or (ROOT / "studio/carousels" / slug / "cold-read.json").is_file():
        return ""
    return "; ".join(art_direction.turn_scales(slug, others_of(slug), forms_of(slug) if art_direction.is_open(slug) else None))


def run(slug, dry=False):
    """→ one line on what was changed, or "" """
    d = ROOT / "studio/carousels" / slug
    spec = json.loads((d / "carousel.json").read_text())
    slides, last = spec["slides"], len(spec["slides"])
    if (d / "cold-read.json").is_file() and not dry or not (d / "build/slides.html").is_file():
        return ""
    nums = [n for n in range(2, last) if compose.composable(slides[n - 1], n, last) and not (d / f"build/custom-{n}.html").is_file()
            and slides[n - 1].get("compose") is not False]
    others = others_of(slug)
    if not nums or not others:
        return ""
    keep = {f: f.read_bytes() for f in [d / "build/slides.html", *(d / f"build/slide-{n}.png" for n in nums)] if f.is_file()}
    start = {n: compose.arranged(slides[n - 1]) for n in nums}
    free = [n for n in nums if n != 3 and slides[n - 1].get("seedreamAssets")]
    try:
        shots = {(n, "now"): v for n, v in shoot(d, spec, nums).items()}
        for c in MOVES:
            trial = copy.deepcopy(spec)
            for n in free:
                trial["slides"][n - 1].update(composition=c)
            shots.update({(n, c): v for n, v in shoot(d, trial, free).items()} if free else {})
    finally:
        for f, data in keep.items():
            f.write_bytes(data)
    sim = {(n, c, o): sorted((float(v @ b) for b in bs), reverse=True)[:3] for (n, c), v in shots.items() for o, bs in others.items()}
    moves, was, now = choose(start, free, sim, list(others), lambda m: names_for(slides, m))
    if not moves:
        return f"likeness to recent posts {was:.2f}: nothing to change" if was < UNDER else f"likeness to recent posts {was:.2f}: no move of a picture settles it"
    for n, name in names_for(slides, moves).items():
        slides[n - 1]["layout"] = name
        slides[n - 1].pop("composition", None)
    if not dry:
        import paid_calls
        paid_calls.write_json(d / "carousel.json", spec)
    return (f"likeness to recent posts {was:.2f} → {now:.2f}: picture moved on slide "
            + ", ".join(f"{n} ({start[n]} → {c})" for n, c in moves.items()))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    print(run(sys.argv[1], "--dry" in sys.argv))
