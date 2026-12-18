import json
import os
from dataclasses import dataclass
from typing import Any

from openai import OpenAI

OPENAI_MODEL = "gpt-4o-mini"

LLM_TIMEOUT_SECONDS = 8.0

MAX_OUTPUT_TOKENS = 2500


@dataclass(frozen=True)
class LLMExtractionResult:
    """
    Structured result returned by the LLM service.

    Includes parsed JSON and actual token usage.
    """

    data: dict[str, Any]
    input_tokens: int
    output_tokens: int
    total_tokens: int


INTAKE_SYSTEM_PROMPT = """
You are an AI workload extraction assistant.

Convert plain-English descriptions into structured JSON.

Return ONLY valid JSON.

Required JSON structure:

{
    "lines": [
        {
            "id": "uuid-string",
            "name": "Support Bot",
            "provider": "openai",
            "model": "gpt-4o-mini",
            "requests_per_month": 40000,
            "avg_input_tokens": 1200,
            "avg_output_tokens": 300,
            "task_type": "chat",
            "quality_req": "good_enough",
            "cached_prefix_ratio": 0.0,
            "batch_eligible_ratio": 0.0,
            "inferred_fields": []
        }
    ]
}

RULES:

1. Extract all identifiable AI workloads.

2. Preserve explicitly provided numerical values.

3. Estimate missing numerical values reasonably
   based on the workload description.

4. Record ONLY inferred numeric fields in inferred_fields, restricted to:
   requests_per_month, avg_input_tokens, avg_output_tokens,
   cached_prefix_ratio, batch_eligible_ratio.

5. Infer provider, model, task_type, and quality_req according to
   documented defaults, but never include them in inferred_fields.

6. Never include id or name in inferred_fields.
   The backend normalizes missing or invalid UUIDs.

7. Use exact snake_case field names.

8. Supported providers:
   openai, anthropic, google, mistral, deepseek, groq.

9. Supported task types:
   chat, classification, summarisation, code, rag, agentic.

10. Supported quality requirements:
    frontier, good_enough, cheapest.

11. cached_prefix_ratio and batch_eligible_ratio
    must be between 0.0 and 1.0.

12. Do not invent exact user-provided figures.

13. If no identifiable AI workload exists,
    return {"lines": []}.

14. Do not return Markdown, explanations,
    comments or additional JSON properties.
"""

def get_openai_client() -> OpenAI:
    """
    Create an OpenAI client.

    Uses environment-based API key configuration.
    Automatic retries are disabled to keep timeout behavior
    predictable.
    """

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY environment variable is missing."
        )

    return OpenAI(
        api_key=api_key,
        timeout=LLM_TIMEOUT_SECONDS,
        max_retries=0,
    )


def extract_workloads(
    description: str,
) -> LLMExtractionResult:
    """
    Extract AI workloads from a plain-English description.

    Returns:
        LLMExtractionResult containing:
            - Parsed JSON dictionary
            - Input token count
            - Output token count
            - Total token count

    Raises:
        ValueError: Invalid input or malformed response.
        RuntimeError: Missing API configuration.
        OpenAI API exceptions: Provider or timeout failures.

    Pydantic validation is handled separately
    by intake/services/parser.py.
    """

    if not isinstance(description, str):
        raise ValueError(
            "Description must be a string."
        )

    description = description.strip()

    if not description:
        raise ValueError(
            "Description cannot be empty."
        )

    client = get_openai_client()

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "system",
                "content": INTAKE_SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": description,
            },
        ],
        response_format={
            "type": "json_object",
        },
        temperature=0.2,
        max_completion_tokens=MAX_OUTPUT_TOKENS,
    )

    if not response.choices:
        raise ValueError(
            "OpenAI returned no completion choices."
        )

    choice = response.choices[0]

    if choice.finish_reason == "length":
        raise ValueError(
            "LLM response was truncated."
        )

    if choice.finish_reason != "stop":
        raise ValueError(
            "LLM did not complete the response successfully."
        )

    content = choice.message.content

    if not content:
        raise ValueError(
            "OpenAI returned an empty response."
        )

    try:
        parsed_response = json.loads(content)

    except json.JSONDecodeError as exc:
        raise ValueError(
            "OpenAI returned malformed JSON."
        ) from exc

    if not isinstance(parsed_response, dict):
        raise ValueError(
            "LLM response must be a JSON object."
        )

    if response.usage is None:
        raise ValueError(
            "OpenAI did not return token usage information."
        )

    input_tokens = response.usage.prompt_tokens or 0

    output_tokens = response.usage.completion_tokens or 0

    if input_tokens < 0 or output_tokens < 0:
        raise ValueError(
            "LLM returned invalid token usage."
        )

    total_tokens = (
        response.usage.total_tokens
        if response.usage.total_tokens is not None
        else input_tokens + output_tokens
    )

    if total_tokens < 0:
        raise ValueError(
            "LLM returned invalid total token usage."
        )

    return LLMExtractionResult(
        data=parsed_response,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=total_tokens,
    )
