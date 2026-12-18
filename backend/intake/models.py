from __future__ import annotations

import uuid
from datetime import UTC, timedelta
from datetime import date as date_type
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ObjectDoesNotExist
from django.db import models, transaction
from django.db.models import Q
from django.utils import timezone

DAILY_BUDGET_CAP_USD = Decimal("4.80")
ZERO_USD = Decimal("0.000000")
MAX_USD_VALUE = Decimal("999999.999999")

DEFAULT_RESERVATION_TIMEOUT_MINUTES = 10
DEFAULT_EXECUTION_TIMEOUT_MINUTES = 10

RESERVATION_BATCH_SIZE = 500


def get_utc_today() -> date_type:
    """Return the current UTC date."""
    return timezone.now().astimezone(UTC).date()


def validate_usd_amount(
    amount: object,
    allow_zero: bool = False,
) -> Decimal:
    """Validate USD amounts with six decimal places."""

    try:
        amount_decimal = Decimal(str(amount))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError("Invalid USD amount.") from exc

    if not amount_decimal.is_finite():
        raise ValueError("USD amount must be finite.")

    if amount_decimal < ZERO_USD:
        raise ValueError("USD amount cannot be negative.")

    if not allow_zero and amount_decimal == ZERO_USD:
        raise ValueError("USD amount must be positive.")

    exponent = amount_decimal.as_tuple().exponent
    if not isinstance(exponent, int) or exponent < -6:
        raise ValueError(
            "USD amount supports maximum 6 decimal places."
        )

    if amount_decimal > MAX_USD_VALUE:
        raise ValueError(
            "USD amount exceeds maximum supported value."
        )

    return amount_decimal

class DailyApiSpend(models.Model):

    date = models.DateField(unique=True, db_index=True)

    total_spend_usd = models.DecimalField(
        max_digits=12,
        decimal_places=6,
        default=ZERO_USD,
    )

    reserved_usd = models.DecimalField(
        max_digits=12,
        decimal_places=6,
        default=ZERO_USD,
    )

    request_count = models.PositiveIntegerField(default=0)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Daily API Spend"
        verbose_name_plural = "Daily API Spends"
        ordering = ["-date"]

        constraints = [
            models.CheckConstraint(
                condition=Q(total_spend_usd__gte=0),
                name="daily_api_spend_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(reserved_usd__gte=0),
                name="daily_api_reserved_nonnegative",
            ),
        ]

    def __str__(self) -> str:
        return (
            f"{self.date}: "
            f"${self.total_spend_usd:.4f} "
            f"({self.request_count} requests)"
        )

    @property
    def is_over_budget(self) -> bool:
        return (
            self.total_spend_usd + self.reserved_usd
            > DAILY_BUDGET_CAP_USD
        )

    @property
    def budget_remaining_usd(self) -> Decimal:
        return max(
            DAILY_BUDGET_CAP_USD
            - self.total_spend_usd
            - self.reserved_usd,
            ZERO_USD,
        )

    @property
    def budget_breach_usd(self) -> Decimal:
        return max(
            self.total_spend_usd
            + self.reserved_usd
            - DAILY_BUDGET_CAP_USD,
            ZERO_USD,
        )

    @classmethod
    def get_utc_today(cls) -> date_type:
        return get_utc_today()


    @classmethod
    def get_today_record(cls) -> DailyApiSpend:
        today = get_utc_today()

        record, _ = cls.objects.get_or_create(
            date=today
        )

        return record

    @classmethod
    def get_today_spend(cls) -> Decimal:
        return cls.get_today_record().total_spend_usd

    @classmethod
    def get_available_budget(cls) -> Decimal:
        return cls.get_today_record().budget_remaining_usd

    @classmethod
    def is_budget_exhausted(cls) -> bool:
        record = cls.get_today_record()

        return (
            record.total_spend_usd + record.reserved_usd
            >= DAILY_BUDGET_CAP_USD
        )

    @classmethod
    def is_budget_cap_reached(cls) -> bool:
        record = cls.get_today_record()
        return (
        record.total_spend_usd + record.reserved_usd
        >= DAILY_BUDGET_CAP_USD
    )

    @classmethod
    def reserve_budget(
        cls,
        amount_usd: Decimal,
        timeout_minutes: int = DEFAULT_RESERVATION_TIMEOUT_MINUTES,
    ) -> DailyApiReservation | None:

        amount_usd = validate_usd_amount(amount_usd)

        if timeout_minutes <= 0:
            raise ValueError(
                "Reservation timeout must be positive."
            )

        if amount_usd > DAILY_BUDGET_CAP_USD:
            return None

        today = get_utc_today()
        now = timezone.now()

        expires_at = now + timedelta(
            minutes=timeout_minutes
        )

        with transaction.atomic():

            cls.objects.get_or_create(date=today)

            daily_record = cls.objects.select_for_update().get(
                date=today
            )

            committed = (
                daily_record.total_spend_usd
                + daily_record.reserved_usd
            )

            if committed + amount_usd > DAILY_BUDGET_CAP_USD:
                return None

            reservation = DailyApiReservation.objects.create(
                daily_spend=daily_record,
                amount_usd=amount_usd,
                expires_at=expires_at,
                status=DailyApiReservation.Status.PENDING,
            )

            daily_record.reserved_usd += amount_usd

            daily_record.save(
                update_fields=[
                    "reserved_usd",
                    "updated_at",
                ]
            )

            return reservation

    @classmethod
    def record_spend(
        cls,
        cost_usd: Decimal,
    ) -> None:

        cost_usd = validate_usd_amount(
            cost_usd,
            allow_zero=True,
        )

        if cost_usd == ZERO_USD:
            return

        today = get_utc_today()

        with transaction.atomic():

            cls.objects.get_or_create(date=today)

            record = cls.objects.select_for_update().get(
                date=today
            )

            committed = (
                record.total_spend_usd
                + record.reserved_usd
            )

            if committed + cost_usd > DAILY_BUDGET_CAP_USD:
                raise ValueError(
                    "Daily API spending cap exceeded."
                )

            record.total_spend_usd += cost_usd
            record.request_count += 1

            record.save(
                update_fields=[
                    "total_spend_usd",
                    "request_count",
                    "updated_at",
                ]
            )

    @classmethod
    def expire_old_reservations(
        cls,
        batch_size: int = RESERVATION_BATCH_SIZE,
    ) -> int:

        if batch_size <= 0:
            raise ValueError(
                "Batch size must be positive."
            )

        now = timezone.now()

        expired_ids = list(
            DailyApiReservation.objects.filter(
                status=DailyApiReservation.Status.PENDING,
                started_at__isnull=True,
                expires_at__lte=now,
            )
            .order_by("expires_at")
            .values_list("id", flat=True)[:batch_size]
        )

        expired_count = 0

        for reservation_id in expired_ids:
            try:
                DailyApiReservation.expire(
                    reservation_id
                )

                expired_count += 1

            except (
                ValueError,
                ObjectDoesNotExist,
            ):
                continue

        return expired_count

