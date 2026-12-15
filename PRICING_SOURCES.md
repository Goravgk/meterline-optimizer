
# Pricing Sources

## DeepSeek

Source: https://api-docs.deepseek.com/quick_start/pricing

All prices are USD per 1 million tokens.

### Pricing methodology

- Standard peak pricing is used as the default.
- DeepSeek off-peak pricing is 50% lower than peak pricing.
- Input uses the standard cache-miss rate.
- Cache reads use the published cache-hit rate.
- Cache writes use the standard cache-miss rate.
- No additional cache-write surcharge is assumed.
- Batch discounts are set to 0.0 because no verified
  batch discount was supplied.

### Models

| Model | Input | Output | Cache Read |
|---|---:|---:|---:|
| deepseek-flash | 0.30 | 1.20 | 0.006 |
| deepseek-v4-pro | 1.32 | 3.96 | 0.044 |
| deepseek-v4 | Pending verification | Pending | Pending |

### Notes

The deepseek-v4 model is a placeholder and must not be
used for cost calculations until official pricing is verified.



## Mistral

Official source:
https://docs.mistral.ai/inference/pricing

Model: mistral-large-4

- Input: $0.70 / MTok
- Cached input: $0.07 / MTok
- Output: $2.10 / MTok

Cache-write pricing: Not independently published.
Batch discount: Not established.

## Z.ai

Official source:
https://docs.z.ai/guides/overview/pricing

Models:
- glm-5.4
- glm-5.3

- Input: $1.40 / MTok
- Cached input: $0.26 / MTok
- Output: $4.40 / MTok

Cache-write pricing: Not independently published.
Batch discount: Not established.

All prices are USD per 1 million tokens.
Unverified pricing fields must not be treated as
confirmed provider rates.



## Google Gemini

Official source:
https://ai.google.dev/gemini-api/docs/pricing

All prices are USD per 1 million tokens.

Models included:
- gemini-4-neon
- gemini-4-hydrogen
- gemini-3.8-flash
- gemini-3.6-flash
- gemini-3.5-flash-lite
- gemini-3.1-flash-lite

Pricing methodology:
- Standard paid-tier prices are used.
- Cached input prices are recorded as cache_read.
- No cache-write surcharge is assumed.
- Batch discounts are not assumed.
- Gemini 3.8 Flash pricing changes on
  January 1, 2027.

Pricing verification:
The supplied pricing figures require confirmation
against the official Google pricing page before
being marked pricing_verified: true.



## Anthropic Claude

Official sources:
- https://platform.claude.com/docs/en/about-claude/pricing
- https://claude.com/pricing

All prices are USD per 1 million tokens.

Models:
- claude-fable-5.2
- claude-opus-5.5
- claude-sonnet-5.5
- claude-haiku-5.5

Pricing methodology:
- Standard API pricing.
- Cache reads use published cache-hit prices.
- cache_write uses 5-minute cache-write pricing.
- Anthropic Batch API provides 50% discounts
  on eligible input and output tokens.
- Haiku pricing varies for prompts above 100K tokens.

Source verification: Official Anthropic documentation.
Pricing should be checked periodically for changes.



## OpenAI

Official sources:
- https://developers.openai.com/api/docs/pricing
- https://developers.openai.com/api/docs/guides/prompt-caching
- https://developers.openai.com/api/docs/models

All prices are USD per 1 million tokens.

Pricing fields:
- input: Standard input price.
- output: Standard output price.
- cache_read: Cached input price.
- cache_write: 30-minute cache-write price.
- cache_write_12h: 12-hour cache-write price.

Pricing methodology:
- Standard API pricing is used.
- Cached input rates are recorded separately.
- Cache-write rates are total write rates, not additional fees.
- Deprecated models are retained for historical comparisons.
- Batch discounts are not assumed without verification.

Important:
Some model prices in the initial catalogue were
provided as a pricing snapshot and require
reconciliation against the current official API
pricing page before being marked verified.



---

## Groq

Official source:
https://groq.com/pricing

Official documentation:
https://console.groq.com/docs

All prices must be recorded in USD per 1 million tokens.

Pricing methodology:
- Standard input pricing is recorded as input.
- Standard output pricing is recorded as output.
- Cached input pricing is recorded as cache_read
  only when officially published.
- Cache-write pricing is recorded only when verified.
- Batch discounts are recorded only when officially published.
- Unsupported features must be marked false.

Verification status:
Pending official model-by-model pricing collection.

Do not invent model prices or assume that
all Groq models support caching or batch processing.



## Global Pricing Documentation Standards

### Currency and units
- All prices are USD per 1 million tokens (MTok).
- All token prices must be numeric.
- No currency conversion is performed in this catalogue.

### Pricing verification
Every model must document:
- Official model identifier.
- Official pricing source URL.
- Last verification date.
- Pricing verification status.
- Effective pricing date, where applicable.
- Deprecation status, where applicable.

### Missing pricing
- Unknown prices must be explicitly marked as unverified.
- Unknown prices must never be interpreted as free.
- No estimated or assumed provider prices may be
  marked as verified.

### Caching
- cache_read represents cached input token pricing.
- Cache-write durations must be documented separately.
- Cache storage charges must be distinguished from
  cache-write token charges.
- Providers without published caching prices must
  be marked as unverified.

### Batch processing
- Batch discounts must only reflect officially
  documented provider discounts.
- Discounts must only apply to eligible tokens.
- Unsupported or undocumented batch functionality
  must not be assumed.

### Pricing updates
- Pricing changes must include effective dates.
- Previous prices should be retained for historical
  cost comparisons.
- Official provider documentation takes precedence
  over third-party pricing sources.
