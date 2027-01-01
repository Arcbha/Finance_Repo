#!/usr/bin/env python3
"""engine/rehearse.py — the controller's stages after slide copy, run offline before a paid build (Archit 2026-12-23: "preempt the
constraints earlier"; tests 11–15 of premarket-2026-12-22 each stopped, after paying, at a failure the next stage could have shown).

Every stage from `copy` to `done` runs its REAL controller command (produce.stages_for) in a scratch copy of the repository, with
stand-ins for the four paid answers: Opus (the answer a paid build saved for the post, else the last cover plan), Seedream (saved pictures), Seedance (a saved loop) and
Sonnet (a passing or a failing review). No key reaches the scratch copy and git may not use the network there, so nothing is
bought, pushed or published. A stage that fails is reported and worked round, so one run gives the whole list.

  python3 engine/rehearse.py --suite premarket|regression|recovery|editions|all    many cases, one failure report (engine/rehearse_suite.py)
  python3 engine/rehearse.py <slug>                    the post as saved (a redo: what was finished before stays)
  python3 engine/rehearse.py <slug> --fresh            a brand-new post with the same story: only what the plan and the slide
                                                       words write is kept, everything an earlier planner left behind is dropped
      --review pass|fail     the stand-in review (default pass; fail = two findings, the build must stop at review)
      --review repair        the stand-in review names words, a cover line and the clip; the repair round answers them, then it passes
      --review reader        the stand-in review finds only reader confusions (desk, freshness, clip pass): the post must finish as
                             needs-repair (Archit 2026-12-23, engine/reader_accept.py), never as ready
      --fault leader         the creative answer never names the leader: no picture may be bought
      --fault photo          no photo of the leader is found: the art stage must stop before a slide picture is bought
      --fault image          Seedream refuses every slide picture: the art stage must not pass
      --fault clip           Seedance's clips hardly move: both are refused, and the post must finish with its still cover as
                             needs-repair (engine/still_cover.py), never as ready
      --until <stage>        stop after this stage
      --from <stage>         start there on the saved work, as a resume does (`--from render`: the pages the last build set are
                             kept, as on GitHub; from `copy` the art stage sets them again and hides an old page — test 20, E-160)
      --redo [stages]        the next build request itself (produce.py run, --redo=stages) on the saved verdicts and rounds: what it
                             takes up, repairs and asks for
      --carry <stages>       with --redo: finished stages kept although one before re-ran (the request's controller_keep)
      --keep <dir>           leave the scratch copy there to look at (else it is removed)
      --json <file>          the report as data

Exit 0 = every stage passed (with --review fail / --fault: the build stopped where it must); 1 = the list of what would stop it.
Any edition: the slug only needs carousel.json with written slide words, notes.md and facts.json.
"""
import argparse
import base64
import fcntl
import hashlib
import itertools
import json
import math
import os
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ("png", "jpg", "jpeg", "webp", "mp4", "mov", "gif", "wav", "mp3", "zip")
HEAVY = ("carousels", "posters", "reels", "flowviz", "previews")     # old posts' pictures stay out of the scratch copy
RECENT = 14                                                          # …except the last posts', which the audit compares with
SECRET = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL|_AUTH", re.I)
FROM = "copy"
# what the plan (editorial_coordinator.merge) and the slide words (slide_build) write: all a brand-new post has at `copy`
SLIDE_KEYS = ("type", "component", "cite", "who", "heading", "title", "dek", "sub", "text", "block", "copy", "bullets", "rows", "items",
              "picture", "fact", "follow", "line", "kicker", "art", "motif", "builtBy", "lockedCopy", "blockFixed", "marketMoves", "layout", "whoTold")
SPEC_KEYS = ("slides", "structure", "caption", "picks", "plannedBy")
POST_FILES = ("notes.md", "facts.json", "facts.md", "sources.json", "gift-nifty.json", "market-gate.json", "market-evidence.json")


def git(*a, cwd=None, **k):
    return subprocess.run(["git", *a], cwd=cwd or ROOT, capture_output=True, text=True, **k)


