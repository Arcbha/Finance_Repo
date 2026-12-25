"""Account 2: a regulator's decision keeps its verb. All inputs here are synthetic. Copy into engine/ to run."""
import copy
import claims

ART = "# X\n2026-12-20T10:00:00+05:30\n\nSEBI approved the ₹720 crore IPO of Baanganga Gold on Thursday. CCI cleared the merger."


def settled(line, art=ART):
    s = {"block": "para", "copy": [line], "fact": ""}
    refused = bool(claims.stronger(copy.deepcopy(s), [art]))
    claims.settle(s, [art], "")
    return refused, s["copy"][0]


def test_the_article_names_the_regulator():
    for x in ("The regulator approved the ₹720 crore IPO.", "The market regulator has approved the IPO, so shares can be sold."):
        assert settled(x) == (False, x)


def test_an_approval_the_article_never_gives_is_refused_and_never_reworded_to_saw():
    x = "The market regulator has approved the merger."
    refused, now = settled(x, "# X\n2026-12-20T10:00:00+05:30\n\nThe two banks want to merge.")
    assert refused and "saw" not in now
