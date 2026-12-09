from remit.allocation_validator import validate_allocations


def test_under_allocation_requires_review_with_explanation():
    # $10,000.00 received; $6,000.00 + $3,900.00 allocated -> $100.00 unallocated
    decision = validate_allocations(1_000_000, [600_000, 390_000])

    assert decision.status == "REVIEW_REQUIRED"
    assert decision.expected_total == 1_000_000
    assert decision.actual_total == 990_000
    assert decision.difference == 10_000
    assert decision.reason == (
        "allocations total $9,900.00, $100.00 less than the received $10,000.00"
    )


def test_over_allocation_requires_review_with_explanation():
    decision = validate_allocations(1_000_000, [600_000, 410_050])

    assert decision.status == "REVIEW_REQUIRED"
    assert decision.expected_total == 1_000_000
    assert decision.actual_total == 1_010_050
    assert decision.difference == -10_050
    assert decision.reason == (
        "allocations total $10,100.50, $100.50 more than the received $10,000.00"
    )


def test_exact_allocation_is_balanced_without_reason():
    decision = validate_allocations(1_000_000, [600_000, 400_000])

    assert decision.status == "BALANCED"
    assert decision.difference == 0
    assert decision.reason is None


def test_many_small_allocations_sum_exactly():
    # ten allocations of $0.10 against a $1.00 payment
    assert validate_allocations(100, [10] * 10).status == "BALANCED"


def test_decision_is_immutable():
    import dataclasses
    import pytest

    decision = validate_allocations(100, [100])
    with pytest.raises(dataclasses.FrozenInstanceError):
        decision.status = "REVIEW_REQUIRED"
