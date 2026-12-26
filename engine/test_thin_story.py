"""A test story whose page is too thin is set aside before its build costs an attempt (E-421: midday-2026-12-25-v6's Mint page
gave 65 words and no figure; the build spent an attempt to stop at facts). Live posts and unreadable pages run as before."""
import json
import sys
import types

import pytest

import build_now

GOOD = ("Sales rose 12% to ₹4,200 crore. The company opened 40 stores in October. Its profit fell to ₹310 crore on higher rents. "
        "Chief executive Asha Rao said the board had approved a new plant.")
LINK = "Editor's story link: https://www.livemint.com/industry/rising-costs-fmcg-2027-1.html"


def page(words, text):
    return {"words": words, "paragraphs": [text]}


@pytest.fixture
def q(tmp_path, monkeypatch):
    monkeypatch.setattr(build_now, "ROOT", tmp_path)
    monkeypatch.setattr(build_now, "Q", tmp_path / "studio/schedule/build")
    (tmp_path / "studio/schedule/build").mkdir(parents=True)
    monkeypatch.delenv("GITHUB_OUTPUT", raising=False)
    return tmp_path


def fake_article(monkeypatch, pages):
    import article
    monkeypatch.setattr(article, "read", lambda url: (pages[url.rsplit("/", 1)[-1]], "browser"))


def put(q, name, **r):
    p = q / "studio/schedule/build" / f"{name}.json"
    p.write_text(json.dumps({"status": "pending", "kind": "midday", **r}))
    return p


def test_a_thin_test_story_is_set_aside_and_the_next_runs(q, monkeypatch, capsys):
    fake_article(monkeypatch, {"rising-costs-fmcg-2027-1.html": page(65, "Mumbai: consumer goods companies face a tougher 2027."),
                               "ok.html": page(600, GOOD)})
    thin = put(q, "build-1-a", slug="midday-2026-12-25-v6", note=LINK, controller_test=True)
    good = put(q, "build-2-b", slug="midday-2026-12-25-v5", note="Editor's story link: https://x.in/ok.html", controller_test=True)
    build_now.prepare()
    assert json.loads(thin.read_text())["status"] == "thin" and "65 words" in json.loads(thin.read_text())["thin_why"]
    got = json.loads(good.read_text())
    assert got["status"] == "running" and got["attempts"] == 1
    assert "midday-2026-12-25-v5" in capsys.readouterr().out


def test_a_story_with_words_but_no_money_or_percentage_figure_is_thin(q, monkeypatch):
    fake_article(monkeypatch, {"rising-costs-fmcg-2027-1.html": page(400, "Companies say demand may recover in 2027 after a weak year.")})
    r = {"slug": "s", "note": LINK, "controller_test": True}
    assert "no money or percentage figure" in build_now.thin_story(r)


def test_live_posts_resumes_read_stories_and_unreadable_pages_run_as_before(q, monkeypatch):
    fake_article(monkeypatch, {"rising-costs-fmcg-2027-1.html": page(65, "short")})
    assert build_now.thin_story({"slug": "s", "note": LINK}) == ""                                   # live post
    assert build_now.thin_story({"slug": "s", "note": LINK, "controller_test": True, "attempts": 1}) == ""   # already ran
    (q / "news/inbox/s").mkdir(parents=True)
    (q / "news/inbox/s/article.md").write_text("read")
    assert build_now.thin_story({"slug": "s", "note": LINK, "controller_test": True}) == ""           # story already read
    import article
    def refuse(url):
        raise article.ReadError("plain: 403")
    monkeypatch.setattr(article, "read", refuse)
    assert build_now.thin_story({"slug": "t", "note": LINK, "controller_test": True}) == ""           # the build judges it


def test_a_thin_story_is_never_counted_as_a_failed_build():
    """the failure replay and the attempt counts read failed or dead records; a set-aside story is neither, and has no start"""
    import inspect
    src = inspect.getsource(build_now.prepare)
    assert 'status="thin"' in src and "started" not in src.split('status="thin"')[1].split("\n")[0]


def test_the_same_story_sent_again_after_it_was_set_aside_is_not_held_behind_it(q):
    a = {"slug": "s", "note": LINK, "controller_test": True, "status": "thin", "added": "2026-12-26T03:00:00+05:30"}
    b = {**a, "status": "pending", "added": "2026-12-26T04:00:00+05:30"}
    pa, pb = q / "studio/schedule/build/build-1-s.json", q / "studio/schedule/build/build-2-s.json"
    assert build_now.same_ask(pb, b, [(pa, a), (pb, b)]) is None


GOLD = ("Gold is widely considered a safe-haven asset. Experts said that investors should understand their financial goals. MCX gold price down nearly "
        "30%Notably, Gold has witnessed significant volatility in 2026. The precious metal has lost nearly 30% from its January peak of ₹1.76 lakh. If "
        "gold finishes 2026 in the red, it will be the first negative year since 2021. The Fed has also signalled two more hikes in 2027. Gold should "
        "form part of a diversified portfolio, with an allocation of 5-10%. A holding horizon of three to five years would be preferable. Views and "
        "recommendations above are those of analysts. We advise investors to check with certified financial experts.")
ORDER = ("Sebi on Monday directed intermediaries to stop publishing grey market premiums. The regulator cautioned investors against relying on them. "
         "The regulator clarified that these trades happen outside Indian exchanges. Chairman Tuhin Kanta Pandey said Sebi was examining a platform for "
         "companies before their listing. A paper will be released soon by Sebi.")


def test_many_words_of_advice_are_a_thin_story(q, monkeypatch):
    """midday-2026-12-26-v3: 480 words, three things to check; its plan cost 19,836 tokens and stopped"""
    import article
    assert len(article.checkable(GOLD)) == 3 and "3 different checkable things" in article.too_thin(GOLD)
    fake_article(monkeypatch, {"rising-costs-fmcg-2027-1.html": page(480, GOLD)})
    assert "checkable" in build_now.thin_story({"slug": "s", "note": LINK, "controller_test": True})


def test_a_story_without_a_figure_can_still_hold_enough():
    """a regulator's order (evening-2026-11-29-2) or a filing carries a post on what was said and done"""
    import article
    assert article.too_thin(GOOD) == "" and article.too_thin(ORDER) == ""


def test_a_point_told_again_counts_once():
    import article
    assert len(article.checkable("Sales rose 12% in the quarter to September. In the quarter to September, sales rose 12%.")) == 1


def test_browser_is_made_ready_before_the_page_is_read(q, monkeypatch):
    seen = []
    import article
    monkeypatch.setattr(build_now, "browser_ready", lambda: seen.append("ready"))
    monkeypatch.setattr(article, "read", lambda url: (seen.append("read") or page(65, "No figure here."), "browser"))
    assert build_now.thin_story({"controller_test": True, "slug": "x", "note": LINK})
    assert seen == ["ready", "read"]
