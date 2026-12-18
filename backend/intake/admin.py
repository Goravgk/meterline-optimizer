from django.contrib import admin
from django.http import HttpRequest

from intake.models import DailyApiReservation, DailyApiSpend


@admin.register(DailyApiSpend)
class DailyApiSpendAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = (
        "date",
        "total_spend_usd",
        "reserved_usd",
        "request_count",
        "is_over_budget",
        "updated_at",
    )
    list_filter = ("date",)
    ordering = ("-date",)
    readonly_fields = (
        "date",
        "total_spend_usd",
        "reserved_usd",
        "request_count",
        "updated_at",
    )

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: DailyApiSpend | None = None
    ) -> bool:
        return False


@admin.register(DailyApiReservation)
class DailyApiReservationAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = (
        "id",
        "daily_spend",
        "amount_usd",
        "actual_cost_usd",
        "status",
        "started_at",
        "expires_at",
        "completed_at",
    )
    list_filter = ("status", "created_at")
    search_fields = ("id",)
    ordering = ("-created_at",)
    readonly_fields = (
        "id",
        "daily_spend",
        "amount_usd",
        "actual_cost_usd",
        "status",
        "expires_at",
        "started_at",
        "created_at",
        "completed_at",
    )

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: DailyApiReservation | None = None
    ) -> bool:
        return False
