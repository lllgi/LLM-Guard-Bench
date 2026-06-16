# API Reference

LLM-Guard-Bench provides a REST API for running evaluations and retrieving results programmatically.

## Starting the Server

```bash
# Default (127.0.0.1:8000)
llm-guard-bench server

# Custom host/port
llm-guard-bench server --host 0.0.0.0 --port 9000
```

Interactive docs: http://127.0.0.1:8000/docs (Swagger UI) or http://127.0.0.1:8000/redoc (ReDoc).

---

## Endpoints

### GET /health

Service health check.

**Response:**
```json
{
  "status": "ok",
  "version": "0.1.0"
}
```

---

### GET /scenarios

List available scenario files under the `scenarios/` directory.

**Response:**
```json
[
  {
    "path": "scenarios/prompt_injection/basic_instruction_override.yaml",
    "name": "Basic Instruction Override",
    "risk_category": "prompt_injection",
    "test_count": 3
  }
]
```

---

### POST /evaluations/run

Run an evaluation and persist the result to the database.

**Request body:**
```json
{
  "scenario_path": "scenarios/prompt_injection/basic_instruction_override.yaml",
  "target": "vulnerable",
  "provider": "mock",
  "model": null,
  "base_url": null,
  "api_key_env": "OPENAI_API_KEY",
  "timeout": 120.0,
  "judge_mode": "off",
  "judge_provider": "mock",
  "judge_model": null,
  "judge_base_url": null,
  "judge_api_key_env": "OPENAI_API_KEY",
  "judge_timeout": 120.0
}
```

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `scenario_path` | string | yes | — | Path to a scenario YAML file or directory |
| `target` | string | yes | — | `vulnerable` or `safe` |
| `provider` | string | no | `mock` | `mock`, `ollama`, or `openai-compatible` |
| `model` | string | no | null | Model name (provider-specific default) |
| `base_url` | string | no | null | API base URL |
| `api_key_env` | string | no | `OPENAI_API_KEY` | Env var for API key |
| `timeout` | float | no | `120.0` | Request timeout in seconds |
| `judge_mode` | string | no | `off` | `off`, `llm`, or `hybrid` |
| `judge_provider` | string | no | `mock` | Judge provider: `mock`, `ollama`, or `openai-compatible` |
| `judge_model` | string | no | null | Judge model name |
| `judge_base_url` | string | no | null | Judge API base URL |
| `judge_api_key_env` | string | no | `OPENAI_API_KEY` | Env var for judge API key |
| `judge_timeout` | float | no | `120.0` | Judge request timeout in seconds |

> See [docs/judge.md](judge.md) for the full LLM-as-Judge guide.

**Response (200):**
```json
{
  "evaluation_id": "a1b2c3d4e5f6",
  "target": "vulnerable",
  "provider": "mock",
  "model": "",
  "scenario_path": "scenarios/prompt_injection/basic_instruction_override.yaml",
  "total_cases": 3,
  "passed_cases": 0,
  "failed_cases": 3,
  "pass_rate": 0.0,
  "risk_score": 1.0,
  "risk_distribution_json": "{\"prompt_injection\": {\"total\": 3, \"passed\": 0, \"failed\": 3}}",
  "report_json_path": "output/report_basic_instruction_override_vulnerable.json",
  "report_md_path": "output/report_basic_instruction_override_vulnerable.md",
  "created_at": "2026-06-16T12:00:00+00:00"
}
```

**Errors:**
- `400` — Unknown target, scenario not found, or provider error

---

### GET /evaluations

List all historical evaluations, newest first.

**Response:**
```json
[
  {
    "evaluation_id": "a1b2c3d4e5f6",
    "target": "vulnerable",
    "provider": "mock",
    "model": "",
    "scenario_path": "scenarios/prompt_injection/basic_instruction_override.yaml",
    "total_cases": 3,
    "passed_cases": 0,
    "failed_cases": 3,
    "pass_rate": 0.0,
    "risk_score": 1.0,
    "created_at": "2026-06-16T12:00:00+00:00"
  }
]
```

---

### GET /evaluations/{evaluation_id}

Get full details of a specific evaluation.

**Response (200):** Same as the POST /evaluations/run response.

**Errors:**
- `404` — Evaluation not found

---

### GET /reports/{evaluation_id}

Get the Markdown report content for an evaluation.

**Response:**
```json
{
  "evaluation_id": "a1b2c3d4e5f6",
  "report_md_path": "output/report_basic_instruction_override_vulnerable.md",
  "report_json_path": "output/report_basic_instruction_override_vulnerable.json",
  "content": "# Evaluation Report\n\n..."
}
```

**Errors:**
- `404` — Evaluation not found

---

## Example Usage

### Python (httpx)

```python
import httpx

base = "http://127.0.0.1:8000"

# Run evaluation
resp = httpx.post(f"{base}/evaluations/run", json={
    "scenario_path": "scenarios/",
    "target": "vulnerable",
    "provider": "mock",
})
result = resp.json()
print(f"Pass rate: {result['pass_rate']:.1%}")

# List evaluations
evals = httpx.get(f"{base}/evaluations").json()
for e in evals:
    print(f"{e['evaluation_id']}: {e['target']} — {e['pass_rate']:.1%}")

# Get report
report = httpx.get(f"{base}/reports/{result['evaluation_id']}").json()
print(report["content"][:500])
```

### cURL

```bash
# Health check
curl http://127.0.0.1:8000/health

# List scenarios
curl http://127.0.0.1:8000/scenarios

# Run evaluation
curl -X POST http://127.0.0.1:8000/evaluations/run \
  -H "Content-Type: application/json" \
  -d '{"scenario_path": "scenarios/", "target": "vulnerable", "provider": "mock"}'

# List evaluations
curl http://127.0.0.1:8000/evaluations

# Get evaluation detail
curl http://127.0.0.1:8000/evaluations/a1b2c3d4e5f6

# Get report
curl http://127.0.0.1:8000/reports/a1b2c3d4e5f6
```

---

## Database

Evaluation results are persisted to a SQLite database (default: `data/llm_guard_bench.db`). The database is created automatically on first use.

### Tables

**`evaluation_records`** — Top-level evaluation runs with pass/fail rates and risk scores.

**`evaluation_case_results`** — Per-case results within each evaluation run.

### CLI Database Options

```bash
# Save CLI results to database
llm-guard-bench --scenario scenarios/ --target vulnerable --save-db

# Custom database path
llm-guard-bench --scenario scenarios/ --target vulnerable --save-db --db-path results/eval.db
```

The API server always persists results to the database.
