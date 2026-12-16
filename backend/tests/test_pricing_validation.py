from pathlib import Path

import pytest

from engine.cost_engine import (
    PricingDataError,
    calculate_cost,
    load_pricing_data,
)


def test_load_valid_pricing_data(sample_pricing_path: Path):
    pricing = load_pricing_data(sample_pricing_path)

    assert "openai" in pricing
    assert "gpt-4o" in pricing["openai"]
    assert "gpt-4o-mini" in pricing["openai"]


def test_unverified_models_are_excluded(sample_pricing_path: Path):
    pricing = load_pricing_data(sample_pricing_path)

    assert "deepseek-unverified" not in pricing["deepseek"]


def test_unverified_model_cannot_be_used_as_current_model(
    sample_pricing_path: Path,
    workload,
):
    workload["provider"] = "deepseek"
    workload["model"] = "deepseek-unverified"

    with pytest.raises(PricingDataError):
        calculate_cost(workload, sample_pricing_path)


def test_missing_pricing_file_raises_error(tmp_path: Path):
    missing_path = tmp_path / "missing.json"

    with pytest.raises(PricingDataError):
        load_pricing_data(missing_path)


def test_invalid_json_raises_error(tmp_path: Path):
    path = tmp_path / "pricing_data.json"
    path.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(PricingDataError):
        load_pricing_data(path)


def test_non_object_pricing_root_raises_error(tmp_path: Path):
    path = tmp_path / "pricing_data.json"
    path.write_text("[]", encoding="utf-8")

    with pytest.raises(PricingDataError):
        load_pricing_data(path)


def test_invalid_provider_data_raises_error(tmp_path: Path):
    path = tmp_path / "pricing_data.json"

    path.write_text(
        '{"openai": "invalid"}',
        encoding="utf-8",
    )

    with pytest.raises(PricingDataError):
        load_pricing_data(path)


def test_deprecated_model_is_excluded(
    sample_pricing_data,
    tmp_path: Path,
):
    sample_pricing_data["openai"]["models"]["gpt-4o"]["deprecated"] = True

    path = tmp_path / "pricing_data.json"
    import json

    path.write_text(
        json.dumps(sample_pricing_data),
        encoding="utf-8",
    )

    pricing = load_pricing_data(path)

    assert "gpt-4o" not in pricing["openai"]


def test_invalid_negative_price_is_rejected(tmp_path: Path):
    import json

    data = {
        "openai": {
            "models": {
                "bad-model": {
                    "input": -1,
                    "output": 1,
                    "pricing_verified": True,
                }
            }
        }
    }

    path = tmp_path / "pricing_data.json"
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(PricingDataError):
        load_pricing_data(path)