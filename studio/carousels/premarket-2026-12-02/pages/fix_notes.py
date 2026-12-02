n = 'studio/carousels/premarket-2026-12-02/notes.md'
s = open(n).read()
a = s.index("## Lens")
b = s.index("## Editor override")
new = """## Lens
A plain pre-market roundup (editor 2026-12-02): the five things to know before 9:15. Buffett's death is one respectful, factual item; no link to any market move, no tribute framing, no call.

## Stake / last line
Stake: a record foreign inflow and a strong GDP print meet the RBI's rate decision on Friday.
Last line: Everything that matters before the open.

## Structure
HOOK: Pre-market news: all you need to know.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (data): Four numbers before the open. $16bn+, ₹92.50, −0.98%, 7.9%.
BODY 1 — insight: Wall Street closed higher, and the day's one sad item is Buffett's death, kept apart from the numbers.
REHOOK 1: The RBI decides on Friday.
BODY 2 — insight: The RBI wants oil firms to buy dollars in the market, which presses on the rupee.
BODY 3 — insight: Two stock stories for the open, one confirmed and one only reported.
CLOSING: The week, step by step.
CTA: Follow The Rupee Magazine for tomorrow's pre-market news.

"""
open(n, 'w').write(s[:a] + new + s[b:])
