from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import (
    ROUND_HALF_UP,
    Decimal,
    InvalidOperation,
)
from pathlib import Path
from typing import (
    Any,
    Literal,
    NotRequired,
    TypedDict,
)

ProviderName = Literal[
    "openai",
    "anthropic",
    "google",
    "mistral",
    "deepseek",
    "groq",
    "zai",
]

QualityTier = Literal[
    "frontier",
    "good_enough",
    "cheapest",
]

SavingsStatus = Literal[
    "under_50",
    "standard",
    "over_1000",
]


class WorkloadLine(TypedDict):
    id: str
    name: str
    provider: ProviderName
    model: str

    requests_per_month: int
    avg_input_tokens: int
    avg_output_tokens: int

    task_type: str
    quality_req: QualityTier

    cached_prefix_ratio: NotRequired[float]
    batch_eligible_ratio: NotRequired[float]
    inferred_fields: NotRequired[list[str]]



QUALITY_RANK: dict[str, int] = {
    "cheapest": 1,
    "good_enough": 2,
    "frontier": 3,
}

SUPPORTED_PROVIDERS = frozenset({
    "openai",
    "anthropic",
    "google",
    "mistral",
    "deepseek",
    "groq",
    "zai",
})

ZERO = Decimal("0")
ONE = Decimal("1")
MILLION = Decimal("1000000")

CENT = Decimal("0.01")
MONEY_PRECISION = Decimal("0.000001")

DEFAULT_CACHE_WRITE_RATIO = Decimal("0.001")
DEFAULT_ROUTING_RATIO = Decimal("0.30")
DEFAULT_METERLINE_DISCOUNT = Decimal("0.20")

PRICING_DATA_PATH = Path(__file__).with_name(
    "pricing_data.json"
)


class PricingDataError(ValueError):
    """Raised when pricing data is missing or invalid."""


class WorkloadValidationError(ValueError):
    """Raised when workload input is invalid."""


@dataclass(frozen=True)
class ModelPricing:
    provider: str
    model: str

    input_price: Decimal
    output_price: Decimal

    cache_read_price: Decimal | None
    cache_write_price: Decimal | None

    batch_discount: Decimal

    supports_caching: bool
    supports_batch: bool

    pricing_verified: bool
    cache_read_verified: bool
    cache_write_verified: bool

    size_rank: str | None

    deprecated: bool
    discontinued: bool

    tier_by_task: dict[str, str]

    @property
    def cache_pricing_verified(self) -> bool:
        return (
            self.supports_caching
            and self.cache_read_verified
            and self.cache_read_price is not None
        )

    @property
    def cache_write_pricing_verified(self) -> bool:
        return (
            self.supports_caching
            and self.cache_write_verified
            and self.cache_write_price is not None
        )

    @property
    def eligible(self) -> bool:
        return (
            self.pricing_verified
            and not self.deprecated
            and not self.discontinued
        )


@dataclass(frozen=True)
class CostBreakdown:
    input_cost: Decimal
    output_cost: Decimal
    cache_read_cost: Decimal = ZERO
    cache_write_cost: Decimal = ZERO

    @property
    def total(self) -> Decimal:
        return (
            self.input_cost
            + self.output_cost
            + self.cache_read_cost
            + self.cache_write_cost
        )


@dataclass(frozen=True)
class OptimizationConfig:
    routing_ratio: Decimal = DEFAULT_ROUTING_RATIO
    meterline_discount: Decimal = DEFAULT_METERLINE_DISCOUNT
    cache_write_ratio: Decimal = DEFAULT_CACHE_WRITE_RATIO

    def __post_init__(self) -> None:
        for field_name, value in (
            ("routing_ratio", self.routing_ratio),
            ("meterline_discount", self.meterline_discount),
            ("cache_write_ratio", self.cache_write_ratio),
        ):
            if (
                not isinstance(value, Decimal)
                or not value.is_finite()
                or not ZERO <= value <= ONE
            ):
                raise ValueError(
                    f"{field_name} must be a finite Decimal between 0 and 1"
                )