def new_copy(keep=None):
    """an empty worktree at a name no other copy has → its path. Every copy was once called "repo": git files them under that name and gives a
    freed one out again, so one run's `prune` threw away the entry another run had just been given ("unable to write new index file", E-618).
    One process at a time prunes and adds; the lock lies in the git folder all copies share, so a dry run inside a replay waits for it too"""
    if keep:
        sb = Path(keep)
    else:
        top = Path(tempfile.mkdtemp(prefix="rehearse-"))
        sb = top / top.name
    common = git("rev-parse", "--git-common-dir").stdout.strip()
    with open((ROOT / common if common else Path(tempfile.gettempdir())) / "rm-copies.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if sb.exists():
            git("worktree", "remove", "--force", str(sb))
            shutil.rmtree(sb, ignore_errors=True)
        git("worktree", "prune")
        for wait in (1, 3, 9, 0):              # git's own lock: with four replays side by side the free check broke on it, let the post
            r = git("worktree", "add", "-q", "--detach", "--no-checkout", str(sb), "HEAD")       # through, and an old build changed its
            if not r.returncode or not wait:                                                    # result card by card (E-465)
                break
            time.sleep(wait)
    if r.returncode:
        raise SystemExit("no scratch copy: " + r.stderr.strip()[-300:])
    return sb


def lent():
    """the folder of pictures a replay lends every build, or None: outside a replay the newest posts' pictures stand in"""
    at = os.environ.get("RM_LENT_PICTURES")
    return Path(at) if at and Path(at).is_dir() else None


def scratch(slug, keep=None, photo=True):
    """a worktree without the old posts' pictures, plus this checkout's uncommitted engine changes (3 s instead of minutes)"""
    sb = new_copy(keep)
    posts = [p.split("/")[2] for p in git("ls-files", "studio/carousels/*/carousel.json").stdout.split()]
    dated = sorted((p for p in posts if re.search(r"\d{4}-\d{2}-\d{2}", p)), key=lambda p: re.search(r"\d{4}-\d{2}-\d{2}", p).group(0))
    rules = ["/*"] + [f"!/studio/{h}/**/*.{x}" for h in HEAVY for x in MEDIA]
    rules.append("/studio/carousels/*/contact.jpg")                  # the recent-posts sheet shows the last PUBLISHED posts, whatever their age
    for p in {*dated[-RECENT:], slug}:
        rules += [f"/studio/carousels/{p}/**", f"/studio/posters/{p}*/**"]        # "/**": a folder rule loses to the file rules above
    import sameness                                                  # the likeness to them is measured on their slides: without these no
    rules += [f"/studio/carousels/{p}/out/*.png" for p in sameness.recent(slug, sameness.WINDOW)]      # rehearsal could show E-203
    git("sparse-checkout", "set", "--no-cone", "--stdin", cwd=sb, input="\n".join(rules) + "\n")
    r = git("checkout", "-q", "HEAD", cwd=sb)
    if r.returncode:
        raise SystemExit("no scratch copy: " + r.stderr.strip()[-300:])
    changed = (git("diff", "--name-only", "HEAD").stdout + git("ls-files", "-o", "--exclude-standard").stdout).splitlines()
    for f in changed:
        if f.startswith("engine/") or f == "studio/model-routing.json":
            if (ROOT / f).is_file():
                (sb / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / f, sb / f)
    up = sb / "engine/upscale.py"                    # the AI upscaler takes minutes a picture without a GPU; the size is what counts
    up.write_text(up.read_text().replace("elif not lanczos and setup(", "elif False and setup("))
    face = next((p for p in sorted(((lent() or sb) / "studio/carousels").glob("*/assets/leaders/*")) if p.suffix in (".jpg", ".png")), None) \
        or next((sb / "studio/posters").glob("*/assets/seedream/*.png"), None)
    who = sb / "engine/leaders.py"                   # the photo search needs the open web: a saved picture answers it
    found = (face.resolve().as_uri(), "https://example.invalid/stand-in-photo") if photo and face else (None, None)
    who.write_text(who.read_text().replace("def record(slug, fetch=wiki_photo):", f"def record(slug, fetch=lambda *a: {found!r}):"))
    return sb


def next_slug(slug):
    m = re.match(r"(.+-)(\d{4}-\d{2}-\d{2})$", slug)
    again = re.match(r"(.+-v)(\d+)$", slug)                          # a test copy's next version is a draft of the same post
    return m.group(1) + (date.fromisoformat(m.group(2)) + timedelta(1)).isoformat() if m else \
        again.group(1) + str(int(again.group(2)) + 1) if again else slug + "-new"


def fresh(sb, slug):
    """the same story under a new slug, holding only what the stages before `copy` write → the new slug (`replaces`: the post is not
    judged a copy of the one it was made from)"""
    new = next_slug(slug)
    src, dst = sb / "studio/carousels" / slug, sb / "studio/carousels" / new
    for old in (dst, sb / "studio/posters" / f"{new}-cover"):
        shutil.rmtree(old, ignore_errors=True)
    dst.mkdir(parents=True)
    for f in POST_FILES:
        if (src / f).is_file():
            (dst / f).write_text((src / f).read_text().replace(slug, new))
    spec = json.loads((src / "carousel.json").read_text())
    slides = [{k: s[k] for k in SLIDE_KEYS if k in s} for s in spec["slides"]]
    if len(slides) > 1:
        slides[1]["slot"] = "data"                                   # editorial_coordinator.merge writes these two
    if len(slides) > 2:
        slides[2]["slot"] = "signature-follow"
    (dst / "carousel.json").write_text(json.dumps({"slug": new, "replaces": slug, **{k: spec[k] for k in SPEC_KEYS if k in spec}, "slides": slides},
                                                  indent=2, ensure_ascii=False) + "\n")
    return new


def on_controller(sb, slug):
    m = sb / "studio/model-routing.json"
    r = json.loads(m.read_text())
    c = r.setdefault("controller", {})
    c["trial_slugs"] = sorted({*(c.get("trial_slugs") or []), slug})
    m.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")


MONTHS = "January February March April May June July August September October November December".split()


def saved_answers(post, stage):
    """the paid answers the post still holds for one stage (engine/paid_calls.py), oldest first"""
    f = post / ".paid-calls.json"
    calls = json.loads(f.read_text()) if f.is_file() else {}
    calls = calls.get("calls", calls)
    rows = [v for k, v in calls.items() if k.startswith(stage + "-") and v.get("status") == "answered" and v.get("reply")]
    return [v["reply"] for v in sorted(rows, key=lambda v: str(v.get("at") or ""))]


def whole_answer(post):
    """the last complete creative answer a paid build saved, with its later repair parts laid over it; None when it holds none"""
    import creative_director as cd
    got = None
    for raw in saved_answers(post, "creative"):
        try:
            new = cd.extract(raw)
        except ValueError:
            continue
        got = cd.patched(got, new) if got else new
    return got if got and all(k in got for k in ("color", "cover_spec", "strategy")) else None


def creative_answer(sb, slug, leader=True, source=None, borrow=None):
    """Opus's answer in today's shape: the one a paid build saved for this post (source: the post a --fresh one was made from),
    else the newest saved cover plan (borrow: that post's, when this one never had a plan); relabelled for this post, with the lines today's brief asks for"""
    answer = whole_answer(sb / "studio/carousels" / (source or slug))
    if answer:
        return relabel(answer["cover_spec"], answer["color"], answer["strategy"], slug, leader, sb / "studio/carousels" / slug)
    plans = [p for p in (sb / "studio/posters").glob("*-cover/cover-spec.json")
             if (sb / "studio/carousels" / p.parent.name.removesuffix("-cover") / "color.json").is_file()]
    if not plans:
        raise SystemExit("no saved cover-spec.json to stand in for the creative answer")
    dated = lambda p: (re.findall(r"\d{4}-\d{2}-\d{2}", p.parent.name) or [""])[0]  # noqa: E731
    p = max(plans, key=lambda x: (x.parent.name == f"{slug}-cover", x.parent.name == f"{borrow}-cover", dated(x), x.stat().st_mtime))
    post = sb / "studio/carousels" / p.parent.name.removesuffix("-cover")
    spec, color = json.loads(p.read_text()), json.loads((post / "color.json").read_text())
    if post.name not in (slug, source):
        own_words(spec, sb / "studio/carousels" / slug)
        for o in spec["options"]:                                    # the lender's own closing object would read as a copy of its post
            o["echo"] = {"element": "the borrowed cover's object", "s3": "tipped over on a plain table, seen from above, its shadow long and still"}
    plan = (post / "cover-strategy.md").read_text() if (post / "cover-strategy.md").is_file() else "Stand-in strategy."
    return relabel(spec, color, plan, slug, leader, sb / "studio/carousels" / slug)


def wrapped(text, wide, most):
    """text in at most `most` lines of `wide` characters, none of them a lone short word; [] when it needs more"""
    import textwrap
    text = re.sub(r"(?<=\d) (?=(?:lakh|crore|million|billion|trillion|points?)\b)", "\u00a0", text)         # a sum stays on one line
    for w in range(wide, 7, -1):
        lines = [x.replace("\u00a0", " ") for x in textwrap.wrap(text, w, break_long_words=False)]
        if len(lines) > most:
            break
        if len(lines) == 1 or len(lines[-1]) >= 0.4 * max(map(len, lines)):
            return lines
    lines = [x.replace("\u00a0", " ") for x in textwrap.wrap(text, wide, break_long_words=False)]
    return lines if len(lines) <= most else []


def own_words(spec, post):
    """another post's cover plan stands in for a post that never had one: its picture and places stay, the words are this post's own. With the
    other story's figures on it every such rehearsal stopped at "match no confirmed fact", which no live answer had written"""
    f = post / "carousel.json"
    import creative_director as cd
    slides = json.loads(f.read_text())["slides"] if f.is_file() else [{}]
    head, deks = slides[0], []
    titles = [x.strip(" .") for s in slides[:-1] for x in [str(s.get("title") or s.get("heading") or "")] if x.strip()]
    titles = [x for x in titles if cd.says_what_changed(x)]          # a live cover must tell an event: the post's first line that does, and fits
    for x in [*(head.get("copy") or []), head.get("dek"), head.get("sub")]:
        deks += [y for y in re.split(r"(?<=[.!?])\s+", str(x or "")) if len(y.split()) >= 4]
    for o in spec["options"]:
        c, d = o["claim"], o.get("dek")
        sizes = dict.fromkeys((int(c["size"]), 118, 96))                 # the type ladder's own sizes
        size, lines = next(((z, x) for t in titles for z in sizes if (x := wrapped(t, int(c["w"] / (0.54 * z)), max(4, len(c["lines"]))))), (0, []))
        if not lines:
            continue
        first, _, last = lines[-1].rpartition(" ")
        c.update(size=size, lines=[*lines[:-1], f"{first} *{last}*".strip()])
        if d and (fits := next((x for y in deks if (x := wrapped(y, int(d["w"] / (0.5 * d["size"])), 3))), None)):
            d["lines"] = fits
            d["y"] = max(int(d["y"]), round(c["y"] + 1.06 * size * len(lines) + 40))


def relabel(spec, color, plan, slug, leader, post):
    import leaders
    color.pop("madeBy", None)
    day = re.search(r"(\d{4})-(\d{2})-(\d{2})(?:-v\d+)?$", slug)          # "-v2": replays of such posts kept the lender's date (E-463)
    kind = slug.split("-")[0]
    word = {"premarket": "Open", "postmarket": "Close"}.get(kind, kind.capitalize())
    for o in spec["options"]:
        label = o.get("label") or {}
        if day and re.match(r"\d{1,2} \w+", str(label.get("text", ""))):
            label["text"] = re.sub(r"^\d{1,2} \w+( · \w+)?", lambda m: f"{int(day[3])} {MONTHS[int(day[2]) - 1]}" + (f" · {word}" if m[1] else ""), label["text"])
        o.setdefault("echo", {"element": o.get("title") or "the cover's object",
                              "s3": "tipped over on a plain table, seen from above, its shadow long and still"})
    if not leader:
        plan = "One picture carries the overnight fall. The slides follow in the same style."     # the saved plan names one
    elif not leaders.strategy(post, plan)[0]:             # a leader the saved plan names stays: their photo is fetched like a real run's
        plan += "\n\nNo leader face: this roundup tells several separate stories, so no single company leads it\n"
    return {"color": color, "cover_spec": spec, "strategy": plan}


def seen_before(sb, slug):
    """what the real reviewer called this post's pictures, [] before its first look: the likeness gate then judges the saved words, not
    a stand-in's made-up names, which it always refused (midday-2026-12-20-v2, E-319)"""
    try:
        return json.loads((sb / "studio/carousels/sameness.json").read_text())["posts"][slug]["phrases"]
    except (OSError, ValueError, KeyError):
        return []


SHARED = """import sys; sys.path.insert(0, "engine")
import json, sameness
L, slug = sameness.ledger(), sys.argv[1]
rest = sameness.resting(slug)
free = lambda o: [sameness.name(L, e) for e in L["posts"].get(o, {}).get("elements", []) if e not in rest]
print(json.dumps([x[0] for o, *_ in sameness.asked(slug) for x in [free(o)] if x]))"""


def shared_names(sb, slug):
    """what the real reviewer is asked to do for each pair code measured close (cold_read.ECHO): name something both posts have. The
    stand-in named nothing, so a post that would pass was refused for free (midday-2026-12-20-v3, E-399). Only what is not resting: a
    pair that shares nothing else stays refused, as in a real build"""
    r = subprocess.run([sys.executable, "-c", SHARED, slug], cwd=sb, capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        return []


def named(review, names):
    """the stand-in review with those names among its elements"""
    parts, whole = review
    if not names:
        return review
    later, whole = json.loads(parts[1]), json.loads(whole)
    for x in (later, whole):
        x["freshness"]["elements"] = [*x["freshness"]["elements"], *(n for n in names if n not in x["freshness"]["elements"])]
    return [parts[0], json.dumps(later)], json.dumps(whole)


def review_answer(slug, passing, reader_only=False, phrases=()):
    base = {"what": "Chip shares fell overnight and the fall reached Asian markets before India opened.",
            "why": "New limits on selling chips abroad made investors expect lower sales for chip makers.",
            "soWhat": "Indian technology shares may open under pressure, so watch the first hour of trading.",
            "confusions": [], "repeats": [], "score": 9}
    later = {"freshness": {"elements": list(phrases) or [f"rehearsal stand-in picture {n} of {slug}" for n in range(1, 7)], "resting_hits": [],
                           "verdict": "PASS", "why": "Stand-in review: no element was seen before."},
             "desk": {"figures": [], "fixes": [], "voice": "PASS", "verdict": "PASS", "why": "Stand-in review: every figure is cited.",
                      "slide3": "Stand-in review: one object fills the picture beside the words, and every line reads at phone size.",
                      "rule": "Stand-in review: slide 2 names the company in full and prints its cited figure."},
             "motion": {"review": "pass: stand-in review, the named object moves through a full steady cycle and the words stay still"}}
    if reader_only:                                   # the reader alone stumbles; the desk, freshness and clip pass
        base["confusions"] = [{"slide": 4, "line": "stand-in line", "why": "stand-in finding: the reader does not know this term"}]
        base["score"] = 3
    elif not passing:
        base["confusions"] = [{"slide": 4, "line": "stand-in line", "why": "stand-in finding: the reader does not know this term"}]
        later["desk"].update(verdict="1 fix", fixes=[{"slide": 5, "change": "stand-in finding: say it in plainer words"}])
    return [json.dumps(base), json.dumps(later)], json.dumps({**base, **later})


class Studio:
    """the role server's four paid answers, answered from saved work"""

    def __init__(self, sb, slug, answer, review, fail_images=False, dull=False):
        sys.path.insert(0, str(sb / "engine"))
        import seedance
        import seedream
        self.sb, self.slug, self.answer, self.review, self.fail_images, self.dull = sb, slug, answer, review, fail_images, dull
        self.calls, self.count = [], itertools.count()
        tracked = git("ls-files", "studio/posters/*/assets/seedream/option-*.png", "studio/carousels/*/assets/seedream/*.png",
                      "studio/posters/*/assets/seedance/loop.mp4", cwd=sb).stdout.split()
        have = [sb / f for f in tracked if (sb / f).is_file() and "-x2" not in f]
        if lent():                          # a replay's pictures never change with the posts on main (E-722)
            have = sorted(f for f in lent().rglob("*.png") if "/assets/seedream/" in f.as_posix())
        self.covers = [f for f in have if f.name.startswith("option-")]
        self.slides = [f for f in have if "/carousels/" in f.as_posix() and f.suffix == ".png"]
        self.loops = [f for f in have if f.suffix == ".mp4"]
        if not (self.covers and self.slides):
            raise SystemExit("no saved pictures to stand in for Seedream")
        self.seedream, self.seedance = seedream, seedance
        seedream.request_image, seedance.generate = self.image, self.video
        self.work = Path(tempfile.mkdtemp(prefix="rehearse-roles-"))
        self.sock = str(self.work / "roles.sock")
        outer = self

        class Handler(socketserver.StreamRequestHandler):
            def handle(self):
                ask = json.loads(self.rfile.readline())
                try:
                    got = outer.reply(ask["role"], ask.get("brief") or "")
                except Exception as exc:  # noqa: BLE001 — a stand-in's failure is an answer, like the real server's
                    got = {"error": f"{type(exc).__name__}: {exc}"}
                self.wfile.write(json.dumps(got, ensure_ascii=False).encode() + b"\n")
        self.server = socketserver.ThreadingUnixStreamServer(self.sock, Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def reply(self, role, brief):
        if role == "ping":
            return {"ready": True}
        self.calls.append((role, len(brief)))
        if role == "creative-call":
            return {"model": "stand-in", "result": json.dumps(self.answer, ensure_ascii=False)}
        if role == "seedream-image":
            ask = json.loads(brief)
            if self.fail_images and ask.get("target") == "slide":
                return {"error": "stand-in: Seedream refused the picture"}
            return self.seedream.generate(self.sb, self.work, "stand-in", self.slug, ask, post_kind=self.slug.split("-")[0])
        if role == "seedance-video":
            ask = json.loads(brief)
            if not self.dull and (kept := self.kept_clip(ask)):
                self.calls[-1] = ("seedance-reused", len(brief))         # the real call hands the saved clip back too: nothing is bought
                return kept
            return self.seedance.generate(self.sb, self.work, "stand-in", self.slug, ask)
        if role == "cold-reader":
            parts, whole = named(self.review, shared_names(self.sb, self.slug))
            return {"model": "stand-in", "results": parts, "result": whole}
        return {"error": f"the rehearsal has no stand-in for {role}: no paid call is expected here"}

    def image(self, key, payload):
        from PIL import Image
        n = next(self.count)
        pool = self.covers if "4:5" in payload["prompt"] else self.slides
        w, h = (int(x) for x in payload["size"].split("x"))
        im = Image.open(pool[n % len(pool)]).convert("RGB").resize((w, h))
        im.putpixel((0, 0), (n % 255, n % 7, 3))                         # never byte-identical to the saved picture
        b = BytesIO()
        im.save(b, "PNG")
        return {"data": [{"b64_json": base64.b64encode(b.getvalue()).decode(), "size": payload["size"]}],
                "usage": {"generated_images": 1, "output_tokens": 1}}

    def kept_clip(self, ask):
        """the post's own clip when seedance.py would hand it back unpaid (same plate, same prompt), else {} (E-311)"""
        import seedance
        out = self.sb / "studio/posters" / str(ask.get("poster")) / "assets/seedance" / (ask.get("name", "loop") + ".mp4")
        said, plate = (ask.get("action"), ask.get("still") or "", ask.get("avoid") or ""), self.sb / str(ask.get("plate"))
        if not plate.is_file():
            return {}
        meta = seedance.bought(out, hashlib.sha256(plate.read_bytes()).hexdigest(),
                               [seedance.video_prompt(*said, short=x) for x in (True, False)], ask.get("model") or seedance.FAST)
        return {"model": meta["model"], "path": out.relative_to(self.sb).as_posix(), "reused": True,
                "last_frame": meta["model"] in seedance.LAST_FRAME} if meta else {}

    def video(self, root, directory, key, slug, spec, **_):
        """the cover's own plate with two soft discs circling where no words sit: the length, size and path of a real clip, moving
        as much as the loop's checks ask of the real one"""
        from PIL import Image, ImageDraw, ImageFilter
        import cover_build
        pdir = root / "studio/posters" / spec["poster"]
        out = pdir / "assets/seedance" / (spec.get("name", "loop") + ".mp4")
        out.parent.mkdir(parents=True, exist_ok=True)
        plan = json.loads((pdir / "cover-spec.json").read_text())
        placed = pdir / "cover-settled.json"            # where the words stand on the page: the artist's own plan had SpiceJet's second line at the foot,
        if placed.is_file():                            # and the discs went round behind the printed one (evening-2026-12-27-v7)
            plan["options"] = json.loads(placed.read_text())["options"]
        pick = json.loads((pdir / "poster.json").read_text()).get("chosenOption") or plan["chosen"]          # the cover that was picked, not the plan's first
        o = next(x for x in plan["options"] if x["id"] == pick)
        boxes = [(x - 50, y - 50, x + bw + 50, y + bh + 50) for k in ("label", "claim", "dek") if o.get(k) for x, y, bw, bh in [cover_build.box(o[k], k)]]
        room = lambda x, y: min([x, cover_build.W - x, y - cover_build.BAND, cover_build.H - cover_build.FOOT - y]  # noqa: E731
                                + [math.hypot(max(a - x, 0, x - c), max(b - y, 0, y - e)) for a, b, c, e in boxes])
        spots = [(x, y) for x in range(60, cover_build.W, 20) for y in range(cover_build.BAND, cover_build.H, 20)]
        rings = [(*(p := max(spots, key=lambda p: room(*p))), room(*p))]         # the widest circle no words touch: the discs go round in it
        apart = lambda p: min(room(*p), *(math.hypot(p[0] - x, p[1] - y) - f for x, y, f in rings))  # noqa: E731
        for _ in range(0 if self.dull else 2):              # large words leave small circles: the next ones move too, as much as a real subject does
            if sum(f * f for *_, f in rings) < 260 ** 2 and apart(p := max(spots, key=apart)) >= 60:
                rings.append((*p, apart(p)))
        w, h, frames = 832, 1120, 97
        s = w / cover_build.W
        rings = [(x * s, (h - cover_build.H * s) / 2 + y * s, f * s * (0.08 if self.dull else 0.48)) for x, y, f in rings]
        plate = Image.open(root / spec["plate"]).convert("RGB").resize((w, h))
        discs = []
        for *_, r in rings:
            disc = Image.new("L", (int(2 * r) + 24,) * 2, 0)
            ImageDraw.Draw(disc).ellipse((12, 12, 12 + 2 * r, 12 + 2 * r), fill=255)
            discs.append(disc.filter(ImageFilter.GaussianBlur(3)))
        dark = sum(plate.resize((1, 1)).getpixel((0, 0))) > 380
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-",
                               "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
        for i in range(frames):
            turn = 2 * math.pi * i / 48
            seen = 0.95 * min(1, 1.5 * abs(math.sin(turn / 2)))      # gone at the cycle's ends: the clip opens on the plate itself
            im = plate.copy()
            for (cx, cy, r), disc, side in ((ring, disc, side) for ring, disc in zip(rings, discs) for side in (0, math.pi)):
                at = (round(cx + r * math.cos(turn + side) - disc.width / 2), round(cy + r * math.sin(turn + side) - disc.height / 2))
                im.paste((0, 0, 0) if dark else (255, 255, 255), at, disc.point(lambda v: v * seen))
            ff.stdin.write(im.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("ffmpeg could not write the stand-in clip")
        return {"model": "stand-in", "path": out.relative_to(root).as_posix(), "usage": {"spend": 0}, "last_frame": False}

    def bought(self):
        return sum(r in ("seedream-image", "seedance-video") for r, _ in self.calls)

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        shutil.rmtree(self.work, ignore_errors=True)


ROUND = """
import json, sys
sys.path.insert(0, "engine")
import repair_round as rr

def other(line):                                                   # no longer than before: a slide can be full to its last word
    head, _, last = line.rstrip(".").rpartition(" ")
    while head.split() and head.split()[-1].lower() in ("this", "that", "the", "a", "an", "of", "to", "in", "on", "than", "and", "or", "for", "by"):
        head = head.rpartition(" ")[0]                             # "smaller than that total" → "smaller"
    return head + "." if len(head.split()) > 3 and last.isalpha() else line.rstrip(".") + " now."

def send(message):
    out = {}
    for r in json.loads(message.split("Slides to fix:\\n", 1)[1].rsplit("\\n\\nReturn", 1)[0]):
        s = r["slide"]
        if r["n"] == 1:
            last = s["claim"][-1].split()                    # other words, the same figures, no longer than before
            out["1"] = {"set": {"claim": s["claim"][:-1] + [" ".join(last[:-1] if len(last) > 2 else last[::-1])]}}
            continue
        k = next(k for k in ("copy", "bullets", "items", "rows") if s.get(k))
        out[str(r["n"])] = {"set": {k: s[k][1:] + s[k][:1] if len(s[k]) > 1 else [other(s[k][0])]}}
    return [out, {}]
rr.send = send
got = rr.after_failure(sys.argv[1], "review") or {}
print("\\n".join(["· repaired " + x for x in got.get("fixed") or []] + ["✗ " + x for x in rr.lines(got)] if got else ["✗ no repair round"]))
sys.exit(0 if got.get("retry") else 1)
"""


def repair_findings(sb, slug, parts):
    """the review's answer with three things to repair, on words this post prints"""
    spec = json.loads((sb / "studio/carousels" / slug / "carousel.json").read_text())
    plan = json.loads((sb / "studio/posters" / f"{slug}-cover" / "cover-spec.json").read_text())
    o = next(x for x in plan["options"] if x["id"] == plan["chosen"])
    first, later = (json.loads(x) for x in parts)
    # slide 5, or the first story slide that prints a sentence: a slide of rows has none
    at, line = next((n, x) for n in (5, 4, 6, 3, 2, 7) for k in ("copy", "bullets", "items") for x in spec["slides"][n - 1].get(k) or [] if isinstance(x, str))
    first["confusions"] = [{"slide": 1, "line": " ".join(o["claim"]["lines"]).replace("*", ""), "why": "a phrase I had to decode"},
                           {"slide": at, "line": line, "why": "a term never explained"}]
    later["motion"]["review"] = "fail: the object smears into a half-transparent patch halfway through"
    return [json.dumps(first), json.dumps(later)], json.dumps({**first, **later})


def clean_env(sock):
    env = {k: v for k, v in os.environ.items() if not SECRET.search(k) and not k.startswith("GIT_CONFIG_")}     # half of a key/value pair stops git
    return {**env, "RM_STUDIO_ROLE_SOCKET": sock, "RM_CONTROLLER_TEST": "1", "GIT_ALLOW_PROTOCOL": "none", "PYTHONWARNINGS": "ignore", "OMP_THREAD_LIMIT": "1",
            "GIT_AUTHOR_NAME": "rehearsal", "GIT_AUTHOR_EMAIL": "rehearsal@example.invalid",
            "GIT_COMMITTER_NAME": "rehearsal", "GIT_COMMITTER_EMAIL": "rehearsal@example.invalid"}


def lines_of(sb, slug, stage, output):
    """what stopped the stage: the audit's ✗ rows with what was seen, else the command's own last lines"""
    audit = sb / "studio/carousels" / slug / "audit.txt"
    if stage in ("render", "loop", "certify") and audit.is_file():
        want = ("✗ ",) if stage != "certify" else ("✗ ", "◌ ")
        rows = [ln for ln in audit.read_text(errors="ignore").splitlines() if ln.startswith(want)]
        if rows:
            return rows
    out = [ln for ln in output.splitlines() if ln.strip() and "Warning" not in ln]
    marked = [ln for ln in out if not re.match(r"\s*✓", ln) and re.search(r"✗|\b(FAILED|failed|Error|error|not done|held)\b", ln)]
    return (marked or out)[-14:]


def work_round(sb, slug, stage, answer):
    """after a failure: the least that lets the next stage run, so its own failures show in the same pass"""
    d = sb / "studio/carousels" / slug
    if stage == "creative":
        import creative_director
        creative_director.save(slug, answer)
    elif stage == "pick":
        (d / ".cover-pick").write_text(answer["cover_spec"]["chosen"] + "\n")
    elif stage in ("render", "loop"):                 # the review is held while the audit fails: open its gates for it
        a = d / "audit.txt"
        if a.is_file():
            t = re.sub(r"(?m)^✗ ", "✓ (rehearsal: open) ", a.read_text(errors="ignore"))
            a.write_text(re.sub(r"^FAIL", "PASS", t))


def run(slug, new=False, review="pass", fault=None, until=None, keep=None, start=FROM, redo=None, carry=""):
    os.environ.update(REQ="rehearsal", GITHUB_RUN_ID="1", GITHUB_RUN_ATTEMPT="1")       # a build of its own: no half-sent request of the last one
    sb = scratch(slug, keep, photo=fault != "photo")
    studio = None
    report = {"slug": slug, "fresh": new, "review": review, "fault": fault, "stages": []}
    try:
        source = slug
        report["slug"] = slug = fresh(sb, slug) if new else slug
        on_controller(sb, slug)
        for name in () if redo is not None else ("cold-read.json", ".post-state.json", ".repair-round.json"):   # the last real build's looks: here the reviewer is asked
            (sb / "studio/carousels" / slug / name).unlink(missing_ok=True)
        sys.path.insert(0, str(sb / "engine"))
        answer = creative_answer(sb, slug, leader=fault != "leader", source=source)
        studio = Studio(sb, slug, answer, review_answer(slug, review != "fail", reader_only=review == "reader", phrases=seen_before(sb, slug)),
                        fail_images=fault == "image", dull=fault == "clip")
        import produce                                                   # the scratch copy's own stages
        if not Path(produce.__file__).is_relative_to(sb):
            raise SystemExit("the rehearsal loaded the wrong engine")
        env = clean_env(studio.sock)
        r = subprocess.run([sys.executable, "engine/jobs.py", "start", slug, "rehearsal", "--pipeline", "carousel"], cwd=sb, env=env, capture_output=True, text=True)
        if not (sb / f"studio/jobs/{slug}.json").is_file():
            print("no job record: " + (r.stderr or r.stdout).strip()[-200:])
        if redo is not None:
            return request(sb, slug, redo, carry, studio, env, report)
        stages = produce.stages_for(slug)
        for st in stages[[s.name for s in stages].index(start):]:
            if st.name == "review" and review == "repair":
                good, studio.review = studio.review, repair_findings(sb, slug, studio.review[0])
                subprocess.run([sys.executable, *produce.fill("engine/cold_read.py run {slug}", slug).split()], cwd=sb, env=env, capture_output=True)
                t0 = time.time()
                r = subprocess.run([sys.executable, "-c", ROUND, slug], cwd=sb, env=env, capture_output=True, text=True)
                said = [x for x in r.stdout.splitlines() if x.startswith(("· ", "✗ "))] or r.stderr.strip().splitlines()[-3:]
                report["stages"].append({"stage": "repair round", "ok": r.returncode == 0, "rc": r.returncode, "seconds": round(time.time() - t0),
                                         "asked": {}, **({"stopped_by": said} if r.returncode else {})})
                print(f"{'✗' if r.returncode else '✓'} repair round · {round(time.time() - t0)} s\n    " + "\n    ".join(x[:420] for x in said), flush=True)
                studio.review = good
            t0, before = time.time(), len(studio.calls)
            cmd = [produce.fill(x, slug) for x in st.cmd]
            if cmd[0] == "python3":
                cmd[0] = sys.executable
            step_env = {**produce.stage_env(st, env), "PATH": f"{Path(sys.executable).parent}:{env.get('PATH', '')}"}
            if st.name == "pick":
                rc, said = live_pick(sb, slug, cmd, step_env, answer["cover_spec"]["chosen"])
                r = subprocess.CompletedProcess(cmd, rc, "\n".join(said), "")
            else:
                r = subprocess.run(cmd, cwd=sb, env=step_env, capture_output=True, text=True)
            asked = [c[0] for c in studio.calls[before:]]
            row = {"stage": st.name, "ok": r.returncode == 0, "rc": r.returncode, "seconds": round(time.time() - t0),
                   "asked": {a: asked.count(a) for a in dict.fromkeys(asked)}}
            if r.returncode and st.name == "review" and review == "reader":
                # produce.run does this after the review's repair round (reader_only): only the reader's findings left → go on
                a = subprocess.run([sys.executable, "-c", READER, slug], cwd=sb, env=step_env, capture_output=True, text=True)
                row.update(ok=a.returncode == 0, rc=a.returncode, needs_repair=a.stdout.strip().splitlines())
                r = subprocess.CompletedProcess(cmd, a.returncode, a.stdout, a.stderr)
            if r.returncode and st.name == "loop" and fault == "clip":
                # produce.run does this after the loop's repair round (still_only): both clips refused → the still cover
                before = len(studio.calls)
                a = subprocess.run([sys.executable, "-c", STILL, slug], cwd=sb, env=step_env, capture_output=True, text=True)
                asked += [c[0] for c in studio.calls[before:]]
                row.update(ok=a.returncode == 0, rc=a.returncode, needs_repair=a.stdout.strip().splitlines()[-1:],
                           asked={x: asked.count(x) for x in dict.fromkeys(asked)})
                r = subprocess.CompletedProcess(cmd, a.returncode, a.stdout, a.stderr)
            if r.returncode:
                row["stopped_by"] = said if st.name == "pick" else lines_of(sb, slug, st.name, r.stdout + r.stderr)
                # the post's words were written before a rule that refuses them now. A live writer is sent back with these lines; here
                # nobody writes, so they are shown and the later stages go on
                row["saved_words"] = new and st.name == "copy" and bool(row["stopped_by"]) and all(re.match(r"\W*slide \d+: ", x) for x in row["stopped_by"])
            spent = over_budget(st.name, row["asked"])
            if spent:
                row.update(ok=False, stopped_by=(row.get("stopped_by") or []) + spent)
            report["stages"].append(row)
            print(f"{'✓' if row['ok'] else '✗'} {st.name} · {row['seconds']} s"
                  + "".join(f" · {n}× {a}" for a, n in row["asked"].items()), flush=True)
            for ln in row.get("stopped_by") or []:
                print("    " + ln.strip()[:420], flush=True)
            if st.name == until:
                break
            if r.returncode:
                if (fault == "leader" and st.name == "creative") or (fault in ("photo", "image") and st.name == "art") \
                        or (review == "fail" and st.name == "review"):
                    break                                                # the stop this rehearsal wants
                work_round(sb, slug, st.name, answer)
        if review == "reader" or fault == "clip":     # done, but as needs-repair with the reader's lines: never "ready"
            job = json.loads((sb / f"studio/jobs/{slug}.json").read_text()) if (sb / f"studio/jobs/{slug}.json").is_file() else {}
            report["publish"] = job.get("publish")
            if job.get("publish") != "needs-repair" or not job.get("issues"):
                report["stages"].append({"stage": "needs-repair", "ok": False, "rc": 1, "seconds": 0, "asked": {},
                                         "stopped_by": [f"the job ended as {job.get('status')}/{job.get('publish')}, not done/needs-repair"]})
        report["paid_pictures"] = studio.bought()
        report["ok"] = verdict(report)
        return report
    finally:
        if studio:
            studio.close()
        if keep:
            print(f"scratch copy: {sb}")
        else:
            git("worktree", "remove", "--force", str(sb))
            shutil.rmtree(sb.parent, ignore_errors=True)


def file_sets(x):
    """every {slide file: hash} in a record. The look before the last repair saw other slides than stand there now: with only today's set
    signed again, that look matched nothing and the rehearsal bought a whole review the real build does not (E-376)"""
    if isinstance(x, dict):
        if x and all(isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v) and re.match(r"\d\d\.", str(k)) for k, v in x.items()):
            return [x]
        return [y for v in x.values() for y in file_sets(v)]
    return [y for v in x for y in file_sets(v)] if isinstance(x, list) else []


def edited_since(sb, slug):
    """(the commit of the post's last saved look, the files of the post and its cover that hand edits changed after it), or (None, [])"""
    d, cover = f"studio/carousels/{slug}", f"studio/posters/{slug}-cover"
    look = git("log", "-1", "--format=%H", "--", f"{d}/cold-read.json", cwd=sb).stdout.strip()
    if not look:
        return None, []
    got = git("diff", "--name-only", "--diff-filter=M", look, "HEAD", "--", d, cover, cwd=sb).stdout.split()
    return look, [x for x in got if not Path(x).name.startswith(".")]


def same_machine(sb, slug, env):
    """this container's fonts and browser give every slide other bytes than GitHub's, so the saved look seemed to be of other slides:
    the post is rendered once as the look saw it and the saved records take these files' hashes in place of GitHub's. Rendered with later
    hand edits in it, an edited slide counted as the one the look had seen: "changed" never reached it, and its answered finding stopped the
    rehearsal where the real build goes on (evening-2026-12-26-v3, E-579)"""
    import recheck
    d = sb / "studio/carousels" / slug
    import cold_read
    if not any((d / "out").glob("*.png")):          # never rendered: no look of it is saved, so there is nothing to carry over
        return
    now = lambda: {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in cold_read.exports(d)}  # noqa: E731
    old = now()
    look, edited = edited_since(sb, slug)
    if edited:
        git("checkout", look, "--", *edited, cwd=sb)
    subprocess.run([sys.executable, "engine/carousel.py", slug], cwd=sb, env=env, capture_output=True)
    new = now()
    if edited:
        git("checkout", "HEAD", "--", *edited, cwd=sb)
    if not old or old.keys() != new.keys():
        return
    records = [d / x for x in ("cold-read.json", ".post-state.json", ".repair-round.json")]
    one = {old[k]: new[k] for k in old}
    swap = {**one, **{recheck.combined_hash(x): recheck.combined_hash({k: one.get(v, v) for k, v in x.items()})
                      for x in [old, *(y for f in records if f.is_file() for y in file_sets(json.loads(f.read_text())))]}}
    for f in records:
        if f.is_file():
            said, was = f.read_text(), f.stat()
            for a, b in swap.items():
                said = said.replace(a, b)
            f.write_text(said)
            os.utime(f, (was.st_atime, was.st_mtime))


KINDS = {"facts": "facts", "facts-reserve": "facts", "plan": "plan", "slides": "words"}


def last_answers(d, into):
    """what the post's fact, plan and slide-word calls were last answered, by its own newest build that asked each: taken or refused, in their
    order, as edition_case.Relay reads them → {kind: [answer]}"""
    f = d / ".paid-calls.json"
    calls = json.loads(f.read_text()) if f.is_file() else {}
    rows = sorted((v for v in calls.get("calls", calls).values() if v.get("step") in KINDS and (v.get("reply") or v.get("refused_reply"))),
                  key=lambda v: str(v.get("at") or ""))
    newest = {KINDS[v["step"]]: v.get("req") for v in rows}
    out = {}
    for v in rows:
        kind, got = KINDS[v["step"]], v.get("reply") or v.get("refused_reply")
        if v.get("req") == newest[kind]:
            out.setdefault(kind, []).append(got["content"][0]["text"] if kind == "facts" else json.dumps({"slides": got[0]}, ensure_ascii=False) if kind == "words" else got)
    into.mkdir(parents=True, exist_ok=True)
    for kind in ("facts", "words"):
        for n, x in enumerate(out.get(kind) or (), 1):
            (into / f"{kind}{'' if n == 1 else f'-{n}'}.json").write_text(x)
    return out


def saved_pages(d):
    """the articles as the post's own build read them, for edition_case's saved web"""
    out = {}
    for r in json.loads((d / "sources.json").read_text()) if (d / "sources.json").is_file() else ():
        f = d / "sources" / f"{r['id']}.md"
        if r.get("ok") and f.is_file():
            out[r["url"]] = {k: r.get(k) for k in ("headline", "published", "domain", "words")} | {"paragraphs": f.read_text().partition("\n\n")[2].strip().split("\n\n")}
    return {"read": out, "fetch": {}}


def request(sb, slug, redo, carry, studio, env, report):
    """the next build request as GitHub runs it: produce.py itself with the post's saved verdicts, rounds and receipts. The stage by stage
    rehearsal asks for a whole new review, so it never showed what a resume would take up, repair or pay for (E-319)"""
    import edition_case as ec
    same_machine(sb, slug, env)
    d, case = sb / "studio/carousels" / slug, studio.work / "case"
    got = last_answers(d, case / "answers")             # a post stopped at its facts or its words is written again from what it was told then
    ec.write(case / "web.json", saved_pages(d))
    ec.offline_web(sb)
    relay, others, plans = ec.Relay(case / "answers"), studio.reply, list(got.get("plan") or [])

    def reply(role, brief):
        if role != "coordinator-call" or not plans:
            return others(role, brief)
        studio.calls.append((role, len(brief)))
        return {"model": "stand-in", "result": ec.take(plans)}
    studio.reply = reply
    env = {**env, "RM_FLASH_RELAY": relay.url, "RM_CASE": str(case)}
    report["stand_ins"] = {k: len(got.get(k) or ()) for k in ("facts", "plan", "words")}
    print("stand-ins from this post's own last answers: " + ", ".join(f"{n} {k}" for k, n in report["stand_ins"].items()))
    try:
        return asked_again(sb, slug, redo, carry, studio, env, report, relay)
    finally:
        relay.close()


def asked_again(sb, slug, redo, carry, studio, env, report, relay):
    t0 = time.time()
    cmd = [sys.executable, "engine/produce.py", "run", slug, *([f"--redo={redo}"] if redo else []), *([f"--keep={carry}"] if carry else [])]
    r = subprocess.run(cmd, cwd=sb, capture_output=True, text=True, env={**env, "PATH": f"{Path(sys.executable).parent}:{env.get('PATH', '')}"})
    asked = [c[0] for c in [*relay.calls, *studio.calls]]
    print("\n".join(x[:420] for x in r.stdout.splitlines()[-60:]) + r.stderr[-1500:])
    report["stages"].append({"stage": "request", "ok": r.returncode == 0, "rc": r.returncode, "seconds": round(time.time() - t0),
                             "asked": {a: asked.count(a) for a in dict.fromkeys(asked)}})
    print("asked: " + (", ".join(f"{n}× {a}" for a, n in report["stages"][-1]["asked"].items()) or "nobody"))
    lacks = [what for kind, what in (("facts", "fact pack"), ("plan", "plan"), ("words", "slide words")) if not report["stand_ins"][kind]]
    if r.returncode and lacks:                      # a stage that had to be written anew and nobody could answer is no fault of the post
        report["lacks"] = lacks
        print(f"the post holds no saved {' or '.join(lacks)}: a stop at that stage is the rehearsal's, not the post's")
    if r.returncode == 0:                           # the build's last check, after `done`: it stopped a finished post (E-344)
        last = subprocess.run([sys.executable, "-c", SOURCES, slug, str(t0), str(studio.work)], cwd=sb, capture_output=True, text=True, env=env)
        report["stages"].append({"stage": "picture sources", "ok": last.returncode == 0, "rc": last.returncode, "seconds": 0, "asked": {},
                                 "stopped_by": [last.stderr.strip().splitlines()[-1][:300]] if last.returncode and last.stderr.strip() else []})
        print("picture sources: " + ("ok" if last.returncode == 0 else "refused, " + " ".join(report["stages"][-1]["stopped_by"])))
        report["paid_pictures"], report["ok"] = studio.bought(), last.returncode == 0
        return report
    report["paid_pictures"] = studio.bought()
    report["ok"] = r.returncode == 0
    return report


SOURCES = ("import sys, datetime; sys.path.insert(0, 'engine'); import seedream; from pathlib import Path; s = sys.argv[1]; "
           "seedream.verify_build(Path.cwd(), {'slug': s, 'kind': s.split('-')[0], "
           "'started': datetime.datetime.fromtimestamp(float(sys.argv[2])).astimezone().isoformat()}, Path(sys.argv[3]))")
READER = ("import sys; sys.path.insert(0, 'engine'); import reader_accept as ra; got = ra.accept(sys.argv[1]); "
          "r, b = ra.check(sys.argv[1]); print('\\n'.join(got or ['blocks: ' + x for x in b])); sys.exit(0 if got else 1)")
STILL = ("import sys; sys.path.insert(0, 'engine'); import repair_round as rr, still_cover as sc; s = sys.argv[1]; d = rr.folder(s); "
         "rr.state_file(d).unlink(missing_ok=True); got = rr.after_failure(s, 'loop', d); line = sc.finish(s, d); print(line or 'the still cover rule did not apply: ' + str(got)); "
         "sys.exit(0 if line else 1)")
RESUME = "import sys; sys.path.insert(0, 'engine'); import produce; sys.exit(0 if produce.ensure_job(sys.argv[1]) else 1)"


def live_pick(sb, slug, cmd, env, option):
    """a live post's pick: the two options shown in RM Inbox, the job blocked, then the editor's tap in a new build request. The
    studio's own pick of a test build runs none of this, so "no cover options" waited for a real run (rehearsal 3, 2026-12-23)
    → (exit code, what stopped it)"""
    def ask(c, **more):
        return subprocess.run(c, cwd=sb, env={**live, **more}, capture_output=True, text=True)

    def saved(path):
        f = sb / path
        return json.loads(f.read_text()) if f.is_file() else {}
    live = {k: v for k, v in env.items() if k not in ("RM_CONTROLLER_TEST", "RM_COVER_AUTO", "RM_COVER_PICK")}
    r = ask(cmd)
    if r.returncode != 75:
        return r.returncode or 1, lines_of(sb, slug, "pick", r.stdout + r.stderr) or ["the pick did not wait for the editor"]
    card = next((c for c in saved("studio/previews/index.json").get("carousels") or [] if c.get("slug") == slug), {})
    wrong = [] if len((card.get("coverOptions") or {}).get("options") or []) == 2 else ["RM Inbox does not show the two cover options"]
    if not str(saved(f"studio/jobs/{slug}.json").get("blocked") or "").startswith("COVER OPTIONS"):
        wrong.append("the job is not blocked on the cover options, so nobody waits for the tap")
    if wrong:
        return 1, wrong
    for c in ([sys.executable, "-c", RESUME, slug], cmd):
        r = ask(c, RM_COVER_PICK=option)
        if r.returncode:
            return r.returncode, lines_of(sb, slug, "pick", r.stdout + r.stderr)
    if saved(f"studio/jobs/{slug}.json").get("blocked"):
        return 1, ["the editor's tap did not reopen the job"]
    return 0, []


ASKS = {"creative-call": "claude-opus", "cold-reader": "claude-sonnet", "coordinator-call": "sol"}
PICTURES = ("seedream-image", "seedance-video")


def over_budget(stage, asked):
    """the model calls a stage made that the post's plan does not give it (call_limits.POST_CALLS): one line each"""
    import call_limits
    allowed = call_limits.POST_CALLS.get(stage, {})
    return [f"{stage}: {n} {role} call(s), the plan allows {allowed.get(ASKS.get(role, role), 0)}" for role, n in asked.items()
            if role not in (*PICTURES, "seedance-reused") and n > allowed.get(ASKS.get(role, role), 0)]


def verdict(report):
    stopped = [s["stage"] for s in report["stages"] if not s["ok"] and not s.get("saved_words")]
    want = {"leader": ["creative"], "photo": ["art"], "image": ["art"]}.get(report["fault"]) or (["review"] if report["review"] == "fail" else [])
    most = {"leader": 0, "photo": 2}.get(report["fault"], 99)        # photo: the two covers were bought before the pick
    return stopped == want and report["paid_pictures"] <= most


def main():
    if any(x.split("=")[0] == "--suite" for x in sys.argv[1:]):      # several stories and faults, one report
        import rehearse_suite
        sys.exit(rehearse_suite.main())
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--review", choices=("pass", "fail", "repair", "reader"), default="pass")
    ap.add_argument("--fault", choices=("leader", "photo", "image", "clip"))
    ap.add_argument("--until")
    ap.add_argument("--from", dest="start", default=FROM)
    ap.add_argument("--redo", nargs="?", const="")
    ap.add_argument("--carry", default="")
    ap.add_argument("--keep")
    ap.add_argument("--json")
    a = ap.parse_args()
    rep = run(a.slug, a.fresh, a.review, a.fault, a.until, a.keep, a.start, a.redo, a.carry)
    if a.json:
        Path(a.json).write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n")
    bad = [s["stage"] for s in rep["stages"] if not s["ok"]]
    if any(s.get("saved_words") for s in rep["stages"]):
        print("copy: the post's saved words predate a rule; a live writer is sent back with the lines above, so this is no stop")
        bad.remove("copy")
    print(f"{'PASS' if rep['ok'] else 'FAIL'} · {rep['slug']} · {len(rep['stages'])} stages · stopped at: {', '.join(bad) or 'none'} · "
          f"{rep['paid_pictures']} picture/video request(s) answered by stand-ins · 0 paid")
    sys.exit(0 if rep["ok"] else 1)


if __name__ == "__main__":
    main()
