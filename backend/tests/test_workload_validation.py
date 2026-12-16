import pytest

from engine.cost_engine import (
    WorkloadValidationError,
    _validate_workload,
)


def test_valid_workload(workload):
    _validate_workload(workload)


@pytest.mark.parametrize(
    "field,value",
    [
        ("requests_per_month", -1),
        ("requests_per_month", True),
        ("requests_per_month", 1.5),
        ("avg_input_tokens", -100),
        ("avg_input_tokens", True),
        ("avg_output_tokens", -100),
        ("avg_output_tokens", 1.5),
    ],
)
def test_invalid_numeric_fields(workload, field, value):
    workload[field] = value

    with pytest.raises(WorkloadValidationError):
        _validate_workload(workload)


@pytest.mark.parametrize(
    "field,value",
    [
        ("cached_prefix_ratio", -0.1),
        ("cached_prefix_ratio", 1.1),
        ("cached_prefix_ratio", True),
        ("cached_prefix_ratio", "invalid"),
        ("batch_eligible_ratio", -0.1),
        ("batch_eligible_ratio", 1.1),
        ("batch_eligible_ratio", True),
        ("batch_eligible_ratio", float("nan")),
        ("batch_eligible_ratio", float("inf")),
    ],
)
def test_invalid_ratios(workload, field, value):
    workload[field] = value

    with pytest.raises(WorkloadValidationError):
        _validate_workload(workload)


@pytest.mark.parametrize(
    "field",
    [
        "id",
        "name",
        "provider",
        "model",
        "requests_per_month",
        "avg_input_tokens",
        "avg_output_tokens",
        "task_type",
        "quality_req",
    ],
)
def test_missing_required_fields(workload, field):
    del workload[field]

    with pytest.raises(WorkloadValidationError):
        _validate_workload(workload)


@pytest.mark.parametrize(
    "field",
    ["id", "name", "provider", "model", "task_type"],
)
def test_empty_string_fields_are_rejected(workload, field):
    workload[field] = "   "

    with pytest.raises(WorkloadValidationError):
        _validate_workload(workload)


def test_unsupported_provider(workload):
    workload["provider"] = "unknown"

    with pytest.raises(WorkloadValidationError):
        _validate_workload(workload)


def test_invalid_quality_requirement(workload):
    workload["quality_req"] = "super_frontier"

    with pytest.raises(WorkloadValidationError):
        _validate_workload(workload)


@pytest.mark.parametrize(
    "value",
    [
        "not-a-list",
        list((1, 2)),
        None,
        {},
    ],
)
def test_invalid_inferred_fields(workload, value):
    workload["inferred_fields"] = value

    with pytest.raises(WorkloadValidationError):
        _validate_workload(workload)


def test_non_dictionary_workload():
    with pytest.raises(WorkloadValidationError):
        _validate_workload(None)  # type: ignore[arg-type]
