"""a cover refused only for the picture lent to it gets another one, so the free audit is read to its end (E-526)"""
import os

import dry_run

CONTRAST = "✗ cover option a · local contrast below 4.5:1 on ‘Sensex and Bank Nifty also beat theirs.’ — move the text off the artwork"      # postmarket-2026-12-17-v2


def test_only_contrast_on_a_lent_picture_asks_for_another():
    assert dry_run.picture_only(["COVER OPTIONS FAILED: poster.py concepts exit 1", CONTRAST])
    assert not dry_run.picture_only([CONTRAST, "✗ cover option c · 2 % appears in both ‘far above 2%’ and ‘wants 2%’"])
    assert not dry_run.picture_only(["COVER OPTIONS FAILED: poster.py concepts exit 1"])


def test_only_the_options_are_thrown_away(tmp_path):
    cover = tmp_path / "studio/posters/x-cover"
    for f in ("concepts/concepts.json", "assets/seedream/option-a.png", "assets/person.png", "cover-spec.json"):
        (cover / f).parent.mkdir(parents=True, exist_ok=True)
        (cover / f).write_text("x")
    dry_run.without_options(tmp_path, "x")
    assert sorted(f.name for f in cover.rglob("*") if f.is_file()) == ["cover-spec.json", "person.png"]


STUB = '''
def fix(slug): open("fixed", "w").write(slug)
def check(slug): return {"Edition copy": ["slide 1: a", "slide 3: opens with 'For …,'", "slide 6: opens with 'For …,'"], "Follow on slide 3": ["slide 3: no carrier"]}
def copy_blockers(found): return [f"{gate}: {x}" for gate, rows in found.items() for x in rows or []]
'''


def test_a_run_ended_by_a_lent_picture_still_reads_the_words(tmp_path):
    """premarket-2026-12-17-v2: a small stand-in ended the dry run in `art`, and the render refused slides 3, 4 and 6 after the pictures (E-616)"""
    (tmp_path / "engine").mkdir()
    (tmp_path / "engine/preflight.py").write_text(STUB)
    said = dry_run.unread_words(tmp_path, "p", dict(os.environ))
    assert said == [f"preflight (copy): Edition copy: slide {n}: opens with 'For …,'" for n in (3, 6)]          # what a later stage writes is not judged yet
    assert (tmp_path / "fixed").read_text() == "p"             # after the mechanical fixes, as the render reads them


def test_a_name_with_a_roman_numeral_keeps_it():
    import carousel
    import preflight
    line = "Investors including Peak XV Partners may sell."
    assert preflight._decap(line, ()) == line and not carousel.allcaps(line)
    assert carousel.allcaps("Profit RISES")

def test_slide_1_and_a_broken_check_say_nothing(tmp_path):
    lines = ["Edition copy: slide 1: 2% of what?", "Edition copy: slide 4: 2% of what?", "Edition copy: couldn't be checked: KeyError"]
    assert dry_run.settled(lines) == [lines[1]]
    assert dry_run.unread_words(tmp_path, "no-such-post", dict(os.environ)) == []
