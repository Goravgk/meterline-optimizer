from decimal import Decimal
from uuid import UUID
from intake.models import DailyApiReservation

from intake.services.budget import (
    reserve_budget,
    start_reservation,
    complete_reservation,
    release_reservation,
)

MAX_INTAKE_RESERVATION_USD = Decimal("0.010000")

def reserve_intake_budget() -> DailyApiReservation | None:
    """Reserve estimated budget before an intake LLM request."""

    return reserve_budget(
        estimated_cost_usd=MAX_INTAKE_RESERVATION_USD,
    )


def start_intake_execution(
    reservation: DailyApiReservation,
) -> DailyApiReservation:
    """Mark intake execution as started."""

    return start_reservation(
        reservation_id=reservation.id,
        execution_timeout_minutes=10,
    )


def complete_intake_execution(
    reservation: DailyApiReservation,
    actual_cost_usd: Decimal,
) -> DailyApiReservation:
    """Record actual intake provider spending."""

    return complete_reservation(
        reservation_id=reservation.id,
        actual_cost_usd=actual_cost_usd,
    )


def release_intake_reservation(
    reservation: DailyApiReservation,
    execution_stopped: bool = False,
) -> DailyApiReservation:
    """Release an intake reservation safely."""

    return release_reservation(
        reservation_id=reservation.id,
        execution_stopped=execution_stopped,
    )
