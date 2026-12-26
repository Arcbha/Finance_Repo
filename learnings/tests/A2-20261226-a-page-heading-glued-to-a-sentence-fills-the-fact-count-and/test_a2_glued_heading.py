"""A page's heading run into the next sentence is no fact (saved text of midday-2026-12-26-v3)."""
import fact_pack


def test_a_heading_glued_after_a_percentage_is_seen():
    assert fact_pack.GLUED.search("MCX gold price down nearly 30%Notably, Gold has witnessed significant volatility in 2026.")


def test_a_plain_sentence_stands():
    assert not fact_pack.GLUED.search("RVNL's share price has declined by 2.34% over two weeks and 46.89% over one year.")
    assert not fact_pack.GLUED.search("PhonePe’s share rose to 18.45% From April.")
