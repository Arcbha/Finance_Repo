#!/usr/bin/env python3
"""engine/schedule.py — posts planned for the future, and artwork saved for them (editor, 2026-11-25: "an interface
where I can save an artwork to be used in, for example, tomorrow morning's post … scheduling the backend of a post for a
run in the future").

ARTWORK SHELF — studio/artwork/<id>/art.<ext> + art.json
    python3 engine/schedule.py art add <file> [--use-on YYYY-MM-DD|next] [--slot premarket|postmarket|any] [--for cover|wild|slide|any]
                                              [--title "…"] [--note "what to do with it"]
    python3 engine/schedule.py art list [--all]
    python3 engine/schedule.py art pick <date> [--slot premarket|postmarket]   → JSON: unused artwork meant for that run
                                     (dated that day, or "next" for that slot — the next run takes it)
    python3 engine/schedule.py art auto <date> --slot <slot>   → JSON {"picks", "candidates"}: the editor's chosen art (picks), else
                                     every unused bookmark picture (candidates) for the poster-artist to choose BY FIT with the
                                     day's story (editor 2026-11-27: "fix all 5") — never the oldest by default
    python3 engine/schedule.py art choose <bookmark id> <date> --slot <slot> [--image 02.jpg] --note "why it fits"
                                     → copies that picture onto the shelf and prints its artwork id (then `art use`)
    python3 engine/schedule.py art settle <slug>   → after the render: art the post really shows → used; art it doesn't show →
                                     released (the bookmark is unused again; an editor pick goes back to saved). carousel.py runs it.
    python3 engine/schedule.py art taste <slug>   → every bookmark picture (used + unused) on one sheet: <post>/taste-sheet.jpg +
          taste.json — the editor's design taste, studied by every post; 60 % of posts take a picture, 40 % are our own but
          inspired by it (editor 2026-11-30, COVER-PLAYBOOK §7e)
    python3 engine/schedule.py art use <id> <slug>   → copies it to studio/editor-assets/<slug>/ (where /carousel and the
                                     poster-artist read editor art) and reserves it for <slug> (status picked; `art settle` decides used or released)

SCHEDULED RUNS — studio/schedule/items/<id>.json, recurring runs in studio/schedule/recurring.json
    python3 engine/schedule.py add <carousel|poster|reel|premarket|postmarket|custom> --at "YYYY-MM-DD HH:MM" [--tz Asia/Kolkata]
                                   [--slug S] [--brief "…"] [--link URL]… [--art ID]…
    python3 engine/schedule.py list [--all]
    python3 engine/schedule.py due [--now ISO] [--runner claude|github|all]
                                                   → "DUE <id> · <kind> · …" lines (one-off items and today's
                                                     recurring runs whose time has come), or "NONE". Default runner
                                                     "claude" (/run-due) leaves out the kinds GitHub runs.
    python3 engine/schedule.py missed [--now ISO]         → today's recurring runs whose window closed unqueued (E-057)
    python3 engine/schedule.py github-queue [--now ISO]   → the hourly GitHub scheduler (.github/workflows/schedule.yml,
                                                     editor 2026-11-26 "carousels: everything from the app"): every due
                                                     carousel / poster / premarket / postmarket run is started and handed
                                                     to the build-now Action as a request (Claude account failover there)
    python3 engine/schedule.py start <id>          → marks it started (recurring: writes runs/<date>-<rid>.json); prints the slug
    python3 engine/schedule.py finish <id> [--failed "why"] · cancel <id>
    python3 engine/schedule.py ingest              → RM Inbox's queues: studio/artwork/queue/<stem>.json (+ the file it
                                                     names) and studio/schedule/queue/<stem>.json → shelf / items
                                                     (run by .github/workflows/news.yml)

Times are IST unless --tz says otherwise. The "RM scheduler" scheduled task fires at 07:45, 12:45, 17:45 and 21:45 IST and
runs /run-due; a run scheduled from the chat also gets its own one-shot scheduled task at the exact time.
"""
import argparse, json, re, shutil, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
SCH, ART = ROOT / "studio/schedule", ROOT / "studio/artwork"
ITEMS, RUNS = SCH / "items", SCH / "runs"
IST = ZoneInfo("Asia/Kolkata")
KINDS = ["carousel", "poster", "reel", "premarket", "postmarket", "menu", "midday", "evening", "flowviz", "custom"]
GITHUB_KINDS = {"carousel", "poster", "premarket", "postmarket", "menu", "midday", "evening", "flowviz"}   # flowviz: the 11:00 daily flow chart reel, engine/FLOWVIZ.md
   # menu/midday/evening: studio/schedule/DEEPDIVE.md     # run on GitHub by the hourly scheduler, not by /run-due
