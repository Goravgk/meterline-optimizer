import json
from collections.abc import Iterator
from decimal import Decimal
from unittest.mock import MagicMock, patch

import httpx
import pytest
from django.core.cache import cache
from django.urls import reverse
from openai import APITimeoutError
from rest_framework.response import Response
from rest_framework.test import APIClient

from intake.models import (
    DAILY_BUDGET_CAP_USD,
    DailyApiSpend,
    get_utc_today,
)

VALID_WORKLOAD = {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Support Bot",
    "provider": "openai",
    "model": "gpt-4o-mini",
    "requests_per_month": 40000,
    "avg_input_tokens": 1200,
    "avg_output_tokens": 300,
    "task_type": "chat",
    "quality_req": "good_enough",
    "cached_prefix_ratio": 0.6,
    "batch_eligible_ratio": 0.0,
    "inferred_fields": [
        "avg_input_tokens",
        "avg_output_tokens",
    ],
}


@pytest.fixture(autouse=True)
def clear_throttle_cache() -> Iterator[None]:
    """Prevent throttle counters from leaking across tests."""
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def intake_url() -> str:
    return reverse("intake:parse")


def build_mock_completion(
    content: str,
    prompt_tokens: int = 1000,
    completion_tokens: int = 500,
    finish_reason: str = "stop",
) -> MagicMock:
    """Construct a realistic OpenAI ChatCompletion mock."""
    choice = MagicMock()
    choice.finish_reason = finish_reason
    choice.message.content = content

    usage = MagicMock()
    usage.prompt_tokens = prompt_tokens
    usage.completion_tokens = completion_tokens
    usage.total_tokens = prompt_tokens + completion_tokens

    completion = MagicMock()
    completion.choices = [choice]
    completion.usage = usage

    return completion


def post_valid_workload(
    api_client: APIClient,
    intake_url: str,
    description: str = "Support bot workload.",
) -> Response:
    """Submit a standard valid workload request."""
    return api_client.post(
        intake_url,
        {"description": description},
        format="json",
    )

@pytest.mark.django_db
@patch("intake.services.llm.get_openai_client")
def test_valid_extraction_and_budget_settlement(
    mock_get_client: MagicMock,
    api_client: APIClient,
    intake_url: str,
) -> None:
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.chat.completions.create.return_value = build_mock_completion(
        content=json.dumps({"lines": [VALID_WORKLOAD]}),
        prompt_tokens=1000,
        completion_tokens=500,
    )

    response = post_valid_workload(
        api_client,
        intake_url,
        "We run a Support Bot on gpt-4o-mini handling 40k chats/mo.",
    )

    assert response.status_code == 200
    body = response.json()
    assert body["fallback"] is False
    assert body["reason"] is None
    assert len(body["lines"]) == 1
    assert body["lines"][0]["name"] == "Support Bot"
    assert body["lines"][0]["inferred_fields"] == [
        "avg_input_tokens",
        "avg_output_tokens",
    ]

    record = DailyApiSpend.get_today_record()
    assert record.total_spend_usd == Decimal("0.000450")
    assert record.reserved_usd == Decimal("0.000000")
    assert record.request_count == 1

@pytest.mark.django_db
@patch("intake.services.llm.get_openai_client")
def test_invalid_schema_fallback(
    mock_get_client: MagicMock,
    api_client: APIClient,
    intake_url: str,
) -> None:
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    invalid_payload = json.dumps(
        {
            "lines": [
                {
                    "name": "Broken Bot",
                    "provider": "unsupported_vendor",
                }
            ]
        }
    )

    mock_client.chat.completions.create.return_value = build_mock_completion(
        content=invalid_payload
    )

    response = post_valid_workload(
        api_client,
        intake_url,
        "Parse my workload description.",
    )

    assert response.status_code == 200
    assert response.json() == {
        "fallback": True,
        "reason": "parse_failed",
        "lines": [],
    }

    record = DailyApiSpend.get_today_record()
    assert record.total_spend_usd == Decimal("0.000450")
    assert record.reserved_usd == Decimal("0.000000")


@pytest.mark.django_db
@patch("intake.services.llm.get_openai_client")
def test_malformed_json_fallback(
    mock_get_client: MagicMock,
    api_client: APIClient,
    intake_url: str,
) -> None:
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.chat.completions.create.return_value = build_mock_completion(
        content='{"lines": [invalid JSON'
    )

    response = post_valid_workload(
        api_client,
        intake_url,
        "Parse my workload description.",
    )

    assert response.status_code == 200
    assert response.json() == {
        "fallback": True,
        "reason": "parse_failed",
        "lines": [],
    }

    record = DailyApiSpend.get_today_record()
    assert record.total_spend_usd == Decimal("0.000000")
    assert record.reserved_usd == Decimal("0.010000")

@pytest.mark.django_db
@patch("intake.services.llm.get_openai_client")
def test_openai_timeout_fallback(
    mock_get_client: MagicMock,
    api_client: APIClient,
    intake_url: str,
) -> None:
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    dummy_request = httpx.Request("POST", "https://openai.com")
    mock_client.chat.completions.create.side_effect = APITimeoutError(
        request=dummy_request
    )

    response = post_valid_workload(
        api_client,
        intake_url,
        "Parse my workload description.",
    )

    assert response.status_code == 200
    assert response.json() == {
        "fallback": True,
        "reason": "parse_failed",
        "lines": [],
    }

    record = DailyApiSpend.get_today_record()
    assert record.total_spend_usd == Decimal("0.000000")
    assert record.reserved_usd == Decimal("0.010000")


@pytest.mark.django_db
@patch("intake.services.llm.get_openai_client")
def test_daily_budget_cap_enforcement(
    mock_get_client: MagicMock,
    api_client: APIClient,
    intake_url: str,
) -> None:
    DailyApiSpend.objects.create(
        date=get_utc_today(),
        total_spend_usd=DAILY_BUDGET_CAP_USD,
        reserved_usd=Decimal("0.000000"),
        request_count=100,
    )

    response = post_valid_workload(
        api_client,
        intake_url,
        "Parse my workload description.",
    )

    assert response.status_code == 200
    assert response.json() == {
        "fallback": True,
        "reason": "daily_budget_cap",
        "lines": [],
    }

    mock_get_client.assert_not_called()


@pytest.mark.django_db
@patch("intake.services.llm.get_openai_client")
def test_description_exceeds_max_length_returns_400(
    mock_get_client: MagicMock,
    api_client: APIClient,
    intake_url: str,
) -> None:
    oversized_description = "x" * 1501

    response = api_client.post(
        intake_url,
        {"description": oversized_description},
        format="json",
    )

    assert response.status_code == 400
    assert "description" in response.json()
    mock_get_client.assert_not_called()


@pytest.mark.django_db
@patch("intake.services.llm.get_openai_client")
def test_ip_rate_limit_enforced_at_10_per_hour(
    mock_get_client: MagicMock,
    api_client: APIClient,
    intake_url: str,
) -> None:
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.chat.completions.create.return_value = build_mock_completion(
        content=json.dumps({"lines": [VALID_WORKLOAD]})
    )

    client_ip = "203.0.113.42"

    for _ in range(10):
        response = api_client.post(
            intake_url,
            {"description": "Support bot workload."},
            format="json",
            REMOTE_ADDR=client_ip,
        )
        assert response.status_code == 200

    blocked = api_client.post(
        intake_url,
        {"description": "Support bot workload."},
        format="json",
        REMOTE_ADDR=client_ip,
    )
    assert blocked.status_code == 429
    assert mock_client.chat.completions.create.call_count == 10
