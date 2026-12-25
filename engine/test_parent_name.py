"""E-297: a parent company is named by its own name beside the word for its split, and no figure crosses between the two"""
import carousel
import claims
import slide_build

METAL = ["Vedanta Aluminium Metal"]
FACT = "Vedanta Aluminium Metal shares are down 33% year-to-date in 2026, after listing on 15 June 2026 following Vedanta's demerger into four companies."


def refused(line):
    return carousel.short_names(METAL, [(3, line)], "")


def filled(line):
    spec = {"practical": {"companies": METAL}, "slides": [{}, {"copy": [line]}, {}]}
    slide_build.whole_names(spec)
    return spec["slides"][1]["copy"][0]


def test_the_parent_keeps_its_name():
    for line in ("The demerger split Vedanta into four companies, and this one began trading that day.", "Vedanta Limited split into four companies.",
                 "It listed on 15 June 2026 after its parent, Vedanta, was broken into four.", "Vedanta's demerger took a year.",
                 "In June, investors in Vedanta received shares of four companies after the split."):
        assert not refused(line) and filled(line) == line, line


def test_the_short_name_is_still_refused():
    for line in ("Vedanta shares fell in December.", "Vedanta holders wait for the board.", "The demerger is over. Vedanta now waits for index funds.",
                 "After the split, Vedanta fell 4%.", "Vedanta closed at ₹349.80 after the demerger."):
        assert refused(line) and "Vedanta Aluminium" in filled(line), line


def test_no_figure_crosses_between_the_two():
    for line in ("Vedanta is down 33% since its demerger.", "The demerger left Vedanta down 33%."):
        assert refused(line) and claims.owner(line, [FACT], [FACT]), line
    assert not claims.owner("Vedanta Aluminium Metal is down 33% since listing.", [FACT], [FACT])