@dataclass(frozen=True)
class PipelineResult:
    baseline: Decimal
    post_downgrade: Decimal
    post_caching: Decimal
    post_batch: Decimal
    post_routing: Decimal
    optimized: Decimal

    downgrade_savings: Decimal
    caching_savings: Decimal
    batch_savings: Decimal
    routing_savings: Decimal
    meterline_savings: Decimal

    @property
    def total_savings(self) -> Decimal:
        return self.baseline - self.optimized

    @property
    def savings_reconciled(self) -> bool:
        lever_savings = (
            self.downgrade_savings
            + self.caching_savings
            + self.batch_savings
            + self.routing_savings
            + self.meterline_savings
        )

        return lever_savings == self.total_savings


def _decimal(
    value: object,
    field: str,
) -> Decimal:
    if isinstance(value, bool):
        raise PricingDataError(
            f"Invalid numeric field: {field}"
        )

    if not isinstance(value, (int, float, str, Decimal)):
        raise PricingDataError(
            f"Invalid numeric field: {field}"
        )

    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise PricingDataError(
            f"Invalid decimal value: {field}"
        ) from exc

    if not result.is_finite() or result < ZERO:
        raise PricingDataError(
            f"{field} must be finite and non-negative"
        )

    return result


def _workload_ratio(
    value: object,
    field: str,
) -> Decimal:
    if isinstance(value, bool) or not isinstance(
        value, (int, float, Decimal)
    ):
        raise WorkloadValidationError(
            f"{field} must be numeric"
        )

    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise WorkloadValidationError(
            f"{field} must be numeric"
        ) from exc

    if not result.is_finite() or not ZERO <= result <= ONE:
        raise WorkloadValidationError(
            f"{field} must be between 0 and 1"
        )

    return result


def _optional_price(
    data: dict[str, Any],
    field: str,
) -> Decimal | None:
    value = data.get(field)

    if value is None:
        return None

    return _decimal(value, field)


def _boolean(
    data: dict[str, Any],
    field: str,
) -> bool:
    value = data.get(field, False)

    if not isinstance(value, bool):
        raise PricingDataError(
            f"{field} must be a boolean"
        )

    return value


def _validate_discount(
    value: Decimal,
    field: str,
) -> Decimal:
    if not ZERO <= value <= ONE:
        raise PricingDataError(
            f"{field} must be between 0 and 1"
        )

    return value


def _money(value: Decimal) -> float:
    rounded = value.quantize(
        MONEY_PRECISION,
        rounding=ROUND_HALF_UP,
    )

    return float(rounded)


def _safe_savings(
    before: Decimal,
    after: Decimal,
) -> Decimal:
    return max(ZERO, before - after)


def _parse_model(
    provider: str,
    model_name: str,
    raw_model: object,
) -> ModelPricing | None:

    if not isinstance(raw_model, dict):
        raise PricingDataError(
            f"Invalid model record: {model_name}"
        )

    if raw_model.get("pricing_verified") is not True:
        return None

    input_price = _optional_price(
        raw_model,
        "input",
    )

    output_price = _optional_price(
        raw_model,
        "output",
    )

    if input_price is None or output_price is None:
        return None

    batch_discount = _validate_discount(
        _decimal(
            raw_model.get("batch_discount", 0),
            "batch_discount",
        ),
        "batch_discount",
    )

    supports_caching = _boolean(
        raw_model,
        "supports_caching",
    )

    supports_batch = _boolean(
        raw_model,
        "supports_batch",
    )

    cache_read_verified = _boolean(
        raw_model,
        "cache_read_pricing_verified",
    )

    cache_write_verified = _boolean(
        raw_model,
        "cache_write_pricing_verified",
    )

    cache_read_price = _optional_price(
        raw_model,
        "cache_read",
    )

    cache_write_price = _optional_price(
        raw_model,
        "cache_write",
    )

    if cache_read_price is None:
        cache_read_verified = False

    if cache_write_price is None:
        cache_write_verified = False

    if not supports_caching:
        cache_read_verified = False
        cache_write_verified = False

    if not supports_batch:
        batch_discount = ZERO

    tiers = raw_model.get("tier_by_task", {})

    if not isinstance(tiers, dict):
        raise PricingDataError(
            f"Invalid tier_by_task: {model_name}"
        )

    normalized_tiers: dict[str, str] = {}

    for task, tier in tiers.items():
        if (
            isinstance(task, str)
            and isinstance(tier, str)
            and tier in QUALITY_RANK
        ):
            normalized_tiers[task] = tier

    size_rank = raw_model.get("size_rank")

    if size_rank is not None and not isinstance(
        size_rank, str
    ):
        raise PricingDataError(
            f"Invalid size_rank: {model_name}"
        )

    return ModelPricing(
        provider=provider,
        model=model_name,
        input_price=input_price,
        output_price=output_price,
        cache_read_price=cache_read_price,
        cache_write_price=cache_write_price,
        batch_discount=batch_discount,
        supports_caching=supports_caching,
        supports_batch=supports_batch,
        pricing_verified=True,
        cache_read_verified=cache_read_verified,
        cache_write_verified=cache_write_verified,
        size_rank=size_rank,
        deprecated=_boolean(raw_model, "deprecated"),
        discontinued=_boolean(raw_model, "discontinued"),
        tier_by_task=normalized_tiers,
    )