DAYS = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
IMG = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".heic", ".heif", ".avif", ".tif", ".tiff", ".psd", ".mp4", ".m4v", ".mov", ".webm", ".pdf"}


def now_ist():
    return datetime.now(IST)


def stamp():
    return now_ist().isoformat(timespec="seconds")


def wj(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


def rj(p):
    return json.loads(p.read_text())


def slugify(s):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")[:48] or "item"


def parse_at(s, tz="Asia/Kolkata"):
    s = s.strip().replace("T", " ")
    for f in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[:19], f).replace(tzinfo=ZoneInfo(tz))
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(s).astimezone(IST)
    except ValueError:
        sys.exit(f"can't read the time '{s}' — use YYYY-MM-DD HH:MM (IST)")


def holidays():
    p = SCH / "market-holidays.json"
    out = set()
    if p.exists():
        for v in rj(p).values():
            if isinstance(v, list):
                out |= set(v)
    return out


# ---------------------------------------------------------------- artwork
def art_add(src, use_on=None, slot="any", role="any", title="", note="", by="chat", added=None):
    src = Path(src)
    if not src.is_file():
        sys.exit(f"no file {src}")
    if src.suffix.lower() not in IMG:
        sys.exit(f"{src.name}: not an image/video/PDF")
    if use_on and use_on != "next":
        use_on = parse_at(use_on).date().isoformat()
    base = slugify(title or src.stem)
    aid = f"{now_ist():%Y%m%d}-{base}"
    k = 2
    while (ART / aid).exists():
        aid = f"{now_ist():%Y%m%d}-{base}-{k}"; k += 1
    d = ART / aid
    d.mkdir(parents=True)
    shutil.copyfile(src, d / f"art{src.suffix.lower()}")
    meta = {"id": aid, "file": f"art{src.suffix.lower()}", "title": title or src.stem, "note": note, "use_on": use_on,
            "slot": slot, "for": role, "status": "saved", "by": by, "added": added or stamp(), "original_name": src.name}
    try:                                     # a picture taken from bookmarks/<id>/ keeps its bookmark id (never offered twice)
        rel = src.resolve().relative_to(BM.resolve())
        meta.update(bookmark=rel.parts[0], image=rel.parts[-1])
    except ValueError:
        pass
    wj(d / "art.json", meta)
    print(f"✓ artwork {aid} saved" + (f" for {use_on} ({slot})" if use_on else " (on the shelf, no date)"))
    return meta


def art_all():
    return [rj(p) for p in sorted(ART.glob("*/art.json"))]


def art_pick(date, slot):
    out = []
    for a in art_all():
        if a["status"] != "saved":
            continue
        dated = a.get("use_on") == date
        nxt = a.get("use_on") == "next" and a.get("slot") in (slot, "any")
        if (dated and a.get("slot") in (slot, "any")) or nxt:
            out.append(a | {"path": f"studio/artwork/{a['id']}/{a['file']}"})
    return out


BM = ROOT / "bookmarks"


def _bookmarks():
    out = []
    for p in sorted(BM.glob("*/bookmark.json")) if BM.exists() else []:
        try:
            b = rj(p)
        except Exception:
            continue
        imgs = [i for i in b.get("images", []) if (p.parent / i).is_file()]
        if imgs:
            out.append(b | {"_dir": p.parent, "_imgs": imgs})
    return sorted(out, key=lambda b: b.get("added", b["id"]))


