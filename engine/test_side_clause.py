"""slide_build.shorten: a dek's opening side clause goes when a slide is a word or two over and nothing else can (E-559)"""
import slide_build as sb

DEK = "After December’s gold price fall, watch whether slower gold lending pulls down retail credit growth."
BODY = "Jefferies sees gold loan growth slowing, cutting retail credit growth by 2.5 percentage points or more."


def slide(dek=DEK):
    return {"type": "closing", "block": "para", "heading": "RBI weighs relief as retail credit faces slower growth", "dek": dek, "copy": [BODY],
            "lockedCopy": {"dek": dek}}


def run(s, bad=lambda s: []):
    return sb.shorten({"slides": [s]}, 1, lambda: bad(s))


def test_the_opening_side_clause_goes(monkeypatch):
    monkeypatch.setattr(sb, "copy_limit", lambda s: 38)
    s = slide()
    assert sb.visible_words(s) == 40 and run(s)
    assert s["dek"] == s["lockedCopy"]["dek"] == "Watch whether slower gold lending pulls down retail credit growth."
    assert s["copy"] == [BODY]


def test_a_clause_with_a_figure_or_a_limit_stays_and_a_refused_cut_is_undone(monkeypatch):
    monkeypatch.setattr(sb, "copy_limit", lambda s: 38)
    for dek in ("After a 12% gold price fall this month, watch whether slower gold lending pulls down retail credit growth.",
                "As estimates may still change, watch whether slower gold lending pulls down retail credit growth here."):
        s = slide(dek)
        assert not run(s) and s["dek"] == dek and s["copy"] == [BODY]
    s = slide()
    assert not run(s, lambda s: [] if s["dek"] == DEK else ["the dek says less"]) and s["dek"] == DEK == s["lockedCopy"]["dek"]
