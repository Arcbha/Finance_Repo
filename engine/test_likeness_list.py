"""E-336 (Account 2 finding, 25 Dec 2026): the likeness list stopped growing on 16 Dec, and the element ledger had grown ten phrases into
about seventy elements. The list is written on every pass; a shape links only to what recent posts used; a picture band is a zone; an
element is its defining shape; the house structure of the slide grammar does not rest."""
import json
import re
import tempfile
from pathlib import Path

import pytest
import sameness as S

HERE = Path(__file__).resolve().parent


def small():
    L = {"version": 2, "elements": {}, "posts": {}}
    for slug, phrases in (("old-a", ["speed streaks across the frame"]), ("old-b", ["oil tanker seen from above"]),
                          ("new-1", ["pharmacy counter photo in an upper picture band"]), ("new-2", ["duotone portrait of a person"])):
        L["posts"][slug] = {"phrases": phrases, "elements": [S.match(L, ph, create=True)[0] for ph in phrases]}
    return L


def test_a_picture_band_is_a_zone_not_a_streak():
    assert "streak" not in S.concepts("pharmacy counter photo in an upper picture band")
    assert "streak" not in S.concepts("headline and body above a photo strip at the foot")
    assert "streak" in S.concepts("ribbon bands across the foot") and "streak" in S.concepts("striped band along the foot")


def test_an_element_is_its_defining_shape():
    L = small()
    eid, _ = S.match(L, "speed streaks across the frame")
    got, how = S.match(L, "oil tanker with a wake across the frame", create=True)
    assert got != eid


def test_old_merges_without_the_shape_are_taken_out_once():
    L = small()
    streak = L["posts"]["old-a"]["elements"][0]
    L["elements"][streak]["aliases"] += ["tanker with a spreading wake seen from above (slide 2)", "top photo band of stacked pages"]
    L["posts"]["late"] = {"phrases": ["tanker with a spreading wake seen from above (slide 2)"], "elements": [streak]}
    moves = S.unzone(L)
    assert {m[0] for m in moves} == {"tanker with a spreading wake seen from above (slide 2)", "top photo band of stacked pages"}
    assert streak not in L["posts"]["late"]["elements"] and L["posts"]["late"]["elements"]
    assert S.unzone(L) == []


def test_a_shared_shape_links_only_to_what_recent_posts_used(monkeypatch):
    L = small()
    ids = S.window_ids(L, ["new-1", "new-2"])
    assert all(len(v) == 1 for v in ids.values())             # nobody's list reaches into old-a or old-b
    L["posts"]["new-1"]["elements"] += L["posts"]["old-a"]["elements"]   # an old all-ledger link, as recorded before E-336
    assert S.window_ids(L, ["new-1", "new-2"])["new-1"] == S.own(L, "new-1")


def test_the_house_structure_does_not_rest_and_a_look_does():
    L = small()
    lay, _ = S.match(L, "text card over picture band", create=True)
    cov, _ = S.match(L, "looping video cover over a photograph", create=True)
    face = L["posts"]["new-2"]["elements"][0]
    assert not S.pictured(L, lay) and not S.pictured(L, cov) and S.pictured(L, face)


def test_every_pass_writes_the_rotation_memory():
    src = (HERE / "carousel.py").read_text()
    call = src.index("remember(a.slug, spec, slides)")
    block = src.rindex("if not a.audit:", 0, call)
    between = src[block:call]
    assert "sync_index_audit" in between and between.count("\n        if ") >= 1    # outside the full-render-only block
    assert re.search(r"\n        if ok:\s+# rotation memory", src)


def test_lupin_is_not_refused_once_the_passed_posts_join_the_list(monkeypatch):
    """Account 2's case: with the four posts that passed added to a copy of the list, midday-2026-12-20-v2 rests on nothing"""
    # the list as it stood for that post: each new build joins the live one, and two later posts with office towers at dusk failed this
    # test on main without any change of code (26 December, E-554)
    reg = {k: v for k, v in json.loads(S.PALETTE_REG.read_text()).items() if re.sub(r"\D", "", k)[:8] <= "20261220"}
    for p in ("midday-2026-12-21-v2", "premarket-2026-12-23", "premarket-2026-12-24", "evening-2026-12-21-v3"):
        reg[p] = []
    tmp = Path(tempfile.mkdtemp()) / "palettes.json"
    tmp.write_text(json.dumps(reg))
    monkeypatch.setattr(S, "PALETTE_REG", tmp)
    L = S.ledger()
    monkeypatch.setattr(S, "ledger", lambda: L)
    slug = "midday-2026-12-20-v2"
    rest = S.resting(slug)
    mine = S.window_ids(L, [slug] + S.recent(slug, S.WINDOW))[slug]
    assert len(mine) <= 12 and not [e for e in mine if e in rest]


def test_a_saved_link_counts_only_where_the_post_names_that_shape():
    """Account 2, revision 2: links saved before E-336 came back once a window post really used the element"""
    L = small()
    streak = L["posts"]["old-a"]["elements"][0]
    L["posts"]["new-1"]["elements"].append(streak)                       # an old all-ledger link
    L["posts"]["new-3"] = {"phrases": ["ribbon of light across the sky"], "elements": [streak]}
    S.match(L, "ribbon of light across the sky", create=True)
    L["elements"][streak]["aliases"].append("ribbon of light across the sky")
    got = S.window_ids(L, ["new-1", "new-3"])
    assert streak in got["new-3"] and streak not in got["new-1"]


def test_a_real_repeated_look_still_rests(monkeypatch):
    L = small()
    for p in ("new-3", "new-4"):
        L["posts"][p] = {"phrases": ["duotone portrait of a person"], "elements": [S.match(L, "duotone portrait of a person", create=True)[0]]}
    monkeypatch.setattr(S, "ledger", lambda: L)
    monkeypatch.setattr(S, "recent", lambda slug, n: ["new-2", "new-3", "new-4"][-n:])
    face = L["posts"]["new-2"]["elements"][0]
    assert face in S.resting("next") and len(set(S.resting("next")[face])) == 3