def _taken():
    """bookmark ids already on a post (used) or reserved by a run in progress (picked)"""
    return {a["bookmark"] for a in art_all() if a.get("bookmark") and a.get("status") in ("used", "picked")}


def art_auto(date, slot):
    """editor 2026-11-27: bookmarks are chosen BY FIT with the day's story, never the oldest by default, and never re-used.
    Returns {"picks": the editor's chosen art for this run, "candidates": every unused bookmark picture}. The run's
    poster-artist looks at the candidates after the stories are picked and runs `art choose` for the one that fits (or none:
    the bookmarks then wait for a better story). No candidates at all → status.json missed → the app's notification."""
    picks = art_pick(date, slot)
    taken = _taken()
    bms = _bookmarks()
    unused = [b for b in bms if b["id"] not in taken]
    cands = [{"bookmark": b["id"], "added": b.get("added", ""), "note": b.get("note", ""), "url": b.get("url", ""),
              "images": [str((b["_dir"] / i).relative_to(ROOT)) for i in b["_imgs"]]} for b in unused]
    missing = not picks and not unused
    status = {"pictures": len(bms), "unused": len(unused), "exhausted": not unused, "reused_last": False, "updated": stamp(),
              "missed": {"date": date, "slot": slot} if missing else None,
              "about": "RM Inbox → Bookmarks: pictures not yet used in a post. 0 → the app shows a notification to save more; "
                       "a run with none (missed) builds its cover in code. Pictures are never re-used (editor 2026-11-27)."}
    wj(ART / "status.json", status)
    if slot in ("premarket", "postmarket", "midday", "evening"):   # the offer is on record: the post's cover must say what it did with it
        wj(ART / "offers" / f"{slot}-{date}.json", {"slug": f"{slot}-{date}", "at": stamp(), "picks": [p.get("id") for p in picks],
                                                    "candidates": [c["bookmark"] for c in cands] if not picks else [],
                                                    "rule": "engine/carousel.py gate 'Artwork 60/40': coverTest.artwork {offered, chose, why, taste} (editor 2026-11-30)"})
    return {"picks": picks, "candidates": [] if picks else cands}


