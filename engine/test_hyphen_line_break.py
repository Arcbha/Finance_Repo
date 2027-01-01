"""a name or a measure with a hyphen beside its figure stays on one line (E-619)"""
import re
from pathlib import Path

import assets
import compose

KEPT = '<span style="white-space:nowrap">{}</span>'


def test_a_hyphen_beside_a_figure_is_held():
    for word in ("Funds-2", "52-week", "0.25-point", "FY2028-29", "965-crore"):
        assert compose.mk(f"The {word} line.") == f"The {KEPT.format(word)} line."
    assert compose.mk("A *52-week* high") == f"A <b>{KEPT.format('52-week')}</b> high"


def test_other_words_and_marks_are_left_alone():
    for text in ("one-off charge", "Nifty 50 - flat", "India-EU deal", "Rs 2,000 to 3,000", "S&amp;P"):
        assert "nowrap" not in compose.mk(text)
    assert compose.mk("Bank's 10%") == "Bank&#x27;s 10%"


def test_the_line_that_bought_a_second_look_no_longer_breaks():
    """evening-2026-12-27-v3 slide 4 printed "Abakkus Growth Funds-" over "2 holds nearly 1.98%"; the reader asked, and a paid recheck followed"""
    from playwright.sync_api import sync_playwright
    css = (Path(compose.__file__).parent / "runtime/grammar.css").read_text()
    words = "Abakkus Growth Funds-2 holds nearly 1.98%"
    lines = """e => { const r = document.createRange(), w = document.createTreeWalker(e, 4), out = []; let n, y = null
      while (n = w.nextNode()) for (let i = 0; i < n.length; i++) { r.setStart(n, i); r.setEnd(n, i + 1); const t = r.getBoundingClientRect().bottom
        if (y === null || t > y + 9) { out.push(""); y = t } out[out.length - 1] += n.data[i] } return out.map(x => x.trim()) }"""
    with sync_playwright() as p:
        b = assets.launch(p)
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        broke = 0
        for wide in range(420, 940, 20):
            pg.set_content(f'<style>{css}</style><h1 id="old" style="width:{wide}px;font-size:84px">{words}</h1><h1 id="new" style="width:{wide}px;font-size:84px">{compose.mk(words)}</h1>')
            broke += any(x.endswith("-") for x in pg.eval_on_selector("#old", lines))
            new = pg.eval_on_selector("#new", lines)
            assert not any(x.endswith("-") for x in new) and re.sub(r"\s+", " ", " ".join(new)) == words
        b.close()
    assert broke                                               # the old page did break there
