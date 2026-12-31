"""seventh set, frozen before the rules of revision 19: who confirmed, arranged or processed a payment against who got it. (may the slide stand, slide, what the article says). The Alpha Mills articles
are written by hand; the last ones are saved articles of this repository. usage: slides19.py"""
from slides18 import BANKS, DAY, REPAID, URBAN, A, held, slide
BOND, LEND = "The money went to its bondholders.", "The money went to its lenders."
COAL = "govt-eyes-1-5-trn"
a = lambda ok, line, more: (ok, A(line), DAY + REPAID + (" " + more if more else ""))  # noqa: E731
CASES = [
    # confirmed, processed, arranged, advised, told: nobody of these got it
    a(False, BANKS, "Its bankers have confirmed the payment."),
    a(False, BANKS, "Its bankers confirmed the payment to bondholders."),
    a(True, BOND, "Its bankers confirmed the payment to bondholders."),
    a(False, BANKS, "The payment was processed by its banks."),
    a(False, BANKS, "The payment was made through its banks."),
    a(False, BANKS, "Banks processed the payment to bondholders."),
    a(False, BANKS, "Its banks received confirmation of the payment."),
    a(False, BANKS, "Bankers said bondholders received the money."),
    a(True, BOND, "Bankers said bondholders received the money."),
    a(False, BANKS, "The payment did not go to its banks."),
    a(False, BANKS, "The money will go to its banks next year."),
    a(False, BANKS, "It also paid a separate fee of ₹2 crore to its banks."),
    a(False, BANKS, "Its banks advised it on the repayment."),
    a(False, "Its banks were paid in full.", "Its bankers have confirmed the payment."),
    a(False, "Alpha Mills repaid its banks.", "Its bankers have confirmed the payment."),
    a(False, "The money went to State Bank of India.", "State Bank of India confirmed the payment."),
    # explicit receipt, in other words
    a(True, BANKS, "The payment went to its bankers."),
    a(True, BANKS, "Its banks received the money."),
    a(True, BANKS, "The money was received by its banks."),
    a(True, BANKS, "Its bankers have been paid in full."),
    a(True, BANKS, "The company transferred the amount to its banks."),
    a(True, LEND, "The payment went to its bankers."),
    a(True, "The money went to State Bank of India.", "The payment was made to State Bank of India."),
    (True, A(BANKS), DAY + REPAID.replace("repaid ₹500 crore", "repaid ₹500 crore of bank loans")),
    (True, A(BANKS), DAY + REPAID.replace("repaid ₹500 crore", "repaid its bankers ₹500 crore")),
    (True, A(LEND), DAY + REPAID.replace("repaid ₹500 crore", "repaid ₹500 crore of loans")),
    # saved stories
    (True, slide("Urban Company has new money", "It raised ₹2,500 crore through a QIP.", "The new shares went to large institutional investors."), URBAN),
    (False, slide("Urban Company has new money", "It raised ₹2,500 crore through a QIP.", "The money went to institutional investors."), URBAN),
    (False, slide("Urban Company has new money", "It raised ₹2,500 crore through a QIP.", "The new shares went to its employees."), URBAN),
    (False, slide("Oil companies paid the Centre", "It received ₹78,438 crore in dividends in FY26.", "The dividends went to state governments."), COAL),
]

if __name__ == "__main__":
    missed = false = 0
    for ok, s, article in CASES:
        got = held(s, article)
        missed += not ok and not got
        false += ok and bool(got)
        print("OK " if bool(got) != ok else "BAD", "held  " if got else "passes", " / ".join([s["heading"], s["dek"], *s["copy"]]), "| article:", article.replace(DAY, ""), *([] if not got else ["| why: " + got[0]]))
    bad = sum(not ok for ok, _, _ in CASES)
    print(f"{bad - missed} of {bad} unsupported slides held, {missed} missed; {false} of {len(CASES) - bad} supported slides wrongly held")
