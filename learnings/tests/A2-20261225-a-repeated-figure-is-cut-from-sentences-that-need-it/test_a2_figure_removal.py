"""Account 2: a repeated figure is cut only where the sentence stands without it. Copy into engine/ to run."""
import slide_build as sb


def cut(heading, dek, line):
    s = {"heading": heading, "dek": dek, "block": "para", "copy": [line]}
    sb.heading_echo(s)
    return s["copy"][0]


def test_a_sentence_that_needs_its_figure_keeps_it():
    # saved input: midday-2026-12-19-v2, slide 5, build-20261225-205335
    v = "Nearly 20 lakh small investors together held 11.3% of Vedanta Aluminium Metal."
    assert cut("Small investors held 11.3% of Vedanta Aluminium Metal",
               "Nearly 20 lakh small retail shareholders shared that stake at the end of September.", v) == v
    # synthetic
    for h, x in (("Banks bid for the ₹1 lakh crore", "The RBI will inject ₹1 lakh crore into the banking system."),
                 ("Tax take rises to ₹1.9 lakh crore", "The government collected ₹1.9 lakh crore in GST during November alone."),
                 ("Sale raises $1.5 billion", "The parent takes $1.5 billion from the sale of its shares.")):
        assert cut(h, "", x) == x


def test_lakh_crore_leaves_as_one_unit():
    assert cut("Banks need ₹3.06 lakh crore", "", "Banks were short of ₹3.06 lakh crore on Thursday as taxes were paid.") == "Banks were short on Thursday as taxes were paid."
    assert cut("Market cap hits ₹6.68 lakh crore", "", "NSE's market value has climbed to ₹6.68 lakh crore this week alone.") == "NSE's market value has climbed this week alone."