def load_pricing_data(
    pricing_path: Path | None = None,
) -> dict[str, dict[str, ModelPricing]]:

    path = pricing_path or PRICING_DATA_PATH

    if not path.is_file():
        raise PricingDataError(
            f"Pricing file not found: {path}"
        )

    try:
        with path.open(
            "r",
            encoding="utf-8",
        ) as file:
            raw_data = json.load(file)

    except (OSError, json.JSONDecodeError) as exc:
        raise PricingDataError(
            "Unable to read pricing_data.json"
        ) from exc

    if not isinstance(raw_data, dict):
        raise PricingDataError(
            "Pricing root must be a JSON object"
        )

    catalog: dict[str, dict[str, ModelPricing]] = {}

    for provider, provider_data in raw_data.items():

        if (
            not isinstance(provider, str)
            or provider.startswith("_")
            or provider not in SUPPORTED_PROVIDERS
        ):
            continue

        if not isinstance(provider_data, dict):
            raise PricingDataError(
                f"Invalid provider data: {provider}"
            )

        models = provider_data.get("models", {})

        if not isinstance(models, dict):
            raise PricingDataError(
                f"Invalid models object: {provider}"
            )

        catalog[provider] = {}

        for model_name, raw_model in models.items():

            if not isinstance(model_name, str):
                raise PricingDataError(
                    "Model identifiers must be strings"
                )

            parsed = _parse_model(
                provider,
                model_name,
                raw_model,
            )

            if parsed is not None and parsed.eligible:
                catalog[provider][model_name] = parsed

    return catalog


def _validate_workload(
    workload: WorkloadLine,
) -> None:

    if not isinstance(workload, dict):
        raise WorkloadValidationError(
            "Workload must be a dictionary"
        )

    data: dict[str, Any] = dict(workload)

    required_fields = (
        "id",
        "name",
        "provider",
        "model",
        "requests_per_month",
        "avg_input_tokens",
        "avg_output_tokens",
        "task_type",
        "quality_req",
    )

    for field in required_fields:
        if field not in data:
            raise WorkloadValidationError(
                f"Missing required field: {field}"
            )

    for field in (
        "id",
        "name",
        "provider",
        "model",
        "task_type",
    ):
        value = data.get(field)

        if not isinstance(value, str) or not value.strip():
            raise WorkloadValidationError(
                f"{field} must be a non-empty string"
            )

    if data["provider"] not in SUPPORTED_PROVIDERS:
        raise WorkloadValidationError(
            "Unsupported provider"
        )

    for field in (
        "requests_per_month",
        "avg_input_tokens",
        "avg_output_tokens",
    ):
        value = data.get(field)

        if isinstance(value, bool) or not isinstance(value, int):
            raise WorkloadValidationError(
                f"{field} must be an integer"
            )

        if value < 0:
            raise WorkloadValidationError(
                f"{field} cannot be negative"
            )

    if data["quality_req"] not in QUALITY_RANK:
        raise WorkloadValidationError(
            "Invalid quality_req"
        )

    for field in (
        "cached_prefix_ratio",
        "batch_eligible_ratio",
    ):
        _workload_ratio(
            data.get(field, 0),
            field,
        )

    inferred_fields = data.get(
        "inferred_fields",
        [],
    )

    if (
        not isinstance(inferred_fields, list)
        or not all(
            isinstance(field, str)
            for field in inferred_fields
        )
    ):
        raise WorkloadValidationError(
            "inferred_fields must be a list of strings"
        )


