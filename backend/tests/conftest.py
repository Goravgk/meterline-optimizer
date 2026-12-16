
from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from engine.cost_engine import (
    ModelPricing,
    OptimizationConfig,
    WorkloadLine,
)


@pytest.fixture
def sample_pricing_data() -> dict[str, Any]:
    return {
        "openai": {
            "models": {
                "gpt-4o": {
                    "size_rank": "flagship",
                    "input": 2.50,
                    "output": 10.00,
                    "cache_read": 1.25,
                    "cache_write": 2.50,
                    "batch_discount": 0.50,
                    "supports_caching": True,
                    "cache_read_pricing_verified": True,
                    "cache_write_pricing_verified": True,
                    "supports_batch": True,
                    "pricing_verified": True,
                    "tier_by_task": {
                        "chat": "frontier",
                        "classification": "frontier",
                        "code": "frontier",
                    },
                },
                "gpt-4o-mini": {
                    "size_rank": "smallest",
                    "input": 0.15,
                    "output": 0.60,
                    "cache_read": 0.075,
                    "cache_write": 0.15,
                    "batch_discount": 0.50,
                    "supports_caching": True,
                    "cache_read_pricing_verified": True,
                    "cache_write_pricing_verified": True,
                    "supports_batch": True,
                    "pricing_verified": True,
                    "tier_by_task": {
                        "chat": "good_enough",
                        "classification": "cheapest",
                        "code": "good_enough",
                    },
                },
            }
        },
        "deepseek": {
            "models": {
                "deepseek-v4-pro": {
                    "size_rank": "flagship",
                    "input": 1.32,
                    "output": 3.96,
                    "cache_read": 0.044,
                    "cache_write": 1.32,
                    "batch_discount": 0,
                    "supports_caching": True,
                    "cache_read_pricing_verified": True,
                    "cache_write_pricing_verified": True,
                    "supports_batch": False,
                    "pricing_verified": True,
                    "tier_by_task": {
                        "chat": "frontier",
                        "code": "frontier",
                    },
                },
                "deepseek-flash": {
                    "size_rank": "smallest",
                    "input": 0.30,
                    "output": 1.20,
                    "cache_read": 0.006,
                    "cache_write": 0.30,
                    "batch_discount": 0,
                    "supports_caching": True,
                    "cache_read_pricing_verified": True,
                    "cache_write_pricing_verified": True,
                    "supports_batch": False,
                    "pricing_verified": True,
                    "tier_by_task": {
                        "chat": "good_enough",
                        "classification": "cheapest",
                    },
                },
                "deepseek-unverified": {
                    "size_rank": "smallest",
                    "input": 0,
                    "output": 0,
                    "cache_read": 0,
                    "cache_write": 0,
                    "batch_discount": 0,
                    "supports_caching": False,
                    "supports_batch": False,
                    "pricing_verified": False,
                    "tier_by_task": {
                        "chat": "frontier",
                    },
                },
            }
        },
        "mistral": {
            "models": {
                "mistral-large-4": {
                    "size_rank": "flagship",
                    "input": 0.70,
                    "output": 2.10,
                    "cache_read": 0.07,
                    "cache_write": 0,
                    "batch_discount": 0,
                    "supports_caching": True,
                    "cache_read_pricing_verified": True,
                    "cache_write_pricing_verified": False,
                    "supports_batch": False,
                    "pricing_verified": True,
                    "tier_by_task": {
                        "chat": "frontier",
                        "code": "frontier",
                    },
                }
            }
        },
        "groq": {
            "models": {
                "llama-3.3-70b": {
                    "size_rank": "mid",
                    "input": 0.59,
                    "output": 0.79,
                    "cache_read": 0,
                    "cache_write": 0,
                    "batch_discount": 0.25,
                    "supports_caching": False,
                    "supports_batch": True,
                    "pricing_verified": True,
                    "tier_by_task": {
                        "chat": "good_enough",
                    },
                }
            }
        },
    }


@pytest.fixture
def sample_pricing_path(
    tmp_path: Path,
    sample_pricing_data: dict[str, Any],
) -> Path:
    path = tmp_path / "pricing_data.json"

    path.write_text(
        json.dumps(sample_pricing_data),
        encoding="utf-8",
    )

    return path


@pytest.fixture
def workload() -> WorkloadLine:
    return {
        "id": "workload-001",
        "name": "Customer Support",
        "provider": "openai",
        "model": "gpt-4o",
        "requests_per_month": 100_000,
        "avg_input_tokens": 2_000,
        "avg_output_tokens": 500,
        "task_type": "chat",
        "quality_req": "good_enough",
        "cached_prefix_ratio": 0.50,
        "batch_eligible_ratio": 0.30,
        "inferred_fields": [],
    }


@pytest.fixture
def sample_model() -> ModelPricing:
    return ModelPricing(
        provider="openai",
        model="test-model",
        input_price=Decimal("2"),
        output_price=Decimal("8"),
        cache_read_price=Decimal("0.5"),
        cache_write_price=Decimal("2.5"),
        batch_discount=Decimal("0.5"),
        supports_caching=True,
        supports_batch=True,
        pricing_verified=True,
        cache_read_verified=True,
        cache_write_verified=True,
        size_rank="smallest",
        deprecated=False,
        discontinued=False,
        tier_by_task={
            "chat": "good_enough",
            "code": "frontier",
        },
    )


@pytest.fixture
def optimization_config() -> OptimizationConfig:
    return OptimizationConfig(
        routing_ratio=Decimal("0.30"),
        meterline_discount=Decimal("0.20"),
        cache_write_ratio=Decimal("0.001"),
    )