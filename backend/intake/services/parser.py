from decimal import Decimal, ROUND_HALF_UP
from typing import Any
from intake.schemas import WorkloadLineSchema
from intake.services.llm import extract_workloads

from intake.services.guardrails import (
    reserve_intake_budget,
    start_intake_execution,
    complete_intake_execution,
    release_intake_reservation,
)


MAX_DESCRIPTION_LENGTH = 1500

MILLION = Decimal("1000000")

OPENAI_INPUT_PRICE_PER_MILLION = Decimal("0.15")

OPENAI_OUTPUT_PRICE_PER_MILLION = Decimal("0.60")


def fallback_response(reason: str) -> dict[str, Any]:
    """Return a consistent graceful fallback response."""

    return {
        "fallback": True,
        "reason": reason,
        "lines": [],
    }


def success_response(
    lines: list[dict[str, Any]],
) -> dict[str, Any]:
    """Return a successful extraction response."""

    return {
        "fallback": False,
        "reason": None,
        "lines": lines,
    }


def calculate_openai_cost(
    input_tokens: int,
    output_tokens: int,
) -> Decimal:
    """
    Calculate estimated OpenAI API cost.

    Uses separate input and output token pricing.
    """

    if input_tokens < 0 or output_tokens < 0:
        raise ValueError(
            "Token counts cannot be negative."
        )

    input_cost = (
        Decimal(input_tokens)
        * OPENAI_INPUT_PRICE_PER_MILLION
        / MILLION
    )

    output_cost = (
        Decimal(output_tokens)
        * OPENAI_OUTPUT_PRICE_PER_MILLION
        / MILLION
    )

    return (input_cost + output_cost).quantize(
        Decimal("0.000001"),
        rounding=ROUND_HALF_UP,
    )


def validate_extracted_lines(
    raw_data: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Validate extracted workloads using Pydantic.

    Rejects unexpected top-level fields and invalid
    individual workload objects.
    """

    if set(raw_data.keys()) != {"lines"}:
        raise ValueError(
            "LLM response contains unexpected top-level fields."
        )

    raw_lines = raw_data["lines"]

    if not isinstance(raw_lines, list):
        raise ValueError(
            "LLM response must contain a lines list."
        )

    validated_lines = []

    for raw_line in raw_lines:

        if not isinstance(raw_line, dict):
            raise ValueError(
                "Each workload must be a JSON object."
            )

        validated_line = WorkloadLineSchema.model_validate(
            raw_line
        )

        validated_lines.append(
            validated_line.model_dump(mode="json")
        )

    return validated_lines

def parse_intake_description(
    description: str,
) -> dict[str, Any]:
    """
    Parse a plain-English AI workload description.

    Workflow:

    1. Validate description.
    2. Reserve daily API budget.
    3. Start reservation.
    4. Call OpenAI.
    5. Calculate token-based cost.
    6. Complete budget reservation.
    7. Validate extracted workloads.
    8. Return success or graceful fallback.

    HTTP-level validation is handled in views.py.
    """

    if not isinstance(description, str):
        return fallback_response("parse_failed")

    description = description.strip()

    if not description:
        return fallback_response("parse_failed")

    if len(description) > MAX_DESCRIPTION_LENGTH:
        return fallback_response("parse_failed")

    try:
        reservation = reserve_intake_budget()

    except Exception:
        return fallback_response("parse_failed")

    if reservation is None:
        return fallback_response("daily_budget_cap")

    started = False
    settled = False

    try:

        start_intake_execution(reservation)

        started = True

        llm_result = extract_workloads(description)

        actual_cost = calculate_openai_cost(
            input_tokens=llm_result.input_tokens,
            output_tokens=llm_result.output_tokens,
        )

        complete_intake_execution(
            reservation,
            actual_cost_usd=actual_cost,
        )

        settled = True

        validated_lines = validate_extracted_lines(
            llm_result.data
        )

        return success_response(validated_lines)

    except Exception:
        return fallback_response("parse_failed")

    finally:
        if not settled and not started:
                try:
                    release_intake_reservation(
                        reservation,
                        execution_stopped=False,
                    )
                except Exception:
                    pass