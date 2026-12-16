from decimal import Decimal
from pathlib import Path
from typing import Any, cast

import pytest

from engine.cost_engine import (
    OptimizationConfig,
    WorkloadLine,
    calculate_cost,
)


def _run_pipeline(
    workload: dict[str, Any],
    pricing_path: Path,
    config: OptimizationConfig | None = None,
) -> dict[str, Any]:
    typed_workload = cast(WorkloadLine, workload)
    if config is None:
        return cast(
            dict[str, Any],
            calculate_cost(typed_workload, pricing_path=pricing_path),
        )
    return cast(
        dict[str, Any],
        calculate_cost(
            typed_workload,
            pricing_path=pricing_path,
            config=config,
        ),
    )


def test_complete_pipeline_returns_expected_fields(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    result = _run_pipeline(workload, sample_pricing_path)

    assert "current_model" in result
    assert "recommended_model" in result
    assert "baseline_monthly_cost" in result
    assert "breakdown" in result
    assert "savings" in result
    assert "alternatives" in result
    assert "configuration" in result


def test_pipeline_cost_is_monotonically_non_increasing(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    result = _run_pipeline(workload, sample_pricing_path)

    breakdown = result["breakdown"]

    assert breakdown["baseline"] >= breakdown["after_downgrade"]
    assert breakdown["after_downgrade"] >= breakdown["after_caching"]
    assert breakdown["after_caching"] >= breakdown["after_batch"]
    assert breakdown["after_batch"] >= breakdown["after_routing"]
    assert breakdown["after_routing"] >= breakdown["final_optimized_cost"]


def test_savings_are_not_double_counted(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    result = _run_pipeline(workload, sample_pricing_path)

    breakdown = result["breakdown"]
    savings = result["savings"]

    lever_sum = sum(
        savings[key]
        for key in (
            "downgrade",
            "caching",
            "batch",
            "routing",
            "meterline_discount",
        )
    )

    expected_savings = (
        breakdown["baseline"]
        - breakdown["final_optimized_cost"]
    )

    assert lever_sum == pytest.approx(expected_savings, abs=1e-5)
    assert savings["total"] == pytest.approx(expected_savings, abs=1e-5)


def test_meterline_discount_applied_once(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    config = OptimizationConfig(
        routing_ratio=Decimal("0"),
        meterline_discount=Decimal("0.20"),
        cache_write_ratio=Decimal("0"),
    )

    result = _run_pipeline(
        workload,
        sample_pricing_path,
        config=config,
    )

    breakdown = result["breakdown"]
    savings = result["savings"]

    expected_discount = (
        Decimal(str(breakdown["after_routing"]))
        * Decimal("0.20")
    )

    assert savings["meterline_discount"] == pytest.approx(
        float(expected_discount),
        abs=1e-5,
    )


def test_zero_requests_produce_zero_cost(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    workload["requests_per_month"] = 0

    result = _run_pipeline(workload, sample_pricing_path)

    assert result["baseline_monthly_cost"] == 0.0
    assert result["savings"]["total"] == 0.0
    assert result["breakdown"]["final_optimized_cost"] == 0.0


def test_zero_tokens_produce_zero_cost(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    workload["avg_input_tokens"] = 0
    workload["avg_output_tokens"] = 0

    result = _run_pipeline(workload, sample_pricing_path)

    assert result["baseline_monthly_cost"] == 0.0
    assert result["breakdown"]["final_optimized_cost"] == 0.0


def test_full_batch_traffic_has_no_routing_savings(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    workload["quality_req"] = "frontier"
    workload["batch_eligible_ratio"] = 1.0
    workload["cached_prefix_ratio"] = 0.0

    result = _run_pipeline(workload, sample_pricing_path)

    assert result["savings"]["routing"] == 0.0


def test_zero_routing_ratio_produces_zero_routing_savings(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    config = OptimizationConfig(
        routing_ratio=Decimal("0"),
        meterline_discount=Decimal("0"),
        cache_write_ratio=Decimal("0"),
    )

    result = _run_pipeline(
        workload,
        sample_pricing_path,
        config=config,
    )

    assert result["savings"]["routing"] == 0.0


def test_zero_meterline_discount_produces_zero_savings(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    config = OptimizationConfig(
        routing_ratio=Decimal("0"),
        meterline_discount=Decimal("0"),
        cache_write_ratio=Decimal("0"),
    )

    result = _run_pipeline(
        workload,
        sample_pricing_path,
        config=config,
    )

    assert result["savings"]["meterline_discount"] == 0.0


def test_alternatives_do_not_include_primary_models(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    result = _run_pipeline(workload, sample_pricing_path)

    current = result["current_model"]
    recommended = result["recommended_model"]

    for alternative in result["alternatives"]:
        assert not (
            alternative["provider"] == current["provider"]
            and alternative["model"] == current["model"]
        )

        assert not (
            alternative["provider"] == recommended["provider"]
            and alternative["model"] == recommended["model"]
        )


def test_alternatives_are_sorted_by_optimized_cost(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    result = _run_pipeline(workload, sample_pricing_path)

    costs = [
        item["estimated_monthly_cost"]
        for item in result["alternatives"]
    ]

    assert costs == sorted(costs)


def test_result_uses_usd_currency(
    sample_pricing_path: Path,
    workload: dict[str, Any],
) -> None:
    result = _run_pipeline(workload, sample_pricing_path)

    assert result["currency"] == "USD"
    assert result["pricing_unit"] == "per_1m_tokens"
