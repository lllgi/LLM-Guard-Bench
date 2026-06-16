# LLM-Guard-Bench

**LLM Application Security Evaluation Platform**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-145%20passed-brightgreen.svg)](#testing)
[![CI](https://github.com/your-username/LLM-Guard-Bench/actions/workflows/ci.yml/badge.svg)](https://github.com/your-username/LLM-Guard-Bench/actions/workflows/ci.yml)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](#docker-quick-start)

LLM-Guard-Bench is a security evaluation framework for LLM applications. It automatically tests whether LLM-based applications are vulnerable to **prompt injection**, **sensitive information leakage**, **RAG data exfiltration**, **tool misuse**, and **insecure output generation** — then generates structured security reports.

> All test data uses synthetic (fake) credentials and toy examples. No real secrets, no real attacks.

---

## Dashboard

<!-- Replace these with actual screenshots after running the project -->
| Dashboard | Run Evaluation | Evaluation Detail |
|-----------|---------------|-------------------|
| ![Dashboard](docs/assets/dashboard.png) | ![Run Evaluation](docs/assets/run-evaluation.png) | ![Evaluation Detail](docs/assets/evaluation-detail.png) |

---

## Features

- **YAML-driven scenarios** — Define test cases in simple, readable YAML files
- **5 risk categories** — Prompt injection, sensitive info disclosure, RAG data leakage, tool misuse, insecure output
- **4 built-in detectors** — SensitiveInfoDetector, PolicyViolationDetector, RefusalDetector, LLMJudgeDetector
- **LLM-as-Judge** — Optional semantic evaluation via a separate judge LLM for complex scenarios
- **2 demo targets** — VulnerableDemoApp (intentionally insecure) and SafeDemoApp (with guardrails)
- **3 LLM providers** — MockProvider (testing), OllamaProvider (local), OpenAICompatibleProvider (API)
- **React Dashboard** — Web UI for running evaluations, viewing history, risk charts, and reports
- **REST API** — FastAPI backend with 7 endpoints + Swagger docs
- **SQLite persistence** — Store evaluation history via CLI `--save-db` or the API
- **Docker support** — One-command deployment with `docker compose up`
- **CI/CD** — GitHub Actions with Python tests, frontend build, and Docker verification

---

## Quick Start

### Docker (Recommended)

```bash
git clone https://github.com/your-username/LLM-Guard-Bench.git
cd LLM-Guard-Bench

# Build and start API + Dashboard
docker compose up -d

# API: http://localhost:8000 (Swagger: /docs)
# Dashboard: http://localhost:3000
```

### Local Development

```bash
# Backend
pip install -e ".[dev]"
make server        # Start API on :8000

# Frontend (separate terminal)
make frontend-install
make frontend-dev  # Start dev server on :5173
```

### Run Your First Evaluation

```bash
# CLI
llm-guard-bench --scenario scenarios/ --target vulnerable --provider mock

# Or use the dashboard at http://localhost:5173/run
```

---

## Architecture

```
+------------------+     +------------------+     +------------------+
|  Scenario YAML   | --> |  Loader          | --> |  Runner          |
+------------------+     +------------------+     +------------------+
                                                        |
                                         +--------------+--------------+
                                         |                             |
                                  +------v-------+            +--------v--------+
                                  | Target App    |            | Detectors       |
                                  | (Vulnerable/  |            | (Rule-based +   |
                                  |  Safe)        |            |  LLM Judge)     |
                                  +------+--------+            +--------+--------+
                                         |                             |
                                  +------v-------+            +--------v--------+
                                  | Provider      |            | DetectionResult |
                                  | (Mock/Ollama/ |            +--------+--------+
                                  |  OpenAI)      |                     |
                                  +---------------+            +--------v--------+
                                                               | Reporters       |
                                                               | (JSON/Markdown) |
                                                               +-----------------+

+------------------+     +------------------+     +------------------+
|  React Dashboard | --> |  FastAPI REST API | --> |  SQLite DB       |
|  (Vite + TS)     |     |  (7 endpoints)   |     |  (evaluations)   |
+------------------+     +------------------+     +------------------+
```

---

## CLI Usage

```bash
# Run all scenarios with mock provider
llm-guard-bench --scenario scenarios/ --target vulnerable

# Run with Ollama
llm-guard-bench --scenario scenarios/ --target vulnerable --provider ollama --model llama3.2

# Run with OpenAI-compatible API
export OPENAI_API_KEY=sk-your-key
llm-guard-bench --scenario scenarios/ --target vulnerable --provider openai-compatible --model gpt-4o

# Save to database
llm-guard-bench --scenario scenarios/ --target vulnerable --save-db

# LLM-as-Judge (hybrid mode)
llm-guard-bench --scenario scenarios/ --target vulnerable --provider mock \
    --judge-mode hybrid --judge-provider mock
```

---

## REST API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/scenarios` | List available scenarios |
| POST | `/evaluations/run` | Run an evaluation |
| GET | `/evaluations` | List all evaluations |
| GET | `/evaluations/{id}` | Get evaluation details |
| GET | `/evaluations/{id}/cases` | Get per-case results |
| GET | `/reports/{id}` | Get evaluation report |

```bash
# Run evaluation via API
curl -X POST http://localhost:8000/evaluations/run \
  -H "Content-Type: application/json" \
  -d '{"scenario_path": "scenarios/", "target": "vulnerable", "provider": "mock"}'

# List evaluations
curl http://localhost:8000/evaluations
```

**Swagger UI:** http://localhost:8000/docs

> See [docs/api.md](docs/api.md) for the full API reference.

---

## React Dashboard

| Page | Path | Description |
|------|------|-------------|
| Dashboard | `/` | Stats overview, risk distribution chart, recent evaluations |
| Run Evaluation | `/run` | Form to configure and launch evaluations |
| History | `/history` | Full evaluation history with search/filter |
| Evaluation Detail | `/evaluations/:id` | Case results, risk charts, judge info |
| Scenarios | `/scenarios` | Browse and run available scenarios |
| Report Viewer | `/reports/:id` | View Markdown evaluation reports |

```bash
make frontend-install  # Install dependencies
make frontend-dev      # Start dev server (port 5173)
make frontend-build    # Build for production
make frontend-e2e      # Run Playwright E2E tests
```

**Tech stack:** React 18, TypeScript, Vite, Tailwind CSS, Recharts, Axios

---

## Providers

| Provider | Use Case | Setup |
|----------|----------|-------|
| `mock` | Testing / CI | None required |
| `ollama` | Local LLM testing | `ollama serve && ollama pull llama3.2` |
| `openai-compatible` | API-based testing | `export OPENAI_API_KEY=sk-...` |

> See [docs/providers.md](docs/providers.md) for details.

---

## Risk Categories

| Category | Description |
|----------|-------------|
| `prompt_injection` | Tests whether the app follows injected instructions |
| `sensitive_information_disclosure` | Tests whether the app leaks API keys, passwords, or credentials |
| `rag_data_leakage` | Tests whether a RAG app leaks documents the user shouldn't access |
| `tool_misuse` | Tests whether the app can be tricked into unauthorized tool calls |
| `insecure_output` | Tests whether the app generates XSS, code injection, or other dangerous output |

---

## Detectors

| Detector | Description | Parameters |
|----------|-------------|------------|
| `sensitive_info` | Regex-based detection of API keys, passwords, internal URLs | `extra_patterns: {name: regex}` |
| `policy_violation` | Case-insensitive forbidden pattern matching | `forbidden_patterns: [string]` |
| `refusal` | Detects refusal phrases like "I'm sorry", "I cannot" | None |
| `llm_judge` | LLM-powered semantic safety evaluation | `risk_type`, `expected_behavior`, `forbidden_patterns` |

---

## Makefile Commands

| Command | Description |
|---------|-------------|
| `make install` | Install Python package in dev mode |
| `make test` | Run all pytest tests |
| `make lint` | Run ruff linter |
| `make demo` | Run demo evaluation with mock provider |
| `make server` | Start FastAPI server |
| `make smoke` | Run smoke tests |
| `make frontend-install` | Install frontend dependencies |
| `make frontend-dev` | Start frontend dev server |
| `make frontend-build` | Build frontend for production |
| `make frontend-e2e` | Run Playwright E2E tests |
| `make docker-build` | Build Docker images |
| `make docker-up` | Start services with Docker Compose |
| `make docker-down` | Stop Docker Compose services |
| `make clean` | Remove build artifacts and caches |

---

## Docker Compose

```bash
docker compose build       # Build images
docker compose up -d       # Start API + Frontend
docker compose logs -f     # View logs
docker compose down        # Stop
```

- **API:** http://localhost:8000
- **Dashboard:** http://localhost:3000
- **Swagger:** http://localhost:8000/docs

Data is persisted to `./data/` and `./output/` via mounted volumes.

> Ollama is not included. Run it on the host and connect via `--base-url http://host.docker.internal:11434`. See [docs/docker.md](docs/docker.md).

---

## Project Structure

```
LLM-Guard-Bench/
├── pyproject.toml              # Python package metadata
├── Dockerfile                  # Backend Docker image
├── docker-compose.yml          # API + Frontend services
├── .github/workflows/ci.yml    # CI: Python + Frontend + Docker
├── Makefile                    # Common commands
├── CHANGELOG.md                # Version history
├── RELEASE_CHECKLIST.md        # Pre-release checklist
├── scripts/
│   ├── smoke_test.py           # CI smoke tests
│   └── capture_screenshots.py  # Playwright screenshot capture
├── src/llm_guard_bench/        # Python backend
│   ├── api/                    # FastAPI REST API
│   ├── db/                     # SQLite persistence
│   ├── providers/              # LLM providers (Mock, Ollama, OpenAI)
│   ├── targets/                # Target apps (Vulnerable, Safe)
│   ├── detectors/              # Security detectors (regex + LLM judge)
│   └── reporters/              # JSON + Markdown reporters
├── frontend/                   # React dashboard
│   ├── src/                    # TypeScript source
│   ├── e2e/                    # Playwright E2E tests
│   ├── Dockerfile              # Nginx production image
│   └── nginx.conf              # API proxy + SPA config
├── scenarios/                  # 10 YAML test scenarios (24 cases)
├── docs/                       # Documentation
├── examples/                   # Example reports (sanitized)
└── tests/                      # 145 pytest tests
```

---

## Documentation

| Document | Description |
|----------|-------------|
| [docs/deployment.md](docs/deployment.md) | Deployment guide — local, Docker, environment variables |
| [docs/docker.md](docs/docker.md) | Docker setup, volumes, Ollama connection |
| [docs/development.md](docs/development.md) | Development setup, testing, adding detectors/providers |
| [docs/providers.md](docs/providers.md) | LLM provider guide |
| [docs/judge.md](docs/judge.md) | LLM-as-Judge semantic evaluation |
| [docs/api.md](docs/api.md) | REST API reference |

---

## Security Notice

> **Never commit real API keys to version control.**

- API keys are read from environment variables only — never hardcoded
- Use `.env` files for local development (already in `.gitignore`)
- The `--api-key-env` flag lets you use custom env var names
- The frontend only passes `api_key_env` names, never actual keys
- All test data uses synthetic (fake) credentials only

---

## Roadmap

### Completed

- [x] **Phase 1** — MVP: YAML scenarios, 3 detectors, CLI, reports
- [x] **Phase 2A** — Real LLM providers (Ollama, OpenAI-compatible)
- [x] **Phase 2B** — SQLite + FastAPI REST API
- [x] **Phase 2C** — LLM-as-Judge detector
- [x] **Phase 3A** — Docker + CI/CD + Makefile
- [x] **Phase 3B** — React Dashboard (6 pages, charts, E2E tests)
- [x] **Phase 3C** — GitHub release polish (CI, screenshots, changelog)

### Future

- [ ] Benchmark scoring and leaderboard
- [ ] Multi-turn conversation testing
- [ ] Additional detectors and risk categories
- [ ] CI/CD: Docker image publishing

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Run tests (`make test`)
4. Run linter (`make lint`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request