def art_taste(slug, out_dir=None):
    """editor 2026-11-30: "the idea of artwork is also to give you reference of the design taste I have … when you are doing your
    own you should inspire from the design taste you have, both used and unused". Every bookmark picture (used and unused) on one
    sheet for the poster-artist / director → <post dir>/taste-sheet.jpg + taste.json (bookmark id, used or not, the editor's note)."""
    from PIL import Image, ImageDraw, ImageOps
    d = Path(out_dir) if out_dir else next((p for p in (ROOT / "studio/carousels" / slug, ROOT / "studio/posters" / slug) if p.is_dir()),
                                            ROOT / "studio/carousels" / slug)
    d.mkdir(parents=True, exist_ok=True)
    taken = _taken()
    bms = _bookmarks()
    items = [(b, img) for b in bms for img in b["_imgs"][:2]]          # up to 2 pictures a bookmark
    if not items:
        print("taste sheet: no bookmark pictures yet"); return None
    tw, th, cols, g = 300, 375, 6, 12
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + g) + g, rows * (th + 40 + g) + g), (246, 246, 246))
    dr = ImageDraw.Draw(sheet)
    for k, (b, img) in enumerate(items):
        x, y = g + (k % cols) * (tw + g), g + (k // cols) * (th + 40 + g)
        try:
            with Image.open(b["_dir"] / img) as im:
                sheet.paste(ImageOps.fit(im.convert("RGB"), (tw, th)), (x, y))
        except Exception:
            continue
        dr.text((x + 4, y + th + 6), f"{b['id'][:26]}{' · used' if b['id'] in taken else ''}", fill=(30, 30, 30), font_size=16)
    sheet.save(d / "taste-sheet.jpg", quality=78)
    wj(d / "taste.json", {"made": stamp(), "pictures": len(items), "bookmarks": [
        {"id": b["id"], "used": b["id"] in taken, "note": b.get("note", ""), "images": b["_imgs"]} for b in bms],
        "rule": "60% of posts take a bookmark picture as the cover's base (art choose); the other 40% are our own but inspired by "
                "this taste — name 1–3 ids and what you took in coverTest.artwork.taste (COVER-PLAYBOOK §7e, editor 2026-11-30)"})
    print(f"✓ taste sheet · {len(items)} pictures from {len(bms)} bookmarks ({sum(b['id'] in taken for b in bms)} used) → "
          f"{d / 'taste-sheet.jpg'} + taste.json")
    return d / "taste-sheet.jpg"


def art_choose(bid, date, slot, image=None, why=""):
    d0 = BM / bid
    b = next((x for x in _bookmarks() if x["id"] == bid), None)
    if not b:
        sys.exit(f"no bookmark {bid} with a picture")
    if bid in _taken():
        sys.exit(f"bookmark {bid} is already on a post or reserved by another run — choose another")
    img = image or b["_imgs"][0]
    if img not in b["_imgs"]:
        sys.exit(f"{bid} has no picture {img} ({', '.join(b['_imgs'])})")
    aid = f"bm-{bid}-{slot}-{date}"[:90]
    d = ART / aid
    d.mkdir(parents=True, exist_ok=True)
    f = f"art{Path(img).suffix.lower()}"
    shutil.copyfile(d0 / img, d / f)
    wj(d / "art.json", {"id": aid, "file": f, "title": (b.get("note") or bid)[:60], "note": why or b.get("note", ""), "use_on": date,
                        "slot": slot, "for": "cover", "status": "saved", "by": "choose", "bookmark": bid, "image": img,
                        "why": why, "auto": True, "added": stamp()})
    print(aid)
    return aid


def art_settle(slug):
    """Reconcile the final cover, including chosen bookmarks never copied by art use."""
    folder = ROOT / "studio/carousels" / slug
    poster = ROOT / "studio/posters"
    cover = poster / (slug + "-cover")
    if not (cover / "poster.json").exists():
        cover = poster / slug
    spec = rj(cover / "poster.json") if (cover / "poster.json").exists() else {}
    artwork = (spec.get("coverTest") or {}).get("artwork") or {}
    if not isinstance(artwork, dict):
        artwork = {}
    chosen = str(artwork.get("chose") or "")
    # Offered candidates and strategy notes alone are not proof of use.
    strategy = folder / "cover-strategy.md"
    plan = strategy.read_text() if strategy.exists() else ""
    texts = [p.read_text(errors="ignore") for p in (folder / "carousel.json", cover / "poster.html") if p.exists()]
    if spec:
        (spec.get("coverTest") or {}).pop("artwork", None)
        texts.append(json.dumps(spec))
    if not texts:
        return []
    blob = "\n".join(texts)
    out = []
    for a in art_all():
        if a.get("released_by") == "editor":
            continue
        saved = a.get("status") == "saved" and a.get("by") == "choose" and slug == f"{a.get('slot')}-{a.get('use_on')}"
        if not saved and (a.get("used_by") != slug or a.get("status") not in ("picked", "used", "released")):
            continue
        aid, bid = a["id"], a.get("bookmark")
        direct = aid in chosen or (bid and chosen.strip() in (bid, "bm-" + bid))
        # Legacy reimagined cover: one offered source, explicitly chosen in the
        # strategy, and a file selection instead of the original art ID.
        legacy = (artwork.get("offered") == [aid] and re.search(r"\w+\.png\b", chosen)
                  and f"Bookmark: chosen `{aid}`" in plan)
        shows = direct or legacy or aid in blob
        if saved:
            if not shows:
                continue
            a.update(used_by=slug, used_at=a.get("added") or stamp())
        new = "used" if shows else ("saved" if a.get("by") in ("rm-inbox", "chat") else "released")
        if new != a["status"]:
            a["status"] = new
            if new == "saved":
                a.pop("used_by", None)
            wj(ART / a["id"] / "art.json", a)
        out.append(f"{a['id']}: {new}")
    return out


def art_use(aid, slug):
    p = ART / aid / "art.json"
    if not p.exists():
        sys.exit(f"no artwork {aid}")
    a = rj(p)
    dst = ROOT / "studio/editor-assets" / slug
    dst.mkdir(parents=True, exist_ok=True)
    name = f"{a.get('for', 'any')}-{aid}{Path(a['file']).suffix}"
    shutil.copyfile(ART / aid / a["file"], dst / name)
    note = dst / "note.md"
    line = f"- `{name}` — artwork {aid} ({a.get('for')}): {a.get('note') or a.get('title')}\n"
    note.write_text((note.read_text() if note.exists() else f"# Editor art for {slug}\n\n") + line)
    a.update(status="picked", used_by=slug, used_at=stamp())      # "used" only once the post shows it (art settle)
    wj(p, a)
    print(f"✓ {aid} → studio/editor-assets/{slug}/{name}")


# ---------------------------------------------------------------- scheduled runs
def add(kind, at, tz="Asia/Kolkata", slug=None, brief="", links=(), art=(), by="chat"):
    if kind not in KINDS:
        sys.exit(f"kind must be one of {KINDS}")
    when = parse_at(at, tz)
    iid = f"{when.astimezone(IST):%Y%m%d-%H%M}-{slugify(slug or kind)}"
    item = {"id": iid, "kind": kind, "run_at": when.astimezone(IST).isoformat(timespec="minutes"), "slug": slug or "",
            "brief": brief, "links": list(links), "artwork": list(art), "status": "pending", "by": by, "added": stamp()}
    wj(ITEMS / f"{iid}.json", item)
    print(f"✓ scheduled {iid} · {kind} at {item['run_at']}")
    return item


def recurring(all_runs=False):
    p = SCH / "recurring.json"
    return [r for r in (rj(p).get("runs", []) if p.exists() else []) if all_runs or r.get("enabled", True)]


def due(now, runner="all"):
    keep = lambda k: runner == "all" or (k in GITHUB_KINDS) == (runner == "github")
    return [d for d in _due(now) if keep(d[2]["kind"])]


def _due(now):
    out = []
    for p in sorted(ITEMS.glob("*.json")):
        it = rj(p)
        if it["status"] == "pending" and datetime.fromisoformat(it["run_at"]) <= now:
            out.append(("item", it["id"], it))
    today = now.date()                                 # no "skip a day": each of the four posts has its own switch (editor 2026-11-27)
    for r in recurring():
        days = [DAYS[d] for d in r.get("days", "mon,tue,wed,thu,fri").split(",")]
        if today.weekday() not in days or (r.get("market_days") and today.isoformat() in holidays()):
            continue
        hh, mm = map(int, r["at"].split(":"))
        start = datetime(today.year, today.month, today.day, hh, mm, tzinfo=ZoneInfo(r.get("tz", "Asia/Kolkata")))
        late = start + timedelta(minutes=r.get("late_after_min", 150))
        rid = f"{today.isoformat()}-{r['id']}"
        if start <= now <= late and not (RUNS / f"{rid}.json").exists():
            out.append(("recurring", rid, r | {"date": today.isoformat()}))
    return out


def missed(now):
    """Today's recurring runs whose late window has passed with no runs/<rid>.json (E-057)."""
    today, out = now.date(), []
    for r in recurring():
        days = [DAYS[d] for d in r.get("days", "mon,tue,wed,thu,fri").split(",")]
        if today.weekday() not in days or (r.get("market_days") and today.isoformat() in holidays()):
            continue
        hh, mm = map(int, r["at"].split(":"))
        start_ = datetime(today.year, today.month, today.day, hh, mm, tzinfo=ZoneInfo(r.get("tz", "Asia/Kolkata")))
        rid = f"{today.isoformat()}-{r['id']}"
        if now > start_ + timedelta(minutes=r.get("late_after_min", 150)) and not (RUNS / f"{rid}.json").exists():
            out.append(rid)
    return out


def start(iid):
    p = ITEMS / f"{iid}.json"
    if p.exists():
        it = rj(p); it.update(status="started", started=stamp())
        it["slug"] = it["slug"] or f"{it['kind']}-{iid[:8]}"
        wj(p, it); print(it["slug"]); return it["slug"]
    m = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)", iid)
    r = next((r for r in recurring(all_runs=True) if m and r["id"] == m.group(2)), None)   # Build now works with the switch off
    if not r:
        sys.exit(f"no scheduled item or recurring run {iid}")
    slug = r.get("slug_pattern", "{id}-{date}").format(id=r["id"], date=m.group(1))
    wj(RUNS / f"{iid}.json", {"id": iid, "recurring": r["id"], "date": m.group(1), "slug": slug, "status": "started", "started": stamp()})
    print(slug)
    return slug


