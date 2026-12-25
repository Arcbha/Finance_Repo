"""The bracket code adds after "bonds" must fit the issuer the line names. Synthetic lines."""
import pytest
import edition


@pytest.mark.parametrize("line, wanted", [
    ("Overseas funds sold government bonds on Tuesday.", "loans to the government"),
    ("Buyers want sovereign bonds from India.", "loans to the government"),
    ("The company will issue corporate bonds in January.", "loans to companies"),
    ("Investors sold bonds on Tuesday.", "loans to a government or company"),
])
def test_the_bracket_names_the_right_borrower(line, wanted):
    slides = [{"type": "cover", "title": "Markets"}, {"type": "text", "title": "Markets", "copy": [line]}]
    edition.explain(slides)
    assert f"({wanted})" in slides[1]["copy"][0]
