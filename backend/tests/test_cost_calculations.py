from decimal import Decimal

import pytest

from engine.cost_engine import (
    CostBreakdown,
    PricingDataError,
    WorkloadValidationError,
    _calculate_base_cost,
    _calculate_batch_cost,
    _calculate_cached_cost,
    _classify_status,
    _decimal,
    _parse_model,
)


@pytest.mark.parametrize(
    "value,expected",
    [
        (10, Decimal("10")),
        (10.5, Decimal("10.5")),
        ("2.75", Decimal("2.75")),
        (Decimal("4.25"), Decimal("4.25")),
        (0, Decimal("0")),
    ],
)
def test_decimal_accepts_valid_values(value, expected):
    assert _decimal(value, "test") == expected


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        None,
        [],
        {},
        "invalid",
        float("nan"),
        float("inf"),
        float("-inf"),
        -1,
    ],
)
def test_decimal_rejects_invalid_values(value):
    with pytest.raises(PricingDataError):
        _decimal(value, "test")


def test_base_cost_calculation(sample_model):
    result = _calculate_base_cost(
        model=sample_model,
        requests=Decimal("1000"),
        input_tokens=Decimal("1000"),
        output_tokens=Decimal("500"),
    )

    assert result.input_cost == Decimal("2")
    assert result.output_cost == Decimal("4")
    assert result.total == Decimal("6")



def test_zero_request_base_cost(sample_model):
    result = _calculate_base_cost(
        sample_model,
        Decimal("0"),
        Decimal("1000"),
        Decimal("500"),
    )

    assert result.total == Decimal("0")


def test_zero_token_base_cost(sample_model):
    result = _calculate_base_cost(
        sample_model,
        Decimal("1000"),
        Decimal("0"),
        Decimal("0"),
    )

    assert result.total == Decimal("0")


def test_cached_cost_is_not_greater_than_standard(sample_model):
    standard = _calculate_base_cost(
        sample_model,
        Decimal("1000"),
        Decimal("1000"),
        Decimal("500"),
    )

    cached = _calculate_cached_cost(
        sample_model,
        Decimal("1000"),
        Decimal("1000"),
        Decimal("500"),
        Decimal("0.5"),
    )

    assert cached.total <= standard.total


def test_zero_cache_ratio_returns_standard(sample_model):
    standard = _calculate_base_cost(
        sample_model,
        Decimal("1000"),
        Decimal("1000"),
        Decimal("500"),
    )

    cached = _calculate_cached_cost(
        sample_model,
        Decimal("1000"),
        Decimal("1000"),
        Decimal("500"),
        Decimal("0"),
    )

    assert cached.total == standard.total


def test_unsupported_caching_returns_standard(sample_model):
    from dataclasses import replace

    model = replace(sample_model, supports_caching=False)

    standard = _calculate_base_cost(
        model,
        Decimal("1000"),
        Decimal("1000"),
        Decimal("500"),
    )

    cached = _calculate_cached_cost(
        model,
        Decimal("1000"),
        Decimal("1000"),
        Decimal("500"),
        Decimal("0.5"),
    )

    assert cached.total == standard.total


def test_cached_cost_rejects_invalid_ratio(sample_model):
    with pytest.raises(WorkloadValidationError):
        _calculate_cached_cost(
            sample_model,
            Decimal("1000"),
            Decimal("1000"),
            Decimal("500"),
            Decimal("1.5"),
        )


def test_unverified_cache_write_falls_back_to_input_rate(
    sample_pricing_data,
):
    raw_model = sample_pricing_data["mistral"]["models"][
        "mistral-large-4"
    ]

    model = _parse_model(
        "mistral",
        "mistral-large-4",
        raw_model,
    )

    assert model is not None
    assert model.cache_write_pricing_verified is False

    cached = _calculate_cached_cost(
        model,
        Decimal("100000"),
        Decimal("1000"),
        Decimal("0"),
        Decimal("1"),
        Decimal("0.001"),
    )
    # 99.9M cached-read tokens at $0.07 / million.
    # 0.1M unverified cache-write tokens fall back to $0.70 / million.
    assert cached.total == Decimal("7.063")



def test_batch_discount_reduces_eligible_cost(sample_model):
    cached = CostBreakdown(
        input_cost=Decimal("10"),
        output_cost=Decimal("20"),
        cache_read_cost=Decimal("2"),
        cache_write_cost=Decimal("1"),
    )

    result = _calculate_batch_cost(
        sample_model,
        cached,
    )

    expected = (
        Decimal("30") * Decimal("0.5")
        + Decimal("2")
        + Decimal("1")
    )

    assert result == expected


def test_batch_without_support_returns_original_cost(sample_model):
    from dataclasses import replace

    model = replace(sample_model, supports_batch=False)

    cached = CostBreakdown(
        input_cost=Decimal("10"),
        output_cost=Decimal("20"),
    )

    result = _calculate_batch_cost(model, cached)

    assert result == cached.total


@pytest.mark.parametrize(
    "savings,expected",
    [
        (Decimal("0"), "under_50"),
        (Decimal("49.99"), "under_50"),
        (Decimal("50"), "standard"),
        (Decimal("500"), "standard"),
        (Decimal("1000"), "standard"),
        (Decimal("1000.01"), "over_1000"),
    ],
)
def test_savings_status_classification(savings, expected):
    assert _classify_status(savings) == expected