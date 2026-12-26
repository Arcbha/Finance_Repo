"""A cover refused for contrast is photographed once more: a tile not drawn yet passes the second time, a real fault does not."""
import asyncio
import json
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

pytest.importorskip("playwright")
import editorial
import poster

PAGE = """<!doctype html><body style="margin:0"><main style="width:400px;height:500px;background:#9DBDE0">
<div data-t="copy" style="position:absolute;left:40px;top:300px;font:500 44px Arial;color:{ink}">did not slip</div></main></body>"""


@pytest.fixture
def cover(tmp_path, monkeypatch):
    monkeypatch.setattr(poster, "ROOT", tmp_path)
    monkeypatch.setattr(poster, "serve", lambda: _serve(tmp_path))
    d = tmp_path / "studio/posters/x-cover"
    d.mkdir(parents=True)
    return d


def _serve(root):
    import functools, http.server, threading
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


def look(d, ink, monkeypatch, undrawn):
    (d / "c.html").write_text(PAGE.format(ink=ink))
    real, seen = editorial.inspect_cover, []

    async def first_tile_missing(page, m, final, scale):
        seen.append(1)
        if undrawn and len(seen) == 1:
            im = Image.open(final).convert("RGB")
            ImageDraw.Draw(im).rectangle((160, 290, 400, 360), fill="#9DBDE0")
            im.save(final)
        return await real(page, m, final, scale)
    monkeypatch.setattr(editorial, "inspect_cover", first_tile_missing)
    m = asyncio.run(poster.shoot(d, {"size": [400, 500], "scale": 1, "html": "c.html", "for": "carousel-cover"}, d / "c.png"))
    return m["readerIssues"], len(seen)


def test_an_undrawn_tile_passes_the_second_time(cover, monkeypatch):
    assert look(cover, "#14203A", monkeypatch, True) == ([], 2)


def test_a_clean_cover_is_looked_at_once(cover, monkeypatch):
    assert look(cover, "#14203A", monkeypatch, False) == ([], 1)


def test_a_real_fault_is_still_refused(cover, monkeypatch):
    issues, n = look(cover, "#8FB0D6", monkeypatch, False)
    assert n == 2 and any("contrast below" in i for i in issues)
