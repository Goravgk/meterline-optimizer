## Day 1 — 2026-12-15
**Hours worked:** 1.5
**Shipped today:** Initialized React (Vite + Tailwind CSS) and Django REST Framework monorepo with local SQLite, configured root `.gitignore`, `requirements.txt`, and GitHub Actions CI (`ruff`, `mypy`, `pytest`), defined the shared snake_case JSON data contract, created `PRICING_SOURCES.md` and `pricing_data.json` for OpenAI, Anthropic, Google, Mistral, DeepSeek, and Z.ai, and sent outreach DMs for developer interviews.
**Learned:** Locking in a shared snake_case JSON schema and normalized pricing catalog early prevents field mismatches between Django and React, while keeping the cost engine strictly deterministic Python code.
**Stuck on:** Still need to add hosted open-weight model pricing (Groq) to `pricing_data.json` and `PRICING_SOURCES.md`, plus complete `MODEL_TIERS.md` with public benchmark links.
**Tomorrow:** Add Groq pricing and `MODEL_TIERS.md`, implement the sequential deterministic cost engine (`cost_engine.py`) with 8+ `pytest` unit tests, and conduct Customer Interview #1.

## Day 2 — 2026-12-16
**Hours worked:** 2.0
**Shipped today:** Built the sequential deterministic cost engine (`cost_engine.py`) using exact `Decimal` arithmetic across 6 non-overlapping optimization levers (baseline, downgrade, prompt caching, batch pricing, non-batch traffic routing, and Meterline 20% discount), added top-3 model alternatives and savings threshold classification (`under_50`, `standard`, `over_1000`), and wrote 107 passing `pytest` unit tests covering pricing/workload validation, edge cases, and pipeline invariants.
**Learned:** Applying levers sequentially on intermediate post-lever spend prevents double-counting, and falling back to standard input rates when `cache_write_pricing_verified` is false keeps savings estimates conservative and defensible.
**Stuck on:** None—all 107 unit tests are green; just need to verify `ruff` and `mypy` passes on the final commit before merging `feat/cost-engine` to `main`.
**Tomorrow:** Build the Django REST API endpoints to expose the cost optimization engine, connect workload intake validation, and begin integrating the React frontend calculator UI.

## Day 3 — 2026-12-18
**Hours worked:** 2.5
**Shipped today:** Built the plain-English AI intake endpoint (`POST /api/intake/parse/`) using `gpt-4o-mini` (`8.0s` timeout, `max_retries=0`) with strict Pydantic `WorkloadLineSchema` validation, implemented `DailyApiSpend` and `DailyApiReservation` with row-level `select_for_update()` locking and a `$4.80` UTC daily budget cap (`$0.20` safety buffer below `$5.00`), added trusted-proxy `IntakeIPThrottle` (`10/hour` per IP with SHA-256 hashed keys), enforced `1,500`-character input limits (`HTTP 400`) and zero-crash `HTTP 200` fallbacks (`daily_budget_cap` / `parse_failed`), registered read-only admin views, created `PROMPTS.md`, and wrote 7 passing `pytest` tests.
**Learned:** Using a two-phase budget reservation lifecycle (`reserve_budget` -> `mark_started` -> `complete` / `release`) with row-level database locks prevents concurrent requests from racing past the daily spend cap while keeping unsettled in-flight calls safely accounted for during provider timeouts.
**Stuck on:** None—all 7 intake `pytest` tests and guardrails are passing; ready to merge `feat/ai-intake-guardrails` to `main`.
**Tomorrow:** Expose the deterministic cost engine via Django REST API endpoints and connect the React workload intake and savings calculator UI.

## Day 4 — 2026-12-19
**Hours worked:** 2.5
**Shipped today:** Built the mobile-first, accessible React 18 + Tailwind CSS frontend (`feat/day-4-frontend-ui`) with zero external UI libraries, implemented persistent `localStorage` workload management (`useWorkloads`, `workloadStorage`) with strict schema/enum validation and fresh local UUID generation, wired plain-English AI intake (`POST /api/intake/parse/`) with `FallbackBanner` manual mode, inline `"Inferred — verify"` badges on `inferred_fields`, and a mandatory per-workload review gate before calculation, and built the results dashboard (`HeadlineMetrics`, pure-CSS horizontal stacked `LeverBreakdownChart`, `WorkloadBreakdownCards`, `TopModelsTable`, and tiered `ConditionalLeadCTA` for `>$1,000`, `$50–$1,000`, and `<$50` monthly savings).
**Learned:** Lifting workload state into `App.jsx` as a single source of truth keeps AI-parsed lines, manual edits, and `localStorage` synchronized without stale duplicates, while requiring explicit human verification of AI-estimated fields prevents silent LLM inference errors from skewing deterministic cost calculations. Enforcing semantic landmarks, `useId()` label pairs, `aria-live` status announcements, and high-contrast Tailwind tokens (`gray-950`, `blue-800`, `emerald-950`, `amber-950`) guarantees WCAG AA compliance out of the box.
**Stuck on:** None—`npm run build` passes cleanly and all Day 4 UI flows are ready to merge from `feat/frontend-ui` into `main`.
**Tomorrow:** Wire the Django REST API endpoints for `/api/savings/calculate/` and `/api/leads/capture/` to the React frontend, run end-to-end integration tests and Lighthouse audits, and complete customer discovery interviews.