def _eligible_model(
    model: ModelPricing,
) -> bool:

    return (
        model.pricing_verified
        and not model.deprecated
        and not model.discontinued
    )


def _satisfies_quality(
    model: ModelPricing,
    workload: WorkloadLine,
) -> bool:

    quality = model.tier_by_task.get(
        workload["task_type"]
    )

    if quality not in QUALITY_RANK:
        return False

    return (
        QUALITY_RANK[quality]
        >= QUALITY_RANK[workload["quality_req"]]
    )


def _calculate_base_cost(
    model: ModelPricing,
    requests: Decimal,
    input_tokens: Decimal,
    output_tokens: Decimal,
) -> CostBreakdown:

    total_input_tokens = requests * input_tokens
    total_output_tokens = requests * output_tokens

    input_cost = (
        total_input_tokens
        * model.input_price
        / MILLION
    )

    output_cost = (
        total_output_tokens
        * model.output_price
        / MILLION
    )

    return CostBreakdown(
        input_cost=input_cost,
        output_cost=output_cost,
    )


def _calculate_cached_cost(
    model: ModelPricing,
    requests: Decimal,
    input_tokens: Decimal,
    output_tokens: Decimal,
    cached_ratio: Decimal,
    cache_write_ratio: Decimal = DEFAULT_CACHE_WRITE_RATIO,
) -> CostBreakdown:
    """
    Calculate caching costs.

    Cache-read and cache-write verification are independent.

    Unverified cache pricing falls back to standard input pricing.

    Cache writes are estimated using a token-volume approximation.
    The configured write ratio is not an exact count of cache-write
    API operations.
    """

    if not ZERO <= cached_ratio <= ONE:
        raise WorkloadValidationError(
            "cached_ratio must be between 0 and 1"
        )

    if not ZERO <= cache_write_ratio <= ONE:
        raise WorkloadValidationError(
            "cache_write_ratio must be between 0 and 1"
        )

    standard = _calculate_base_cost(
        model,
        requests,
        input_tokens,
        output_tokens,
    )

    if (
        not model.supports_caching
        or cached_ratio <= ZERO
        or requests <= ZERO
        or input_tokens <= ZERO
    ):
        return standard

    total_input_tokens = requests * input_tokens

    cached_tokens = (
        total_input_tokens * cached_ratio
    )

    uncached_tokens = (
        total_input_tokens - cached_tokens
    )

    write_tokens = (
        cached_tokens * cache_write_ratio
    )

    read_tokens = (
        cached_tokens - write_tokens
    )

    input_cost = (
        uncached_tokens * model.input_price / MILLION
    )

    cache_read_cost = ZERO
    cache_write_cost = ZERO

    if model.cache_pricing_verified:
        assert model.cache_read_price is not None

        cache_read_cost = (
            read_tokens
            * model.cache_read_price
            / MILLION
        )
    else:
        input_cost += (
            read_tokens
            * model.input_price
            / MILLION
        )

    if model.cache_write_pricing_verified:
        assert model.cache_write_price is not None

        cache_write_cost = (
            write_tokens
            * model.cache_write_price
            / MILLION
        )
    else:
        input_cost += (
            write_tokens
            * model.input_price
            / MILLION
        )

    cached = CostBreakdown(
        input_cost=input_cost,
        output_cost=standard.output_cost,
        cache_read_cost=cache_read_cost,
        cache_write_cost=cache_write_cost,
    )

    return (
        cached
        if cached.total < standard.total
        else standard
    )


def _calculate_batch_cost(
    model: ModelPricing,
    cached_cost: CostBreakdown,
) -> Decimal:
    """
    Apply batch discount to eligible standard input/output
    charges. Separately priced cache charges are not discounted.
    """

    if (
        not model.supports_batch
        or not model.pricing_verified
        or model.batch_discount <= ZERO
    ):
        return cached_cost.total

    eligible_cost = (
        cached_cost.input_cost
        + cached_cost.output_cost
    )

    discounted_cost = (
        eligible_cost
        * (ONE - model.batch_discount)
    )

    return (
        discounted_cost
        + cached_cost.cache_read_cost
        + cached_cost.cache_write_cost
    )


