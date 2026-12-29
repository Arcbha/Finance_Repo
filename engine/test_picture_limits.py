import json

import picture_limits as L
import seedream


def buy(root, slug, *slides, sent=()):
    for k, n in enumerate(slides):
        d = root / ("studio/posters/x-cover" if n == 1 else "studio/carousels/x").replace("x", slug, 1) / "assets/seedream"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"p{k}.seedream.json").write_text(json.dumps({"slide_number": n, "model": seedream.FLASH}))
    for k in sent:
        d = root / f"studio/carousels/{slug}/assets/seedream"
        (d / f"lost{k}.seedream-sent.json").write_text(json.dumps({}))


def test_one_correction_a_slide_and_two_a_post(tmp_path):
    buy(tmp_path, "a", 1, 1, 2, 3)
    assert L.refuse(tmp_path, "a", "slide", 3) == ""
    buy(tmp_path, "b", 1, 2, 3, 3)
    assert "slide 3" in L.refuse(tmp_path, "b", "slide", 3) and L.refuse(tmp_path, "b", "slide", 2) == ""
    buy(tmp_path, "c", 2, 2, 3, 3, 4)
    assert "2 corrected" in L.refuse(tmp_path, "c", "slide", 4) and L.refuse(tmp_path, "c", "slide", 5) == ""


def test_three_cover_pictures_and_a_dollar_limit(tmp_path):
    buy(tmp_path, "a", 1, 1, 1)
    assert "cover" in L.refuse(tmp_path, "a", "cover")
    buy(tmp_path, "b", *range(1, 8))
    assert "$" in L.refuse(tmp_path, "b", "slide", 8, cost=.2)


def test_a_request_whose_answer_never_came_counts(tmp_path):
    buy(tmp_path, "a", 2, sent=(1,))
    assert len(L.bought(tmp_path, "a")) == 2


def test_the_count_is_on_disk_so_a_new_build_does_not_start_from_nought(tmp_path):
    buy(tmp_path, "a", 5, 5)
    assert L.refuse(tmp_path, "a", "slide", 5) and L.refuse(tmp_path, "other", "slide", 5) == ""


def test_the_fifteen_bought_pictures_against_the_limits(tmp_path):
    """28 and 29 December: IPO 1 3 4 5 3 4, gold 1 2 3 4 5 7 3 5 7. Only gold's third correction would have been refused"""
    said = []
    for slug, bought in (("ipo", (1, 3, 4, 5, 3, 4)), ("gold", (1, 2, 3, 4, 5, 7, 3, 5, 7))):
        for k, n in enumerate(bought):
            if L.refuse(tmp_path, slug, "cover" if n == 1 else "slide", n):
                said.append((slug, k, n)); continue
            d = tmp_path / (f"studio/posters/{slug}-cover" if n == 1 else f"studio/carousels/{slug}") / "assets/seedream"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"p{k}.seedream.json").write_text(json.dumps({"slide_number": n, "model": seedream.FLASH}))
    assert said == [("gold", 8, 7)]
