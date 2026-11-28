#!/usr/bin/env python3
"""engine/popculture.py — the editor's POP-CULTURE SHELF (editor 2026-11-28: "a feature that I can input for ex Koffee with
Karan … it can use its visual art like the couch or the koffee, or the headline, as minimal inspiration while writing a
story … Koffee with Karan was just one reference: it could be a movie in trend, a news in trend, a controversy, anything
going hot in social media").

A cue = anything hot the editor remembers (show, film, trending news, controversy, a viral moment). The **pop-wit** agent
may use one in any post (carousel, pre/post-market, deep dive, poster, reel, caption) ONLY when it lands witty, humorous or
crafty; otherwise none, and the post is made the usual way. No cue saved → the post is made the usual way. Rules: studio/POPCULTURE.md.

    studio/popculture/<id>/cue.json   {id, name, note, images:[…], added, by, archived, uses:[{slug, date, status, how}]}
    studio/popculture/<id>/01.jpg …   the editor's pictures (inspiration only)
    studio/popculture/config.json     {"cooldown_days": 14}

    python3 engine/popculture.py add "<name>" [--note "…"] [--image f]…     (from the chat; RM Inbox writes the same files)
    python3 engine/popculture.py list [--all]
    python3 engine/popculture.py offer [--date YYYY-MM-DD]   → JSON: every cue the agent may use today (not archived, not in
                                                             cooldown, not reserved by another post), freshest first
    python3 engine/popculture.py use <id> <slug> --how "where + the line/visual"   → reserves it for <slug> (status picked)
    python3 engine/popculture.py drop <slug>                 → the post set the cue aside: release the reservation
    python3 engine/popculture.py settle <slug>               → after a PASS render: picked → used (cooldown starts);
                                                             carousel.py and poster.py run it; reels run it at /render
    python3 engine/popculture.py archive <id> [--undo]
"""
import argparse, json, re, shutil, sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
POP = ROOT / "studio/popculture"
IST = ZoneInfo("Asia/Kolkata")
IMG = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}


def today():
    return datetime.now(IST).date()


def stamp():
    return datetime.now(IST).strftime("%Y-%m-%dT%H:%M:%S+05:30")


def rj(p):
    return json.loads(Path(p).read_text())


def wj(p, d):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


def cooldown():
    c = POP / "config.json"
    return int(rj(c).get("cooldown_days", 14)) if c.exists() else 14


def cues():
    return [rj(p) for p in sorted(POP.glob("*/cue.json"))]


def save(c):
    wj(POP / c["id"] / "cue.json", c)


def last_used(c):
    d = [u["date"] for u in c.get("uses", []) if u.get("status") == "used" and u.get("date")]
    return max(d) if d else None


def state(c, on=None):
    """ready | picked (reserved by a post being built) | cooling (used, back on <date>) | archived"""
    on = on or today()
    if c.get("archived"):
        return "archived", None
    if any(u.get("status") == "picked" for u in c.get("uses", [])):
        return "picked", next(u["slug"] for u in c["uses"] if u.get("status") == "picked")
    lu = last_used(c)
    if lu:
        back = datetime.strptime(lu[:10], "%Y-%m-%d").date() + timedelta(days=cooldown())
        if on < back:
            return "cooling", back.isoformat()
    return "ready", None


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "cue"


def add(name, note="", images=(), by="chat"):
    cid = f"{datetime.now(IST).strftime('%Y%m%d-%H%M%S')}-{slugify(name)}"
    d = POP / cid
    d.mkdir(parents=True, exist_ok=True)
    names = []
    for i, f in enumerate(images, 1):
        f = Path(f)
        if f.suffix.lower() not in IMG:
            sys.exit(f"not a picture: {f}")
        n = f"{i:02d}{f.suffix.lower()}"
        shutil.copyfile(f, d / n)
        names.append(n)
    c = {"id": cid, "name": name, "note": note, "images": names, "added": stamp(), "by": by, "archived": False, "uses": []}
    save(c)
    print(f"✓ {cid}")
    return cid