def _find_smallest_provider_model(
    pricing: dict[str, dict[str, ModelPricing]],
    provider: str,
    workload: WorkloadLine,
) -> ModelPricing | None:

    provider_models = pricing.get(
        provider,
        {},
    )

    candidates = [
        model
        for model in provider_models.values()
        if (
            model.eligible
            and model.size_rank == "smallest"
            and _satisfies_quality(model, workload)
        )
    ]

    if not candidates:
        return None

    return min(
        candidates,
        key=lambda model: (
            model.input_price + model.output_price,
            model.model,
        ),
    )


def _get_routing_model(
    pricing: dict[str, dict[str, ModelPricing]],
    target_model: ModelPricing,
    workload: WorkloadLine,
) -> ModelPricing | None:

    smallest = _find_smallest_provider_model(
        pricing,
        target_model.provider,
        workload,
    )

    if smallest is None:
        return None

    if smallest.model == target_model.model:
        return None

    if (
        smallest.input_price + smallest.output_price
        >= target_model.input_price + target_model.output_price
    ):
        return None

    return smallest


def _simulate_pipeline(
    workload: WorkloadLine,
    current_model: ModelPricing,
    target_model: ModelPricing,
    pricing: dict[str, dict[str, ModelPricing]],
    config: OptimizationConfig,
) -> PipelineResult:
    """
    Sequential optimization:

    1. Baseline
    2. Model downgrade
    3. Prompt caching
    4. Batch optimization
    5. Intelligent routing
    6. Meterline discount

    Batch and routed traffic are mutually exclusive.
    """

    requests = Decimal(
        workload["requests_per_month"]
    )

    input_tokens = Decimal(
        workload["avg_input_tokens"]
    )

    output_tokens = Decimal(
        workload["avg_output_tokens"]
    )

    cached_ratio = _workload_ratio(
        workload.get("cached_prefix_ratio", 0),
        "cached_prefix_ratio",
    )

    batch_ratio = _workload_ratio(
        workload.get("batch_eligible_ratio", 0),
        "batch_eligible_ratio",
    )


    baseline = _calculate_base_cost(
        current_model,
        requests,
        input_tokens,
        output_tokens,
    ).total


    post_downgrade = _calculate_base_cost(
        target_model,
        requests,
        input_tokens,
        output_tokens,
    ).total

    downgrade_savings = _safe_savings(
        baseline,
        post_downgrade,
    )


    post_caching = _calculate_cached_cost(
        target_model,
        requests,
        input_tokens,
        output_tokens,
        cached_ratio,
        config.cache_write_ratio,
    ).total

    caching_savings = _safe_savings(
        post_downgrade,
        post_caching,
    )


    batch_requests = requests * batch_ratio

    non_batch_requests = (
        requests - batch_requests
    )

    routed_model = (
        _get_routing_model(
            pricing,
            target_model,
            workload,
        )
        if config.routing_ratio > ZERO
        else None
    )

    routed_requests = (
        non_batch_requests * config.routing_ratio
        if routed_model is not None
        else ZERO
    )

    remaining_requests = (
        non_batch_requests - routed_requests
    )


    batch_cost = _calculate_batch_cost(
        target_model,
        _calculate_cached_cost(
            target_model,
            batch_requests,
            input_tokens,
            output_tokens,
            cached_ratio,
            config.cache_write_ratio,
        ),
    )

    non_batch_cost = _calculate_cached_cost(
        target_model,
        non_batch_requests,
        input_tokens,
        output_tokens,
        cached_ratio,
        config.cache_write_ratio,
    ).total

    post_batch = (
        batch_cost + non_batch_cost
    )

    batch_savings = _safe_savings(
        post_caching,
        post_batch,
    )


    remaining_cost = _calculate_cached_cost(
        target_model,
        remaining_requests,
        input_tokens,
        output_tokens,
        cached_ratio,
        config.cache_write_ratio,
    ).total

    routed_cost = ZERO

    if (
        routed_model is not None
        and routed_requests > ZERO
    ):
        target_routed_cost = _calculate_cached_cost(
            target_model,
            routed_requests,
            input_tokens,
            output_tokens,
            cached_ratio,
            config.cache_write_ratio,
        ).total

        smallest_routed_cost = _calculate_cached_cost(
            routed_model,
            routed_requests,
            input_tokens,
            output_tokens,
            cached_ratio,
            config.cache_write_ratio,
        ).total

        routed_cost = min(
            target_routed_cost,
            smallest_routed_cost,
        )

    post_routing = (
        batch_cost
        + remaining_cost
        + routed_cost
    )

    routing_savings = _safe_savings(
        post_batch,
        post_routing,
    )


    meterline_savings = (
        post_routing * config.meterline_discount
    )

    optimized = (
        post_routing - meterline_savings
    )


    result = PipelineResult(
        baseline=baseline,
        post_downgrade=post_downgrade,
        post_caching=post_caching,
        post_batch=post_batch,
        post_routing=post_routing,
        optimized=optimized,
        downgrade_savings=downgrade_savings,
        caching_savings=caching_savings,
        batch_savings=batch_savings,
        routing_savings=routing_savings,
        meterline_savings=meterline_savings,
    )

    if not result.savings_reconciled:
        raise ArithmeticError(
            "Optimization savings do not reconcile with "
            "the baseline and optimized costs."
        )

    return result



