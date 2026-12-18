from decimal import Decimal
from typing import Optional
from uuid import UUID

from intake.models import (
    DAILY_BUDGET_CAP_USD,
    DailyApiReservation,
    DailyApiSpend,
    validate_usd_amount,
)


ZERO_USD = Decimal("0.000000")

def get_daily_spend() -> Decimal:
    """
    Return today's committed API spending.
    Includes actual spend and outstanding reservations.
    """

    record = DailyApiSpend.get_today_record()

    return (
        record.total_spend_usd
        + record.reserved_usd
    )


def get_remaining_budget() -> Decimal:
    """Return the remaining available daily budget."""

    record = DailyApiSpend.get_today_record()

    return record.budget_remaining_usd


def is_daily_budget_exhausted() -> bool:
    """Check whether today's operational budget is exhausted."""

    return get_daily_spend() >= DAILY_BUDGET_CAP_USD


def can_afford_request(
    estimated_cost_usd: Decimal,
) -> bool:
    """
    Informational affordability check.

    Use reserve_budget() before making an LLM request.
    """

    estimated_cost_usd = validate_usd_amount(
        estimated_cost_usd,
        allow_zero=True,
    )

    return (
        estimated_cost_usd <= get_remaining_budget()
    )

def reserve_budget(
    estimated_cost_usd: Decimal,
    timeout_minutes: int = 10,
) -> Optional[DailyApiReservation]:
    """
    Expire stale reservations and reserve estimated API cost.

    Returns:
        DailyApiReservation if successful.
        None if the budget cannot accommodate the request.
    """

    estimated_cost_usd = validate_usd_amount(
        estimated_cost_usd
    )

    DailyApiSpend.expire_old_reservations()

    return DailyApiSpend.reserve_budget(
        amount_usd=estimated_cost_usd,
        timeout_minutes=timeout_minutes,
    )


def start_reservation(
    reservation_id: UUID,
    execution_timeout_minutes: int = 10,
) -> DailyApiReservation:
    """Mark a reservation as started before calling the LLM."""

    return DailyApiReservation.mark_started(
        reservation_id=reservation_id,
        execution_timeout_minutes=execution_timeout_minutes,
    )


def complete_reservation(
    reservation_id: UUID,
    actual_cost_usd: Decimal,
) -> DailyApiReservation:
    """Record actual provider spending."""

    actual_cost_usd = validate_usd_amount(
        actual_cost_usd,
        allow_zero=True,
    )

    return DailyApiReservation.complete(
        reservation_id=reservation_id,
        actual_cost_usd=actual_cost_usd,
    )


def release_reservation(
    reservation_id: UUID,
    execution_stopped: bool = False,
) -> DailyApiReservation:
    """Release an unused reservation safely."""

    return DailyApiReservation.release(
        reservation_id=reservation_id,
        execution_stopped=execution_stopped,
    )


def expire_old_reservations(
    batch_size: int = 500,
) -> int:
    """Expire old reservations that never started execution."""

    return DailyApiSpend.expire_old_reservations(
        batch_size=batch_size,
    )


def get_budget_snapshot() -> dict[str, Decimal | int | bool]:
    """Return today's budget information for monitoring."""

    record = DailyApiSpend.get_today_record()

    committed = (
        record.total_spend_usd
        + record.reserved_usd
    )

    return {
        "daily_cap_usd": DAILY_BUDGET_CAP_USD,
        "total_spend_usd": record.total_spend_usd,
        "reserved_usd": record.reserved_usd,
        "committed_usd": committed,
        "remaining_budget_usd": record.budget_remaining_usd,
        "request_count": record.request_count,
        "is_budget_exhausted": (
            committed >= DAILY_BUDGET_CAP_USD
        ),
    }
