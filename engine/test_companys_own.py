"""Revenue and profit are the company's: no line says its shareholders got them (E-436)."""
import claims


def dek(text):
    s = {"dek": text, "lockedCopy": {"dek": text}}
    return bool(claims.companys_own(s)), s["dek"], s["lockedCopy"]["dek"]


def test_the_companys_revenue_is_not_paid_to_its_owners():
    new = "The company reported ₹4,889 crore in revenue, up 24.9% from a year earlier."
    assert dek("Its shareholders got ₹4,889 crore in reported revenue, up 24.9% from a year earlier.") == (True, new, new)
    assert dek("Sales grew. Investors earned ₹201 crore in net profit.")[1] == "Sales grew. The company reported ₹201 crore in net profit."


def test_what_owners_really_get_stays():
    for x in ("Its shareholders got ₹5 a share in dividends.", "Shareholders received ₹965 crore in the buyback.", "Selling shareholders get the sale money.",
              "The owners got ₹2,051 crore for their shares.", "Investors made ₹40 a share in profit."):
        assert dek(x) == (False, x, x)


def test_a_turn_from_loss_to_profit_is_the_companys():
    assert dek("Its shareholders went from a net loss to a net profit. Sales rose too.")[1] == "The company went from a net loss to a net profit. Sales rose too."
    for x in ("Its shareholders went from 40% to 26% of the company.", "The company went from a loss to a profit."):
        assert dek(x) == (False, x, x)