def _find_downgrade_model(
    pricing: dict[str, dict[str, ModelPricing]],
    workload: WorkloadLine,
) -> ModelPricing:
    """
    Select the cheapest quality-qualified model using
    raw base spend, before applying any optimization lever.

    This prevents savings attribution overlap.
    """

    current_model = pricing.get(
        workload["provider"],
        {},
    ).get(
        workload["model"]
    )

    if current_model is None:
        raise PricingDataError(
            "Current model is missing or has unverified pricing"
        )

    if not current_model.eligible:
        raise PricingDataError(
            "Current model is deprecated or discontinued"
        )

    requests = Decimal(
        workload["requests_per_month"]
    )

    input_tokens = Decimal(
        workload["avg_input_tokens"]
    )

    output_tokens = Decimal(
        workload["avg_output_tokens"]
    )

    best_model = current_model

    best_base_cost = _calculate_base_cost(
        current_model,
        requests,
        input_tokens,
        output_tokens,
    ).total

    for provider_models in pricing.values():

        for candidate in provider_models.values():

            if (
                candidate.provider == current_model.provider
                and candidate.model == current_model.model
            ):
                continue

            if not candidate.eligible:
                continue

            if not _satisfies_quality(
                candidate,
                workload,
            ):
                continue

            candidate_base_cost = _calculate_base_cost(
                candidate,
                requests,
                input_tokens,
                output_tokens,
            ).total

            if candidate_base_cost < best_base_cost:
                best_model = candidate
                best_base_cost = candidate_base_cost

    return best_model



def _get_top_alternatives(
    pricing: dict[str, dict[str, ModelPricing]],
    workload: WorkloadLine,
    current_model: ModelPricing,
    target_model: ModelPricing,
    config: OptimizationConfig,
    limit: int = 3,
) -> list[dict[str, object]]:

    if limit <= 0:
        return []

    alternatives: list[
        tuple[Decimal, ModelPricing, PipelineResult]
    ] = []

    for provider_models in pricing.values():

        for model in provider_models.values():

            if (
                model.provider == current_model.provider
                and model.model == current_model.model
            ):
                continue

            if (
                model.provider == target_model.provider
                and model.model == target_model.model
            ):
                continue

            if not model.eligible:
                continue

            if not _satisfies_quality(
                model,
                workload,
            ):
                continue

            pipeline = _simulate_pipeline(
                workload=workload,
                current_model=current_model,
                target_model=model,
                pricing=pricing,
                config=config,
            )

            alternatives.append(
                (
                    pipeline.optimized,
                    model,
                    pipeline,
                )
            )

    alternatives.sort(
        key=lambda item: (
            item[0],
            item[1].provider,
            item[1].model,
        )
    )

    results: list[dict[str, object]] = []

    for optimized_cost, model, pipeline in alternatives[:limit]:

        savings = _safe_savings(
            pipeline.baseline,
            optimized_cost,
        )

        results.append({
            "provider": model.provider,
            "model": model.model,
            "quality_tier": model.tier_by_task[
                workload["task_type"]
            ],
            "size_rank": model.size_rank,
            "estimated_monthly_cost": _money(
                optimized_cost
            ),
            "estimated_monthly_savings": _money(
                savings
            ),
            "supports_caching": model.supports_caching,
            "cache_read_pricing_verified": (
                model.cache_pricing_verified
            ),
            "cache_write_pricing_verified": (
                model.cache_write_pricing_verified
            ),
            "supports_batch": model.supports_batch,
            "batch_discount": _money(
                model.batch_discount
            ),
            "trade_off": (
                "Alternative model. Validate output quality, "
                "latency, compatibility and operational "
                "requirements before migration."
            ),
        })

    return results



