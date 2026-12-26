"""the dry run goes on when only the stand-in picture's own colours refuse the cover words (postmarket-2026-12-17-v2, 26 December)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dry_run  # noqa: E402

C = "✗ cover option a · local contrast below 4.5:1 on ‘Sensex and Bank Nifty also beat theirs.’ — move the text off the artwork"


def test_only_the_stand_ins_contrast_is_tried_again():
    assert dry_run.only_contrast(["COVER OPTIONS FAILED: poster.py concepts exit 1", C])


def test_a_fault_of_the_words_still_ends_it():
    assert not dry_run.only_contrast([C, "✗ cover option a · 2 % appears in both ‘far above 2%’ and ‘wants 2%’"])


def test_a_crash_is_not_tried_again():
    assert not dry_run.only_contrast(["COVER OPTIONS FAILED: poster.py concepts exit 1"])
