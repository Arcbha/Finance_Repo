"""sixth set, frozen before the rules of revision 18: whole slides, headline and second line included. (may the slide stand, slide, what the article says). Who got the money, and a finished act beside a
headline that still expects it. Every line and the articles in capitals are written by hand; urban, coal and saved() are saved articles of this repository. usage: slides18.py"""
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "engine"))
import deal_words  # noqa: E402,F401
import fact_pack  # noqa: E402
import status_words as Z  # noqa: E402


def saved(where):
    return fact_pack.unglued(re.sub(r"<!--.*?-->", "", (ROOT / "news/inbox" / where / "article.md").read_text(), flags=re.S))


def slide(heading, dek="", *copy, rows=None):
    return {"heading": heading, "dek": dek, **({"rows": rows} if rows else {"copy": list(copy)})}


DAY = "# News\n2026-12-01T18:38:54+05:30\n\n"
REPAID = "Alpha Mills makes cloth in Surat. Alpha Mills repaid ₹500 crore in Q1 this financial year."
A = lambda *copy: slide("Alpha Mills owes less now", "It repaid ₹500 crore in Q1 FY27.", *copy)  # noqa: E731
JIO = "Reliance is expected to clear its ₹8,800 crore debt by using the net proceeds of the Jio Platforms IPO in the third quarter of the current financial year."
PAID = "Reliance cleared the ₹8,800 crore of debt on 5 October."
TATA = "Tata Power bought a ₹3,200 crore solar plant in the second quarter this fiscal year. The plant is in Rajasthan."
BANKS, URBAN = "The money went to its banks.", "urban-company-jump-8-record"
CASES = [
    # who got it: nobody named, somebody named, a paraphrase, another company's banks
    (True, A("Alpha Mills makes cloth in Surat."), DAY + REPAID),
    (False, A(BANKS), DAY + REPAID),
    (True, A(BANKS), DAY + REPAID + " The money went to its banks."),
    (False, A(BANKS), DAY + REPAID + " Its bankers have confirmed the payment."),          # labelled True until revision 19: who confirms a payment need not have got it (Codex)
    (True, A("Its lenders got the money."), DAY + REPAID.replace("₹500 crore", "₹500 crore of loans")),
    (False, A(BANKS), DAY + REPAID.replace("₹500 crore", "₹500 crore of loans")),
    (False, A(BANKS), DAY + REPAID + " The payment went to creditors, whom it did not name."),
    (True, A("The money went to its creditors."), DAY + REPAID + " The payment went to creditors, whom it did not name."),
    (False, A(BANKS), DAY + REPAID + " Banks lent ₹900 crore to Beta Yarn in the same quarter."),
    (False, A("The money went to its shareholders."), DAY + REPAID),
    (False, A("It paid its suppliers first."), DAY + REPAID),
    (False, A("Suppliers were paid first."), DAY + REPAID),
    (False, A("The money went to State Bank of India."), DAY + REPAID),
    (True, A("The money went to State Bank of India."), DAY + REPAID + " State Bank of India received the payment."),
    (False, slide("Alpha Mills pays back its banks", "It repaid ₹500 crore in Q1 FY27.", "Alpha Mills makes cloth in Surat."), DAY + REPAID),
    (False, slide("Alpha Mills owes less now", "Who got what", rows=[{"name": "Paid to its banks", "value": "₹500 crore"}]), DAY + REPAID),
    # an unrelated saved story
    (True, slide("Urban Company has new money", "It raised ₹2,500 crore through a QIP.", "The shares went to institutional investors."), URBAN),
    (False, slide("Urban Company has new money", "It raised ₹2,500 crore through a QIP.", "The shares went to its founders."), URBAN),
    (False, slide("Urban Company has new money", "It raised ₹2,500 crore through a QIP.", "The shares went to retail investors."), URBAN),
    # a finished act beside a headline that still expects it
    (False, slide("Reliance may clear its debt with Jio money", "It is expected in the third quarter.", "Reliance cleared ₹8,800 crore of debt."), DAY + JIO + " " + PAID),
    (False, slide("Reliance may clear its debt with Jio money", "It is expected in the third quarter.", "The company is based in Mumbai."), DAY + JIO + " " + PAID + " The company is based in Mumbai."),
    (True, slide("Reliance has cleared its debt", "It did so on 5 October.", "Reliance cleared ₹8,800 crore of debt."), DAY + JIO + " " + PAID),
    (True, slide("Reliance may clear its debt with Jio money", "It is expected in the third quarter.", "Its debt is ₹8,800 crore."), DAY + JIO),
    (True, slide("Reliance may clear more debt", "It cleared ₹8,800 crore of debt on 5 October.", "The company is based in Mumbai."), DAY + PAID + " It may clear more debt next year. The company is based in Mumbai."),
    (True, slide("Reliance may clear its debt with Jio money", "It is expected in the third quarter.", "Reliance repaid ₹2,000 crore of debt in 2024."), DAY + JIO + " Reliance repaid ₹2,000 crore of debt in 2024."),
    (False, slide("Tata Power may buy a solar plant", "The plant is in Rajasthan.", "Tata Power bought a ₹3,200 crore solar plant in Q2 FY27."), DAY + TATA),
    (True, slide("Tata Power has a new solar plant", "The plant is in Rajasthan.", "Tata Power bought a ₹3,200 crore solar plant in Q2 FY27."), DAY + TATA),
    (True, slide("Tata Power may buy a wind farm", "It has a new solar plant.", "Tata Power bought a ₹3,200 crore solar plant in Q2 FY27."), DAY + TATA + " Tata Power plans to buy a wind farm."),
]


def held(s, article):
    src = article if article.startswith("#") else saved(article)
    return [w for _, w in Z.faults({"slides": [{"type": "cover", "title": "x"}, s]}, [src])]


if __name__ == "__main__":
    missed = false = 0
    for ok, s, article in CASES:
        got = held(s, article)
        missed += not ok and not got
        false += ok and bool(got)
        print("OK " if bool(got) != ok else "BAD", "held  " if got else "passes", " / ".join([s["heading"], s["dek"], *s.get("copy", []), *(f"{r['name']} {r['value']}" for r in s.get("rows", []))]), "| article:", article.replace(DAY, ""),
              *([] if not got else ["| why: " + got[0]]))
    bad = sum(not ok for ok, _, _ in CASES)
    print(f"{bad - missed} of {bad} unsupported slides held, {missed} missed; {false} of {len(CASES) - bad} supported slides wrongly held")
