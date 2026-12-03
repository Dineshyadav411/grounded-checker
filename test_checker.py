"""
Three example cases, as asked for in the brief:
  1. supported     — the answer's claims are backed by the reference
  2. not supported — the answer invents something the policy never says
  3. in-between    — partly backed, partly a stretch / vague overlap
"""

from checker import check_answer

REFERENCE = """
Refunds are available within 30 days of purchase for unopened items.
Opened items can only be exchanged for store credit, not a cash refund.
Shipping fees are non-refundable under any circumstance.
Customers must provide the original receipt or order number to process a return.
Support is available Monday through Friday, 9am to 6pm.
"""


def test_supported_case():
    answer = (
        "You can get a refund within 30 days of purchase if the item is unopened. "
        "Please have your original receipt or order number ready."
    )
    results = check_answer(REFERENCE, answer)
    assert len(results) == 2
    assert all(r.verdict == "supported" for r in results), results


def test_unsupported_case():
    answer = (
        "You can get a full refund any time within 90 days, no receipt needed, "
        "and we'll also refund your shipping costs."
    )
    results = check_answer(REFERENCE, answer)
    # None of these generous claims match the reference closely enough to be "supported"
    assert all(r.verdict != "supported" for r in results), results


def test_in_between_case():
    answer = (
        "Refunds are available within 30 days of purchase. "
        "Our support team can usually help same-day if you reach out early in the morning."
    )
    results = check_answer(REFERENCE, answer)
    verdicts = {r.verdict for r in results}
    # First claim should be recognizably supported; the "same-day" claim is a
    # stretch not stated in the reference, so it should NOT be marked supported.
    assert "supported" in verdicts
    assert not all(r.verdict == "supported" for r in results)


def test_contradiction_is_flagged():
    # Reference explicitly says shipping fees are non-refundable.
    answer = "Shipping fees are always refundable, no exceptions."
    results = check_answer(REFERENCE, answer)
    assert any(r.verdict == "contradicted" for r in results), results


if __name__ == "__main__":
    test_supported_case()
    test_unsupported_case()
    test_in_between_case()
    test_contradiction_is_flagged()
    print("All tests passed.")