def finish(iid, failed=None, cancel=False):
    p = ITEMS / f"{iid}.json"
    if not p.exists():
        p = RUNS / f"{iid}.json"
    if not p.exists():
        sys.exit(f"no {iid}")
    it = rj(p)
    it["status"] = "cancelled" if cancel else ("failed" if failed else "done")
    it["finished"] = stamp()
    if failed:
        it["error"] = failed
    else:
        it.pop("error", None)
    wj(p, it)
    print(f"✓ {iid} {it['status']}")


def ingest():
    """RM Inbox writes queue files by API commit; turn them into shelf entries / scheduled items"""
    n = 0
    for q in sorted((ART / "queue").glob("*.json")) if (ART / "queue").exists() else []:
        j = rj(q)
        f = q.parent / j.get("file", "")
        if not j.get("file") or not f.is_file():
            (q.with_suffix(".error.txt")).write_text(f"The picture named in {q.name} ({j.get('file')}) isn't in the upload.\n")
            continue
        art_add(f, j.get("use_on") or None, j.get("slot", "any"), j.get("for", "any"), j.get("title", ""), j.get("note", ""),
                by="rm-inbox", added=j.get("added"))
        f.unlink(); q.unlink(); n += 1
    for q in sorted((SCH / "queue").glob("*.json")) if (SCH / "queue").exists() else []:
        j = rj(q)
        try:
            add(j["kind"], j["run_at"], j.get("tz", "Asia/Kolkata"), j.get("slug"), j.get("brief", ""), j.get("links", []),
                j.get("artwork", []), by="rm-inbox")
            q.unlink(); n += 1
        except (KeyError, SystemExit) as e:
            q.with_suffix(".error.txt").write_text(f"Couldn't schedule {q.name}: {e}. Needs kind + run_at (YYYY-MM-DD HH:MM IST).\n")
    print(f"{n} RM Inbox item(s) ingested")