def _classify_status(
    total_savings: Decimal,
) -> SavingsStatus:

    if total_savings < Decimal("50"):
        return "under_50"

    if total_savings > Decimal("1000"):
        return "over_1000"

    return "standard"



def calculate_cost(
    workload: WorkloadLine,
    pricing_path: Path | None = None,
    config: OptimizationConfig | None = None,
) -> dict[str, object]:
    """
    Calculate deterministic monthly AI workload costs.

    Optimization sequence:

    Baseline
        -> Model Downgrade
        -> Prompt Caching
        -> Batch Optimization
        -> Intelligent Routing
        -> Meterline Discount

    Returns a structured monthly cost and savings report.
    """


    _validate_workload(workload)

    if config is None:
        config = OptimizationConfig()


    pricing = load_pricing_data(
        pricing_path
    )

    provider = workload["provider"]
    model_name = workload["model"]

    current_model = pricing.get(
        provider,
        {},
    ).get(
        model_name
    )

    if current_model is None:
        raise PricingDataError(
            f"Current model not found or pricing is unverified: "
            f"{provider}/{model_name}"
        )

    if not current_model.eligible:
        raise PricingDataError(
            "Current model is deprecated or discontinued."
        )


    target_model = _find_downgrade_model(
        pricing,
        workload,
    )


    pipeline = _simulate_pipeline(
        workload=workload,
        current_model=current_model,
        target_model=target_model,
        pricing=pricing,
        config=config,
    )


    total_savings = pipeline.total_savings

    savings_percentage = (
        total_savings
        / pipeline.baseline
        * Decimal("100")
        if pipeline.baseline > ZERO
        else ZERO
    )

    status_flag = _classify_status(
        total_savings
    )


    alternatives = _get_top_alternatives(
        pricing=pricing,
        workload=workload,
        current_model=current_model,
        target_model=target_model,
        config=config,
        limit=3,
    )


    return {
        "workload_id": workload["id"],
        "workload_name": workload["name"],

        "currency": "USD",
        "pricing_unit": "per_1m_tokens",

        "current_model": {
            "provider": current_model.provider,
            "model": current_model.model,
        },

        "recommended_model": {
            "provider": target_model.provider,
            "model": target_model.model,
        },

        "baseline_monthly_cost": _money(
            pipeline.baseline
        ),

        "breakdown": {
            "baseline": _money(
                pipeline.baseline
            ),
            "after_downgrade": _money(
                pipeline.post_downgrade
            ),
            "after_caching": _money(
                pipeline.post_caching
            ),
            "after_batch": _money(
                pipeline.post_batch
            ),
            "after_routing": _money(
                pipeline.post_routing
            ),
            "final_optimized_cost": _money(
                pipeline.optimized
            ),
        },

        "savings": {
            "downgrade": _money(
                pipeline.downgrade_savings
            ),
            "caching": _money(
                pipeline.caching_savings
            ),
            "batch": _money(
                pipeline.batch_savings
            ),
            "routing": _money(
                pipeline.routing_savings
            ),
            "meterline_discount": _money(
                pipeline.meterline_savings
            ),
            "total": _money(
                total_savings
            ),
            "percentage": _money(
                savings_percentage
            ),
        },

        "status_flag": status_flag,

        "status": {
            "under_50": status_flag == "under_50",
            "standard": status_flag == "standard",
            "over_1000": status_flag == "over_1000",
        },

        "alternatives": alternatives,

        "configuration": {
            "routing_ratio": str(
                config.routing_ratio
            ),
            "cache_write_ratio": str(
                config.cache_write_ratio
            ),
            "meterline_discount": str(
                config.meterline_discount
            ),
        },

        "validation": {
            "savings_reconciled": (
                pipeline.savings_reconciled
            ),
        },
    }
