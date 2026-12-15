## Day 1 — 2026-12-15
**Hours worked:** 1.5
**Shipped today:** Initialized React (Vite + Tailwind CSS) and Django REST Framework monorepo with local SQLite, configured root `.gitignore`, `requirements.txt`, and GitHub Actions CI (`ruff`, `mypy`, `pytest`), defined the shared snake_case JSON data contract, created `PRICING_SOURCES.md` and `pricing_data.json` for OpenAI, Anthropic, Google, Mistral, DeepSeek, and Z.ai, and sent outreach DMs for developer interviews.
**Learned:** Locking in a shared snake_case JSON schema and normalized pricing catalog early prevents field mismatches between Django and React, while keeping the cost engine strictly deterministic Python code.
**Stuck on:** Still need to add hosted open-weight model pricing (Groq) to `pricing_data.json` and `PRICING_SOURCES.md`, plus complete `MODEL_TIERS.md` with public benchmark links.
**Tomorrow:** Add Groq pricing and `MODEL_TIERS.md`, implement the sequential deterministic cost engine (`cost_engine.py`) with 8+ `pytest` unit tests, and conduct Customer Interview #1.