# ---------------------------------------------------------------- deep dives (studio/schedule/DEEPDIVE.md)
def deepdive_skip(date, edition):
    """why the scheduled deep-dive build must not start (None = build): the editor already chose (built from the app) or
    skipped it, or (evening only) every Claude account is under 15 % of its weekly limit. Otherwise the menu's top pick → auto."""
    p = ROOT / "news/deepdive" / date / f"{edition}.json"
    m = rj(p) if p.exists() else {}
    st = m.get("status", "")
    if st in ("chosen", "building", "built"):
        return f"already {st} from RM Inbox"
    if st == "skipped":
        return "skipped by the editor"
    if edition == "evening":
        u = ROOT / "studio/usage.json"
        accs = [a for a in (rj(u).get("accounts", []) if u.exists() else []) if a.get("ok") and a.get("weekly")]
        if accs and all((a["weekly"].get("left") or 0) < 15 for a in accs):
            if m:
                m.update(status="skipped", skipped_why="every Claude account under 15 % of its weekly limit"); wj(p, m)
            return "weekly guard: every Claude account under 15 % of its weekly limit"
    if m.get("candidates"):
        m.update(status="auto", chosen=m.get("top") or m["candidates"][0]["id"], chosen_at=stamp(), by="scheduler"); wj(p, m)
    return None


