# LLM Prompts & Schema Documentation

## 1. Plain-English Workload Intake (`POST /api/intake/parse/`)

### Model & Runtime Configuration
- **Provider & Model**: OpenAI `gpt-4o-mini`
- **API Parameters**: `temperature=0.2`, `max_completion_tokens=2500`, `response_format={"type": "json_object"}`
- **Latency & Retry Guardrails**: `timeout=8.0s`, `max_retries=0` (fail-fast so timeouts trigger immediate manual-form fallback without blocking the user)

---

### Full System Prompt (`backend/intake/services/llm.py`)

```text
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
            "inferred_fields":
        }
    ]
}

RULES:

1. Extract all identifiable AI workloads.

2. Preserve explicitly provided numerical values.

3. Estimate missing numerical values reasonably
   based on the workload description.

4. Record every inferred field in inferred_fields.

5. Infer provider, model, task_type and quality_req
   only according to documented defaults.

6. Never include id in inferred_fields.
   The backend generates and validates UUIDs.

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
    return {"lines":}.

14. Do not return Markdown, explanations,
    comments or additional JSON properties.
```

---

### Output Schema (`backend/intake/schemas.py`)

Every LLM response is validated server-side with Pydantic (`extra="forbid"`) before returning to the frontend:

```json
{
  "fallback": false,
  "reason": null,
  "lines": [
    {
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
      "inferred_fields": ["avg_input_tokens", "avg_output_tokens"]
    }
  ]
}
```

#### Field Constraints (`WorkloadLineSchema`)
- `id`: `UUIDv4` string. The backend normalizes missing or invalid UUIDs using `uuid.uuid4()` rather than relying on the LLM to produce valid identifiers.
- `name`: `string` (`1..100` chars)
- `provider`: `"openai" | "anthropic" | "google" | "mistral" | "deepseek" | "groq"`
- `model`: `string` (`1..100` chars)
- `requests_per_month`: `integer > 0`
- `avg_input_tokens`: `integer > 0`
- `avg_output_tokens`: `integer > 0`
- `task_type`: `"chat" | "classification" | "summarisation" | "code" | "rag" | "agentic"`
- `quality_req`: `"frontier" | "good_enough" | "cheapest"`
- `cached_prefix_ratio`: `float` (`0.0..1.0`)
- `batch_eligible_ratio`: `float` (`0.0..1.0`)
- `inferred_fields`: List of inferred numeric field names, restricted to:
  `requests_per_month`, `avg_input_tokens`, `avg_output_tokens`,
  `cached_prefix_ratio`, `batch_eligible_ratio`.

---

### Why I Wrote It This Way
1. **Strict `snake_case` alignment across Django & React**: Eliminates key-remapping layers between the LLM output, Pydantic validation, DRF serializers, and the React workload form.
2. **Explicit `inferred_fields` tracking**: Because token counts, monthly volume, and caching/batch ratios are the hardest numbers for users to estimate, the prompt instructs the LLM to flag every guessed numeric field so the UI can visually highlight inferred values for user review before running the deterministic cost engine.
3. **Top-level `{"lines": [...]}` wrapper**: OpenAI's `response_format={"type": "json_object"}` requires a root JSON object rather than a bare array, and wrapping in `"lines"` naturally supports multi-pipeline descriptions (e.g., a support chatbot + a nightly batch classifier) in a single pass.
4. **Backend UUID normalization**: LLMs frequently emit placeholder strings like `"uuid-string"` or malformed UUIDs. Rather than failing the entire extraction on a bad ID, a Pydantic `@field_validator("id", mode="before")` normalizes valid UUIDs and replaces missing or invalid ones with a server-generated `uuid.uuid4()`.

---

### Iterations & What Tried That Didn't Work
1. **Returning a bare JSON array (`[...]`)**: Early versions asked the model to output a top-level list of workload objects. This failed intermittently with `response_format={"type": "json_object"}` (which enforces a root object) and occasionally wrapped the array inside unpredictable keys like `"workloads"` or `"items"`. Wrapping in `{"lines": [...]}` and checking `set(raw_data.keys()) == {"lines"}` resolved all key-drift errors.
2. **Letting the LLM omit missing fields instead of estimating + flagging**: In an early draft, the prompt told the model to leave unknown token counts as `null`. That forced extra client-side default-filling logic and broke strict integer validation. Switching to *"estimate realistic defaults and record the field name in `inferred_fields`"* gave users immediate, editable baseline numbers while preserving transparency about what was guessed vs. user-supplied.
3. **Using `max_tokens` instead of `max_completion_tokens` and allowing SDK retries**: Default OpenAI SDK retries (`max_retries=2`) turned an 8-second timeout into a 24+ second hang when the API stalled. Setting `max_retries=0` alongside `timeout=8.0` and `max_completion_tokens=2500` guaranteed bounded latency and clean fallback to `{"fallback": true, "reason": "parse_failed", "lines": []}`.
4. **Vague prompts without workload descriptions**: Inputs like *"hello"* or *"test"* initially caused the model to hallucinate a dummy `"Support Bot"` line. Adding Rule 13 (`If no identifiable AI workload exists, return {"lines": []}`) eliminated false-positive extractions on non-workload text.

---

## 2. API Abuse Prevention & Budget Guardrails

### Request Limits

- Maximum description length: 1,500 characters.
- IP rate limit: 10 requests per hour.
- Client IP extraction uses `REMOTE_ADDR` and trusted-proxy-aware `X-Forwarded-For`.
- Untrusted forwarded headers are ignored.

### Daily API Budget

- Operational daily cap: $4.80.
- Hard spending ceiling target: $5.00.
- Budget is tracked in PostgreSQL using `DailyApiSpend`.
- Reservations are created before LLM execution.
- Actual provider spending is recorded after execution.
- Unstarted expired reservations are automatically reclaimed.
- Requests are rejected from LLM execution when the available budget is exhausted.

### Graceful Fallback Responses

Budget exhausted:

```json
{
  "fallback": true,
  "reason": "daily_budget_cap",
  "lines": []
}
```

Parsing failure, timeout, or validation failure:

```json
{
  "fallback": true,
  "reason": "parse_failed",
  "lines": []
}
```

### Testing

The intake test suite covers:

1. Valid extraction and spending settlement.
2. Invalid Pydantic schema fallback.
3. Malformed JSON fallback.
4. OpenAI timeout fallback.
5. Daily budget cap enforcement.
6. Description length validation.
7. IP rate limiting.

---
