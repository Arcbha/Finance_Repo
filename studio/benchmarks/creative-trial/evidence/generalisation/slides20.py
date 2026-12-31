"""eighth set, frozen before the rules of revision 20: what was handed over, bound to who got it. (may the slide stand, slide, what the article says). ₹2,500 crore stands in every Urban Company line.
The Urban Company article is a saved one of this repository; the additions to it (after "+") and the Beta Yarn articles are written by hand. usage: slides20.py"""
from slides18 import DAY, URBAN, held, saved, slide
U = lambda line, dek="Its shares hit a record.": slide("Urban Company has new money", dek, line)  # noqa: E731
B = lambda line: slide("Beta Yarn sold a stake", "The deal is done.", line)  # noqa: E731
SWAP = DAY + "Beta Yarn issued new shares worth ₹90 crore. The fund received the shares and Beta Yarn received the money."
OLD = DAY + "The promoters of Beta Yarn sold shares worth ₹90 crore to a fund. The promoters received the money and the fund received the shares."
VAGUE = DAY + "Beta Yarn issued shares worth ₹90 crore for cash. A fund received what it was due."
CASES = [
    # the company gets the cash, the investors the shares: active and passive
    (True, U("Institutional investors received the ₹2,500 crore of shares."), URBAN),
    (True, U("Institutional investors received shares worth ₹2,500 crore."), URBAN),
    (True, U("The ₹2,500 crore of shares were received by institutional investors."), URBAN),
    (True, U("Shares worth ₹2,500 crore went to institutional investors."), URBAN),
    (True, U("It sold ₹2,500 crore of shares to institutional investors."), URBAN),
    (True, U("The company received ₹2,500 crore."), URBAN),
    (True, U("The ₹2,500 crore went to the company."), URBAN),
    (True, U("The ₹2,500 crore was received by the company."), URBAN),
    # the reverse
    (False, U("Institutional investors received ₹2,500 crore."), URBAN),
    (False, U("Institutional investors received the money, ₹2,500 crore."), URBAN),
    (False, U("The ₹2,500 crore was received by institutional investors."), URBAN),
    (False, U("The ₹2,500 crore went to institutional investors."), URBAN),
    (False, U("The company paid institutional investors ₹2,500 crore."), URBAN),
    (False, U("The company received shares worth ₹2,500 crore."), URBAN),
    (False, U("The ₹2,500 crore of shares went to the company."), URBAN),
    (False, U("The shares worth ₹2,500 crore were received by the company."), URBAN),
    # the article itself says who received what, in Codex's words
    (True, U("Institutional investors received the ₹2,500 crore of shares."), URBAN + "+The shares were received by institutional investors."),
    (False, U("Institutional investors received the money, ₹2,500 crore."), URBAN + "+The shares were received by institutional investors."),
    (False, U("The ₹2,500 crore went to institutional investors."), URBAN + "+Institutional investors received the shares in the ₹2,500 crore issue."),
    # both things in one sentence, and the owners who sell
    (True, B("The fund received shares worth ₹90 crore."), SWAP), (True, B("Beta Yarn received ₹90 crore."), SWAP),
    (False, B("The fund received the money, ₹90 crore."), SWAP), (False, B("The ₹90 crore went to the fund."), SWAP),
    (True, B("The ₹90 crore went to its promoters."), OLD), (False, B("The ₹90 crore went to the fund."), OLD), (False, B("Shares worth ₹90 crore went to its promoters."), OLD),
    # nobody can tell what the fund got
    (False, B("The fund received the money, ₹90 crore."), VAGUE), (False, B("The ₹90 crore went to the fund."), VAGUE),
]


def text(article):
    base, _, more = (article, "", "") if article.startswith("#") else article.partition("+")
    return f"# News\n{saved(base)}\n\n{more}" if more else article


if __name__ == "__main__":
    missed = false = 0
    for ok, s, article in CASES:
        got = held(s, text(article))
        missed += not ok and not got
        false += ok and bool(got)
        print("OK " if bool(got) != ok else "BAD", "held  " if got else "passes", s["copy"][0], "| article:", article.replace(DAY, ""), *([] if not got else ["| why: " + got[0]]))
    bad = sum(not ok for ok, _, _ in CASES)
    print(f"{bad - missed} of {bad} unsupported slides held, {missed} missed; {false} of {len(CASES) - bad} supported slides wrongly held")
