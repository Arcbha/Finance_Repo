"""poster.old_words: a cover whose words were edited after poster.png was made is drawn again before its loop (E-586)"""
import json

import poster


def test_a_line_the_page_no_longer_has(tmp_path):
    page = '<div data-t="headline">growth <em>falls</em></div><div data-t="copy">Sebi&#8217;s &amp; RBI&rsquo;s view</div>'
    assert poster.old_words(tmp_path, page) == ""                       # never drawn
    drawn = [{"text": "growth falls"}, {"text": "Sebi’s & RBI’s view"}]
    (tmp_path / "measure.json").write_text(json.dumps({"texts": drawn}))
    assert poster.old_words(tmp_path, page) == ""
    assert poster.old_words(tmp_path, page.replace("falls", "slows")) == "growth falls"
    # the same words in other lines: "Gold loan / growth falls" became "Gold loan growth / falls from 101%"
    (tmp_path / "measure.json").write_text(json.dumps({"texts": [{"text": "Gold loan"}, {"text": "growth falls"}]}))
    page = '<div data-t="headline" style="x">Gold loan growth</div><div data-t="headline"><em>falls</em> from 101%</div>'
    assert poster.old_words(tmp_path, page) == "Gold loan"
