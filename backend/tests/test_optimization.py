from decimal import Decimal

import pytest

from engine.cost_engine import (
    OptimizationConfig,
    _find_downgrade_model,
    _find_smallest_provider_model,
    _get_routing_model,
)


def test_default_optimization_config():
    config = OptimizationConfig()

    assert config.routing_ratio == Decimal("0.30")
    assert config.meterline_discount == Decimal("0.20")
    assert config.cache_write_ratio == Decimal("0.001")


@pytest.mark.parametrize(
    "field,value",
    [
        ("routing_ratio", Decimal("-0.1")),
        ("routing_ratio", Decimal("1.1")),
        ("meterline_discount", Decimal("-0.1")),
        ("meterline_discount", Decimal("1.1")),
        ("cache_write_ratio", Decimal("-0.1")),
        ("cache_write_ratio", Decimal("1.5")),
        ("routing_ratio", Decimal("NaN")),
        ("meterline_discount", 0.2),
        ("cache_write_ratio", float("inf")),
    ],
)
def test_invalid_optimization_config(field, value):
    with pytest.raises(ValueError):
        OptimizationConfig(**{field: value})


def test_quality_requirement_is_respected(
    sample_pricing_path,
    workload,
):
    from engine.cost_engine import _satisfies_quality, load_pricing_data

    pricing = load_pricing_data(sample_pricing_path)

    workload["quality_req"] = "frontier"

    model = pricing["openai"]["gpt-4o-mini"]

    assert not _satisfies_quality(model, workload)


def test_smallest_model_is_found(
    sample_pricing_path,
    workload,
):
    from engine.cost_engine import load_pricing_data

    pricing = load_pricing_data(sample_pricing_path)

    result = _find_smallest_provider_model(
        pricing,
        "openai",
        workload,
    )

    assert result is not None
    assert result.model == "gpt-4o-mini"


def test_smallest_model_respects_quality(
    sample_pricing_path,
    workload,
):
    from engine.cost_engine import load_pricing_data

    pricing = load_pricing_data(sample_pricing_path)

    workload["quality_req"] = "frontier"

    result = _find_smallest_provider_model(
        pricing,
        "openai",
        workload,
    )

    assert result is None


def test_routing_uses_qualified_smaller_model(
    sample_pricing_path,
    workload,
):
    from engine.cost_engine import load_pricing_data

    pricing = load_pricing_data(sample_pricing_path)

    workload["quality_req"] = "good_enough"

    target = pricing["openai"]["gpt-4o"]

    routed = _get_routing_model(
        pricing,
        target,
        workload,
    )

    assert routed is not None
    assert routed.model == "gpt-4o-mini"


def test_routing_rejects_same_model(
    sample_pricing_path,
    workload,
):
    from engine.cost_engine import load_pricing_data

    pricing = load_pricing_data(sample_pricing_path)

    target = pricing["openai"]["gpt-4o-mini"]

    routed = _get_routing_model(
        pricing,
        target,
        workload,
    )

    assert routed is None


def test_downgrade_model_is_not_more_expensive(
    sample_pricing_path,
    workload,
):
    from engine.cost_engine import (
        _calculate_base_cost,
        load_pricing_data,
    )

    pricing = load_pricing_data(sample_pricing_path)

    current = pricing["openai"]["gpt-4o"]

    recommended = _find_downgrade_model(
        pricing,
        workload,
    )

    current_cost = _calculate_base_cost(
        current,
        Decimal(workload["requests_per_month"]),
        Decimal(workload["avg_input_tokens"]),
        Decimal(workload["avg_output_tokens"]),
    ).total

    recommended_cost = _calculate_base_cost(
        recommended,
        Decimal(workload["requests_per_month"]),
        Decimal(workload["avg_input_tokens"]),
        Decimal(workload["avg_output_tokens"]),
    ).total

    assert recommended_cost <= current_cost


def test_downgrade_preserves_quality_requirement(
    sample_pricing_path,
    workload,
):
    from engine.cost_engine import (
        _satisfies_quality,
        load_pricing_data,
    )

    pricing = load_pricing_data(sample_pricing_path)

    workload["quality_req"] = "frontier"

    recommended = _find_downgrade_model(
        pricing,
        workload,
    )

    assert _satisfies_quality(recommended, workload)