class DailyApiReservation(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        COMPLETED = "completed", "Completed"
        RELEASED = "released", "Released"
        EXPIRED = "expired", "Expired"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    daily_spend = models.ForeignKey(
        DailyApiSpend,
        on_delete=models.PROTECT,
        related_name="reservations",
    )

    amount_usd = models.DecimalField(
        max_digits=12,
        decimal_places=6,
    )

    actual_cost_usd = models.DecimalField(
        max_digits=12,
        decimal_places=6,
        null=True,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )

    expires_at = models.DateTimeField(db_index=True)

    started_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Daily API Reservation"
        verbose_name_plural = "Daily API Reservations"
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["status", "expires_at"],
                name="reservation_expiry_idx",
            ),
        ]

        constraints = [
            models.CheckConstraint(
                condition=Q(amount_usd__gt=0),
                name="reservation_amount_positive",
            ),
            models.CheckConstraint(
                condition=(
                    Q(actual_cost_usd__isnull=True)
                    | Q(actual_cost_usd__gte=0)
                ),
                name="reservation_actual_cost_nonnegative",
            ),
        ]

    def __str__(self) -> str:
        return (
            f"{self.id} - "
            f"${self.amount_usd} - "
            f"{self.status}"
        )

    @classmethod
    def mark_started(
        cls,
        reservation_id: uuid.UUID,
        execution_timeout_minutes: int = DEFAULT_EXECUTION_TIMEOUT_MINUTES,
    ) -> DailyApiReservation:

        if execution_timeout_minutes <= 0:
            raise ValueError(
                "Execution timeout must be positive."
            )

        with transaction.atomic():

            reservation = cls.objects.select_for_update().get(
                id=reservation_id
            )

            if reservation.status != cls.Status.PENDING:
                raise ValueError(
                    "Reservation is no longer pending."
                )

            if reservation.started_at is not None:
                raise ValueError(
                    "Execution has already started."
                )

            now = timezone.now()

            if reservation.expires_at <= now:
                raise ValueError(
                    "Reservation has expired."
                )

            reservation.started_at = now

            reservation.expires_at = now + timedelta(
                minutes=execution_timeout_minutes
            )

            reservation.save(
                update_fields=[
                    "started_at",
                    "expires_at",
                ]
            )

            return reservation

    @classmethod
    def complete(
        cls,
        reservation_id: uuid.UUID,
        actual_cost_usd: Decimal,
    ) -> DailyApiReservation:

        actual_cost_usd = validate_usd_amount(
            actual_cost_usd,
            allow_zero=True,
        )

        with transaction.atomic():

            reservation = cls.objects.select_for_update().get(
                id=reservation_id
            )

            if reservation.status != cls.Status.PENDING:
                raise ValueError(
                    "Reservation is no longer pending."
                )

            if reservation.started_at is None:
                raise ValueError(
                    "Reservation must be started before completion."
                )

            daily_record = (
                DailyApiSpend.objects.select_for_update().get(
                    pk=reservation.daily_spend.pk
                )
            )

            if (
                daily_record.reserved_usd
                < reservation.amount_usd
            ):
                raise ValueError(
                    "Insufficient reserved budget."
                )

            daily_record.reserved_usd -= reservation.amount_usd

            daily_record.total_spend_usd += actual_cost_usd

            daily_record.request_count += 1

            daily_record.save(
                update_fields=[
                    "reserved_usd",
                    "total_spend_usd",
                    "request_count",
                    "updated_at",
                ]
            )

            reservation.status = cls.Status.COMPLETED
            reservation.actual_cost_usd = actual_cost_usd
            reservation.completed_at = timezone.now()

            reservation.save(
                update_fields=[
                    "status",
                    "actual_cost_usd",
                    "completed_at",
                ]
            )

            return reservation

    @classmethod
    def release(
        cls,
        reservation_id: uuid.UUID,
        execution_stopped: bool = False,
    ) -> DailyApiReservation:

        with transaction.atomic():

            reservation = cls.objects.select_for_update().get(
                id=reservation_id
            )

            if reservation.status != cls.Status.PENDING:
                raise ValueError(
                    "Reservation is no longer pending."
                )

            if (
                reservation.started_at is not None
                and not execution_stopped
            ):
                raise ValueError(
                    "API execution must be confirmed stopped "
                    "before releasing this reservation."
                )

            daily_record = (
                DailyApiSpend.objects.select_for_update().get(
                    pk=reservation.daily_spend.pk
                )
            )

            if (
                daily_record.reserved_usd
                < reservation.amount_usd
            ):
                raise ValueError(
                    "Insufficient reserved budget."
                )

            daily_record.reserved_usd -= reservation.amount_usd

            daily_record.save(
                update_fields=[
                    "reserved_usd",
                    "updated_at",
                ]
            )

            reservation.status = cls.Status.RELEASED
            reservation.completed_at = timezone.now()

            reservation.save(
                update_fields=[
                    "status",
                    "completed_at",
                ]
            )

            return reservation


    @classmethod
    def expire(
        cls,
        reservation_id: uuid.UUID,
    ) -> DailyApiReservation:

        with transaction.atomic():

            reservation = cls.objects.select_for_update().get(
                id=reservation_id
            )

            if reservation.status != cls.Status.PENDING:
                raise ValueError(
                    "Reservation is no longer pending."
                )

            if reservation.started_at is not None:
                raise ValueError(
                    "Started reservations cannot be automatically "
                    "expired. Confirm execution has stopped first."
                )

            if reservation.expires_at > timezone.now():
                raise ValueError(
                    "Reservation has not expired yet."
                )

            daily_record = (
                DailyApiSpend.objects.select_for_update().get(
                    pk=reservation.daily_spend.pk
                )
            )

            if (
                daily_record.reserved_usd
                < reservation.amount_usd
            ):
                raise ValueError(
                    "Insufficient reserved budget."
                )

            daily_record.reserved_usd -= reservation.amount_usd

            daily_record.save(
                update_fields=[
                    "reserved_usd",
                    "updated_at",
                ]
            )

            reservation.status = cls.Status.EXPIRED
            reservation.completed_at = timezone.now()

            reservation.save(
                update_fields=[
                    "status",
                    "completed_at",
                ]
            )

            return reservation
