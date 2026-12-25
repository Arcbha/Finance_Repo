"""E-293: a cover that prints one figure twice is put right or stopped before its pictures are bought."""
import cover_build
import dry_run


def option(claim, dek):
    return {"id": "a", "label": {"text": "24 December · Open"}, "claim": {"lines": claim}, "dek": {"lines": dek}}


def test_the_target_is_named_and_its_figure_told_once():
    o = option(["US inflation dips", "to 3.8%, *still*", "far above 2%"], ["The US central bank wants 2%. Indian", "investors still have US rates to watch."])
    assert any("appears in both" in x for x in cover_build.cover_words(o))
    assert cover_build.target_once({"options": [o]}) == ["a"]
    assert o["claim"]["lines"] == ["US inflation dips", "to 3.8%, *still*", "far above target"]
    assert not any("appears in both" in x for x in cover_build.cover_words(o))


def test_another_figure_is_left_alone_and_a_repeat_is_named():
    o = option(["Wipro slides", "below 2%"], ["The US central bank wants 2.5%. Investors", "watch the next call."])
    assert cover_build.target_once({"options": [o]}) == []
    o = option(["AMD sinks 8%"], ["The stock fell 8% on Tuesday after its results."])
    assert cover_build.target_once({"options": [o]}) == []
    assert any("appears in both" in x for x in cover_build.cover_words(o))


def test_the_dry_run_stops_on_words_no_picture_changes():
    assert dry_run.WORDS.search("✗ cover option a · 2 % appears in both ‘far above 2%’ and ‘The US central bank wants 2%. Indian’")
    assert not dry_run.WORDS.search("✗ cover option a · local contrast below 3:1 on ‘far above’ — move the text off the artwork")
