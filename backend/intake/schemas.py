import uuid
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


Provider = Literal[
    "openai",
    "anthropic",
    "google",
    "mistral",
    "deepseek",
    "groq",
]

TaskType = Literal[
    "chat",
    "classification",
    "summarisation",
    "code",
    "rag",
    "agentic",
]

QualityRequirement = Literal[
    "frontier",
    "good_enough",
    "cheapest",
]


InferredField = Literal[
    "name",
    "provider",
    "model",
    "requests_per_month",
    "avg_input_tokens",
    "avg_output_tokens",
    "task_type",
    "quality_req",
    "cached_prefix_ratio",
    "batch_eligible_ratio",
]


class WorkloadLineSchema(BaseModel):
    """
    Validated workload representation.

    Used for plain-English AI intake extraction.

    All field names follow the shared snake_case contract.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
    )

    name: str = Field(
        min_length=1,
        max_length=100,
    )

    provider: Provider

    model: str = Field(
        min_length=1,
        max_length=100,
    )

    requests_per_month: int = Field(
        gt=0,
    )

    avg_input_tokens: int = Field(
        gt=0,
    )

    avg_output_tokens: int = Field(
        gt=0,
    )

    task_type: TaskType

    quality_req: QualityRequirement

    cached_prefix_ratio: float = Field(
        ge=0.0,
        le=1.0,
    )

    batch_eligible_ratio: float = Field(
        ge=0.0,
        le=1.0,
    )

    inferred_fields: list[InferredField] = Field(
        default_factory=list,
    )


    @field_validator("id", mode="before")
    @classmethod
    def validate_uuid(cls, value: object) -> str:
        """
        Normalize valid UUIDs.

        Generate a new UUID for missing, empty,
        or invalid LLM-generated identifiers.
        """

        if not isinstance(value, str) or not value.strip():
            return str(uuid.uuid4())

        try:
            return str(uuid.UUID(value))
        except (ValueError, AttributeError):
            return str(uuid.uuid4())


    @field_validator("name", "model")
    @classmethod
    def validate_non_empty_strings(
        cls,
        value: str,
    ) -> str:
        """Reject empty name and model values."""

        value = value.strip()

        if not value:
            raise ValueError(
                "Value cannot be empty."
            )

        return value


class LLMExtractionResultSchema(BaseModel):
    """
    Structured output expected from the LLM.

    The LLM is responsible only for workload extraction.
    Fallback decisions remain under Django control.
    """

    model_config = ConfigDict(
        extra="forbid",
    )

    lines: list[WorkloadLineSchema] = Field(
        default_factory=list,
    )


class IntakeParseResponseSchema(BaseModel):
    """
    Standardized response returned by the Django API.

    Backend controls fallback and reason fields.
    """

    model_config = ConfigDict(
        extra="forbid",
    )

    fallback: bool = False

    reason: Literal[
        "daily_budget_cap",
        "parse_failed",
    ] | None = None

    lines: list[WorkloadLineSchema] = Field(
        default_factory=list,
    )
