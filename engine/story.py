"""engine/story.py — are two post names the same story? The one place that decides it.

The queue numbers the stories of a day -v2, -v3, -v4, and a rebuild of one story carries a -v number too, so the number alone says
nothing: midday-2026-12-20-v2 is Lupin, -v3 is the 14 crore investors. A freshness check must never compare a post with its own draft,
and must compare it with every other story; a cost must hold one story's builds.

Two names are one story when a post says it "replaces" the other, or when they share a day and edition and nothing shows two stories:
  · a pre-market or post-market post is its session, whatever its number
  · two story links, or two sets of companies, with nothing in common are two stories
  · with no evidence they stay one story, as before
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_READ, _REPLACED = {}, {}


def _json(p):
    """a small file, read again only when it changed"""
    try:
        s = p.stat()
        key = (s.st_mtime_ns, s.st_size)
        if _READ.get(p, (None,))[0] != key:
            _READ[p] = (key, json.loads(p.read_text()))
        got = _READ[p][1]
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def slot(slug):
    """the day and edition a name belongs to: "midday-2026-12-20-v3" → "midday-2026-12-20\""""
    return re.sub(r"-v\d+$", "", str(slug or ""))


def _link(url):
    """a story's address without what changes between two copies of it; a bare site is no story"""
    m = re.match(r"(?:https?://)?(?:www\.|m\.)?([^/?#:]+)/+([^?#]*[^?#/])", str(url or ""))
    if not m:
        return ""
    number = re.findall(r"\d{8,}", m[2])                           # the outlet's own article number outlives a changed headline
    return f"{m[1]}/{number[-1] if number else m[2]}".lower()


def _facts(slug, root):
    """(story links, companies): what a name's own files say it is about"""
    d = root / "studio/carousels" / slug
    urls = (_json(d / "subject.json").get("urls") or [])[:1] + [_json(root / "news/inbox" / slug / "meta.json").get("url")]
    practical = _json(d / "carousel.json").get("practical")
    names = (practical.get("companies") if isinstance(practical, dict) else None) or []
    return {x for x in map(_link, urls) if x}, {re.sub(r"\W+|\b(?:ltd|limited)\b", " ", str(n).lower()).strip() for n in names}


def _alike(a, b, root):
    if slot(a) != slot(b):
        return False
    if a == b or re.match(r"(?:pre|post)market-", a):
        return True
    (la, ca), (lb, cb) = _facts(a, root), _facts(b, root)
    if la & lb or ca & cb:
        return True
    return not (la and lb or ca and cb)


def _number(slug):
    m = re.search(r"-v(\d+)$", slug)
    return int(m[1]) if m else 1


def _own(slug, root):
    """the first name of this story on its day; the day's own name when nothing says which story it is"""
    if re.match(r"(?:pre|post)market-", slug) or not any(_facts(slug, root)):
        return slot(slug)
    names = {p.name for where in ("studio/carousels", "news/inbox") for p in (root / where).glob(slot(slug) + "*") if slot(p.name) == slot(slug)}
    return next((n for n in sorted(names | {slug}, key=_number) if _alike(n, slug, root)), slug)


def _replaced(root):
    """{a story a later post says it replaces: that post}, read once in a process"""
    if root in _REPLACED:
        return _REPLACED[root]
    out = _REPLACED[root] = {}
    for where, name in (("studio/carousels", "carousel.json"), ("studio/posters", "poster.json")):
        for f in (root / where).glob(f"*/{name}"):
            old = _json(f).get("replaces")
            for o in [old] if isinstance(old, str) else old or []:
                out[_own(o, root)] = f.parent.name
    return out


def story(slug, root=None):
    """one name for all the builds of a story"""
    root = Path(root or ROOT)
    own = _own(str(slug or ""), root)
    new = _replaced(root).get(own)
    return _own(new, root) if new else own


def same(a, b, root=None):
    root = Path(root or ROOT)
    if slot(a) != slot(b) and not {slot(a), slot(b)} & {slot(x) for kv in _replaced(root).items() for x in kv}:
        return False
    return story(a, root) == story(b, root)