# ---------------------------------------------------------------- cli
def queue_run(iid, run, slug):
    """Attach at most one pending editor topic to a recurring Sankey request.
    Both the assignment and build are committed together by the scheduler.
    """
    import build_now
    note = run.get("brief", "")
    topic = None
    if run["kind"] == "flowviz" and run.get("id") == "flowviz" and not note:
        for path in sorted((SCH / "flow-topics").glob("*.json")):
            try:
                item = rj(path)
            except (OSError, ValueError):
                continue
            if not isinstance(item, dict) or item.get("status") != "queued":
                continue
            value = item.get("topic")
            if not isinstance(value, str) or not 0 < len(value.strip()) <= 180:
                continue
            note = " ".join(value.split())
            if not note:
                continue
            topic = path, item
            break
    build_now.request(slug, run["kind"], note, iid, by="scheduler", prefer=run.get("account", ""))
    if topic:
        path, item = topic
        wj(path, dict(item, status="assigned", slug=slug, assigned=stamp()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["art", "add", "list", "due", "start", "finish", "cancel", "ingest", "github-queue", "missed"])
    ap.add_argument("--runner", default="claude", choices=["claude", "github", "all"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--use-on"); ap.add_argument("--slot", default=None); ap.add_argument("--for", dest="role", default="any")
    ap.add_argument("--title", default=""); ap.add_argument("--note", default="")
    ap.add_argument("--at"); ap.add_argument("--tz", default="Asia/Kolkata"); ap.add_argument("--slug")
    ap.add_argument("--brief", default=""); ap.add_argument("--link", action="append", default=[])
    ap.add_argument("--art", action="append", default=[]); ap.add_argument("--now"); ap.add_argument("--all", action="store_true")
    ap.add_argument("--failed"); ap.add_argument("--image")
    a = ap.parse_args()
    A = a.args
    if a.cmd == "art":
        sub = A[0] if A else "list"
        if sub == "add":
            art_add(A[1], a.use_on, a.slot or ("premarket" if a.use_on else "any"), a.role, a.title, a.note)
        elif sub == "list":
            for x in art_all():
                if a.all or x["status"] == "saved":
                    print(f"{x['status']:6} {x['id']} · use on {x.get('use_on') or '—'} ({x.get('slot')}) · for {x.get('for')} · {x.get('note') or x.get('title')}"
                          + (f" · used by {x['used_by']}" if x.get("used_by") else ""))
        elif sub == "auto":
            print(json.dumps(art_auto(A[1], a.slot or "premarket"), indent=2, ensure_ascii=False))
        elif sub == "choose":
            art_choose(A[1], A[2], a.slot or "any", a.image, a.note)
        elif sub == "settle":
            print("\n".join(art_settle(A[1])) or "nothing to settle")
        elif sub == "pick":
            print(json.dumps(art_pick(A[1], a.slot or "premarket"), indent=2, ensure_ascii=False))
        elif sub == "use":
            art_use(A[1], A[2])
        elif sub == "taste":
            art_taste(A[1])
        else:
            sys.exit("art add|list|pick|use|auto|choose|settle|taste")
    elif a.cmd == "add":
        if not A or not a.at:
            sys.exit("add <kind> --at 'YYYY-MM-DD HH:MM'")
        add(A[0], a.at, a.tz, a.slug, a.brief, a.link, a.art)
    elif a.cmd == "list":
        for p in sorted(ITEMS.glob("*.json")):
            it = rj(p)
            if a.all or it["status"] in ("pending", "started"):
                print(f"{it['status']:9} {it['id']} · {it['kind']} at {it['run_at']} · {it.get('slug') or ''} {it.get('brief', '')[:60]}")
        for r in recurring():
            print(f"recurring {r['id']} · {r['kind']} · {r.get('days')} {r['at']} {r.get('tz', 'Asia/Kolkata')}")
    elif a.cmd == "due":
        now = datetime.fromisoformat(a.now).astimezone(IST) if a.now else now_ist()
        d = due(now, a.runner)
        if not d:
            print("NONE"); return
        for kind, iid, x in d:
            print(f"DUE {iid} · {x['kind']} · " + (f"recurring {x['id']} for {x['date']}" if kind == "recurring"
                  else f"at {x['run_at']} · slug {x.get('slug') or '—'} · {len(x.get('links', []))} link(s) · art {','.join(x.get('artwork', [])) or '—'}"))
    elif a.cmd == "github-queue":
        sys.path.insert(0, str(ROOT / "engine"))
        import build_now
        now = datetime.fromisoformat(a.now).astimezone(IST) if a.now else now_ist()
        d = due(now, "github")
        for kind, iid, x in d:
            if x["kind"] in ("midday", "evening"):            # deep dive (DEEPDIVE.md §4): the editor's pick or the menu's top
                why = deepdive_skip(x["date"], x["kind"])
                if why:
                    slug = start(iid); finish(iid, cancel=True); print(f"SKIP {iid}: {why}"); continue
            slug = start(iid)
            queue_run(iid, x, slug)
        # references the editor sent (RM Inbox → Learning center) are studied at the next run (editor 2026-11-27)
        idx = ROOT / "references/index.json"
        new = [c["id"] for c in (json.loads(idx.read_text()).get("cards", []) if idx.exists() else []) if not c.get("studied") or c.get("rerouted")]
        # one study at a time, and at most one every 6 hours: a study that failed or left a card unstudied must not
        # re-queue itself every hour and burn the Claude plan (audit 2026-11-27)
        recent = now - timedelta(hours=6)
        studies = [json.loads(q.read_text()) for q in (ROOT / "studio/schedule/build").glob("*.json") if '"study"' in q.read_text()]
        busy = any(s.get("kind") == "study" and (s.get("status") in ("pending", "running", "limited")
                   or datetime.fromisoformat(s.get("added") or "2000-01-01T00:00:00+05:30") > recent) for s in studies)
        # voice shelf (editor 2026-12-08): newspaper / Instagram pages from RM Inbox → Saved → Voice, studied by the voice-coach in
        # the same study run; an upload past its month rotating out also queues one (VOICE.md is re-synthesised without it)
        import voice
        vlive = voice.items(False)
        vnew = [j["id"] for j in vlive if j.get("status") != "studied"]
        vold = [j["id"] for j in vlive if not j.get("pinned") and voice.age_days(j) > voice.ROTATE_DAYS]
        if (new or vnew or vold) and not busy:
            from carousel_usage import read_json
            references = [read_json(ROOT / "references/inbox" / f"{card_id}.json", {}) for card_id in new]
            actions = sorted({ref["action"] for ref in references if ref.get("action")})
            brief = "; ".join(x for x in (f"{len(new)} reference(s) waiting: {', '.join(new[:8])}" if new else "",
                                          f"voice shelf: {len(vnew)} upload(s) to study" if vnew else "",
                                          f"voice shelf: {len(vold)} upload(s) rotate out" if vold else "") if x)
            build_now.request(f"study-{now:%Y%m%d-%H%M}", "study", brief, by="scheduler", reference_actions=actions)
            d = d + [("study", "study", {})]
        print(f"QUEUED {len(d)}")
    elif a.cmd == "missed":            # E-057: a recurring run whose window closed with nothing queued = the clocks failed
        now = datetime.fromisoformat(a.now).astimezone(IST) if a.now else now_ist()
        miss = missed(now)
        for rid in miss:
            print(f"MISSED {rid} — its window closed and nothing queued it (GitHub cron and RM kick both failed)")
        print(f"MISSED {len(miss)}" if miss else "MISSED none")
        if str(now.year) not in rj(SCH / "market-holidays.json"):
            print(f"WARN no NSE holiday list for {now.year} in studio/schedule/market-holidays.json — posts will run on holidays")
    elif a.cmd == "start":
        start(A[0])
    elif a.cmd in ("finish", "cancel"):
        finish(A[0], a.failed, a.cmd == "cancel")
    elif a.cmd == "ingest":
        ingest()


if __name__ == "__main__":
    main()
