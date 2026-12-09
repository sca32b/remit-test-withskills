"""Validate that proposed invoice allocations balance to a received payment.

Amounts are integer cents (USD). Passing (``BALANCED``) establishes only that
the amounts balance; it says nothing about whether the allocations are
otherwise correct.
"""
from dataclasses import dataclass
from typing import Iterable, Optional

BALANCED = "BALANCED"
REVIEW_REQUIRED = "REVIEW_REQUIRED"


@dataclass(frozen=True)
class AllocationDecision:
    status: str
    expected_total: int  # payment received, in cents
    actual_total: int  # sum of allocations, in cents
    difference: int  # expected - actual; positive means under-allocated
    reason: Optional[str]


def _usd(cents: int) -> str:
    return "${:,}.{:02d}".format(cents // 100, cents % 100)


def validate_allocations(
    payment_cents: int, allocations: Iterable[int]
) -> AllocationDecision:
    actual = sum(allocations)
    difference = payment_cents - actual
    reason = None
    status = BALANCED
    if difference:
        status = REVIEW_REQUIRED
        direction = "less" if difference > 0 else "more"
        reason = "allocations total {}, {} {} than the received {}".format(
            _usd(actual), _usd(abs(difference)), direction, _usd(payment_cents)
        )
    return AllocationDecision(status, payment_cents, actual, difference, reason)
