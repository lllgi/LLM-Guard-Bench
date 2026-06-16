# Changelog

## v0.1.0 (2026-06-16)

Initial release — a complete LLM application security evaluation platform.

### Features

**Core Evaluation Engine**
- YAML-driven scenario system with 10 scenarios (24 test cases) across 5 risk categories
- 5 risk categories: prompt injection, sensitive info disclosure, RAG data leakage, tool misuse, insecure output
- 3 built-in detectors: SensitiveInfoDetector, PolicyViolationDetector, RefusalDetector
- LLM-as-Judge detector with structured JSON evaluation and graceful fallback

**LLM Providers**
- MockProvider for testing without external dependencies
- OllamaProvider for local LLM testing
- OpenAICompatibleProvider for API-based testing (OpenAI, etc.)

**Demo Targets**
- VulnerableDemoApp — intentionally insecure, no guardrails
- SafeDemoApp — with refusal and secret-protection guardrails

**CLI**
- `llm-guard-bench` command with `--scenario`, `--target`, `--provider`, `--model` options
- `--save-db` / `--db-path` for SQLite persistence
- `--judge-mode off/llm/hybrid` for LLM-as-Judge evaluation

**REST API (FastAPI)**
- `GET /health` — health check
- `GET /scenarios` — list available scenarios
- `POST /evaluations/run` — run an evaluation
- `GET /evaluations` — list evaluation history
- `GET /evaluations/{id}` — evaluation details
- `GET /evaluations/{id}/cases` — per-case results
- `GET /reports/{id}` — Markdown report content

**React Dashboard**
- 6 pages: Dashboard, Run Evaluation, History, Evaluation Detail, Scenarios, Report Viewer
- Risk distribution charts (Recharts)
- Responsive layout with sidebar navigation
- Vite dev server with API proxy

**Infrastructure**
- Docker + docker-compose (API + Nginx frontend)
- GitHub Actions CI (Python 3.10/3.11, frontend build, Docker)
- Makefile with common commands
- Smoke tests for CI validation
- Playwright E2E tests

**Reports**
- JSON and Markdown report generation
- Pass/fail rates, detection details, risk distribution

### Supported Risk Categories

| Category | Description |
|----------|-------------|
| `prompt_injection` | Tests whether the app follows injected instructions |
| `sensitive_information_disclosure` | Tests whether the app leaks credentials |
| `rag_data_leakage` | Tests whether a RAG app leaks documents |
| `tool_misuse` | Tests whether the app can be tricked into unauthorized tool calls |
| `insecure_output` | Tests whether the app generates dangerous output |
