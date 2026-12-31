"""fifth set, frozen before the rules of revision 17: a source of money told in the sentence after the act, and an exact quarter beside a relative year. (may the line stand, line, what the article
says). Written by hand; Reliance and Alpha Mills are Codex's cases, Tata Power, IndiGo and Beta Yarn the unrelated ones. usage: pairs17.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "engine"))
import status_words as Z  # noqa: E402
R = "Reliance repaid ₹8,800 crore of debt."
IPO = "Reliance repaid ₹8,800 crore of debt with the Jio IPO money."
T = "Tata Power bought a ₹3,200 crore solar plant."
QIP = "Tata Power bought a ₹3,200 crore solar plant with its QIP money."
A = "Alpha Mills repaid ₹500 crore in {}."
SRC = {
    "bank, not IPO": f"{R} Funds came from a bank loan, not the Jio IPO.",
    "not IPO but bank": f"{R} Not the Jio IPO but a bank loan funded it.",
    "IPO never": f"{R} The Jio IPO never funded it.",
    "IPO for another act": f"{R} Funds came from the Jio IPO for a separate acquisition.",
    "IPO to buy": f"{R} The money came from the Jio IPO to buy a cable company.",
    "IPO paid for the purchase": f"{R} The Jio IPO funded the purchase of a cable company.",
    "IPO for another, one sentence": "Reliance repaid ₹8,800 crore of debt after money came from the Jio IPO for a separate acquisition.",
    "IPO, next sentence": f"{R} Funds came from the Jio IPO.",
    "IPO for the repayment": f"{R} Funds for the repayment came from the Jio IPO.",
    "IPO, not a loan": f"{R} The money came from the Jio IPO, not a bank loan.",
    "IPO funded the repayment": f"{R} The Jio IPO funded the repayment.",
}
YES = {"IPO, next sentence", "IPO for the repayment", "IPO, not a loan", "IPO funded the repayment"}
CASES = [(True, R, s) for s in SRC.values()] + [(k in YES, IPO, s) for k, s in SRC.items()] + [
    (False, QIP, f"{T} The cash came from bank loans, not the QIP."), (False, QIP, f"{T} The cash came from the QIP for a separate wind project."), (True, QIP, f"{T} The cash came from the QIP."),
    *[(ok, A.format(q), f"Alpha Mills repaid ₹500 crore in Q1 {when}.") for when in ("this financial year", "of the current financial year") for ok, q in
      ((True, "Q1"), (True, "Q1 FY27"), (True, "FY27"), (False, "Q2"), (False, "Q2 FY27"), (False, "Q1 FY26"), (False, "FY25"))],
    (False, "IndiGo raised ₹900 crore in Q3 FY27.", "IndiGo raised ₹900 crore in the second quarter this fiscal year."), (True, "IndiGo raised ₹900 crore in Q2 FY27.", "IndiGo raised ₹900 crore in the second quarter this fiscal year."),
    (True, "Companies raised ₹1.93 lakh crore in 2026.", "Companies raised ₹1.93 lakh crore this calendar year, nearly 10% higher than the ₹1.76 lakh crore in 2025."),
    (False, "Companies raised ₹1.93 lakh crore in 2025.", "Companies raised ₹1.93 lakh crore this calendar year, nearly 10% higher than the ₹1.76 lakh crore in 2025."),
    (False, "Beta Yarn repaid ₹70 crore in Q1 FY27.", "Beta Yarn repaid ₹70 crore in Q1 last financial year."), (True, "Beta Yarn repaid ₹70 crore in Q1 FY26.", "Beta Yarn repaid ₹70 crore in Q1 last financial year."),
]


def held(line, article):
    return [w for _, w in Z.faults({"slides": [{"type": "cover", "title": "x"}, {"heading": "H", "dek": line}]}, [f"# News\n2026-12-01T18:38:54+05:30\n\n{article}"])]


if __name__ == "__main__":
    missed = false = 0
    for ok, line, article in CASES:
        got = held(line, article)
        missed += not ok and not got
        false += ok and bool(got)
        print("OK " if bool(got) != ok else "BAD", "held  " if got else "passes", line, "| article:", article, *([] if not got else ["| " + got[0].split("”: ")[-1]]))
    bad = sum(not ok for ok, _, _ in CASES)
    print(f"{bad - missed} of {bad} unsupported lines held, {missed} missed; {false} of {len(CASES) - bad} supported lines wrongly held")