def offer(on=None):
    out = []
    for c in cues():
        s, _ = state(c, on)
        if s != "ready":
            continue
        out.append({"id": c["id"], "name": c["name"], "note": c.get("note", ""), "added": c.get("added", "")[:10],
                    "images": [f"studio/popculture/{c['id']}/{n}" for n in c.get("images", [])],
                    "times_used": sum(u.get("status") == "used" for u in c.get("uses", [])),
                    "last_used": last_used(c),
                    "past_angles": [u.get("how", "") for u in c.get("uses", []) if u.get("status") == "used"][-3:]})
    out.sort(key=lambda x: x["added"], reverse=True)      # trends fade: freshest first; the agent judges if one has gone stale
    return out


def find(cid):
    p = POP / cid / "cue.json"
    if not p.exists():
        sys.exit(f"no pop-culture cue {cid}")
    return rj(p)


def use(cid, slug, how):
    c = find(cid)
    s, who = state(c)
    if s == "picked" and who == slug:
        print(f"{cid} already reserved for {slug}")
        return
    if s != "ready":
        sys.exit(f"{cid} is {s}{f' ({who})' if who else ''} — not offered today")
    c.setdefault("uses", []).append({"slug": slug, "date": today().isoformat(), "status": "picked", "how": how, "at": stamp()})
    save(c)
    print(f"✓ {cid} reserved for {slug}")


def _for(slug):
    for c in cues():
        for u in c.get("uses", []):
            if u.get("slug") == slug and u.get("status") == "picked":
                yield c, u


def drop(slug):
    n = 0
    for c, u in list(_for(slug)):
        c["uses"] = [x for x in c["uses"] if x is not u]
        save(c); n += 1
        print(f"{c['id']}: released")
    return n


def settle(slug):
    """the post rendered with its cue → used (cooldown starts today). The post's popculture.json says whether the cue
    survived the build ({"cue": null} = it was set aside → released)."""
    keep = None
    for p in [ROOT / "studio/carousels" / slug / "popculture.json", ROOT / "studio/posters" / slug / "popculture.json",
              ROOT / "studio/reels" / slug / "popculture.json"]:
        if p.exists():
            keep = rj(p).get("cue")
            break
    out = []
    for c, u in list(_for(slug)):
        if keep is not None and keep != c["id"]:
            c["uses"] = [x for x in c["uses"] if x is not u]
            out.append(f"{c['id']}: released (the post doesn't use it)")
        else:
            u.update(status="used", date=today().isoformat(), used_at=stamp())
            out.append(f"{c['id']}: used · back in {cooldown()} days")
        save(c)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["add", "list", "offer", "use", "drop", "settle", "archive"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--note", default="")
    ap.add_argument("--image", action="append", default=[])
    ap.add_argument("--how", default="")
    ap.add_argument("--date")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--undo", action="store_true")
    a = ap.parse_args()
    A = a.args
    if a.cmd == "add":
        add(A[0], a.note, a.image)
    elif a.cmd == "list":
        for c in cues():
            s, x = state(c)
            if s == "archived" and not a.all:
                continue
            print(f"{c['id']} · {c['name']} · {s}{f' ({x})' if x else ''} · used {sum(u.get('status') == 'used' for u in c.get('uses', []))}×")
    elif a.cmd == "offer":
        on = datetime.strptime(a.date, "%Y-%m-%d").date() if a.date else None
        print(json.dumps({"cooldown_days": cooldown(), "cues": offer(on)}, indent=2, ensure_ascii=False))
    elif a.cmd == "use":
        if not a.how:
            sys.exit("--how is required: where the cue shows (cover/headline/slide n/caption/hook) and the line or visual")
        use(A[0], A[1], a.how)
    elif a.cmd == "drop":
        drop(A[0]) or print("nothing reserved")
    elif a.cmd == "settle":
        print("\n".join(settle(A[0])) or "nothing to settle")
    elif a.cmd == "archive":
        c = find(A[0]); c["archived"] = not a.undo; save(c)
        print(f"{c['id']}: {'archived' if c['archived'] else 'back on the shelf'}")


if __name__ == "__main__":
    main()
