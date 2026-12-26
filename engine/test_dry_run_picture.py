"""a cover refused only for the picture lent to it gets another one, so the free audit is read to its end (E-526)"""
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
