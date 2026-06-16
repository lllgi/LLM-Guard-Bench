# Deployment Guide

## Local Installation

```bash
git clone https://github.com/your-username/LLM-Guard-Bench.git
cd LLM-Guard-Bench
pip install -e ".[dev]"
```

### Run CLI Evaluation

```bash
# All scenarios, mock provider (default)
llm-guard-bench --scenario scenarios/ --target vulnerable

# With Ollama
llm-guard-bench --scenario scenarios/ --target vulnerable --provider ollama --model llama3.2

# With OpenAI-compatible API
export OPENAI_API_KEY=sk-your-key
llm-guard-bench --scenario scenarios/ --target vulnerable --provider openai-compatible --model gpt-4o
```

### Start API Server

```bash
llm-guard-bench server --host 127.0.0.1 --port 8000
```

## Docker Deployment

```bash
docker compose up -d
curl http://localhost:8000/health
```

See [docker.md](docker.md) for details.

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | API key for OpenAI-compatible providers | (none) |
| `OLLAMA_BASE_URL` | Ollama server URL | `http://localhost:11434` |
| `LLM_GUARD_DB_PATH` | SQLite database path | `data/llm_guard_bench.db` |

Create a `.env` file in the project root for local development:

```
OPENAI_API_KEY=sk-your-key-here
OLLAMA_BASE_URL=http://localhost:11434
```

> Never commit `.env` to version control. Use `.env.example` as a template.

## Data and Report Directories

| Directory | Purpose |
|-----------|---------|
| `data/` | SQLite database storage |
| `output/` | Generated JSON/Markdown reports |
| `scenarios/` | YAML test scenario files |

Both `data/` and `output/` are mounted as Docker volumes for persistence.

## Common Issues

### Port already in use

```bash
# Find process on port 8000
lsof -i :8000  # Linux/macOS
netstat -ano | findstr :8000  # Windows

# Use a different port
llm-guard-bench server --port 8001
```

### Ollama connection refused

Make sure Ollama is running:

```bash
ollama serve
ollama pull llama3.2
```

From Docker, use `host.docker.internal`:

```bash
llm-guard-bench --provider ollama --base-url http://host.docker.internal:11434
```

### Missing dependencies

```bash
pip install -e ".[dev]"
```

### Database schema mismatch

Delete the old database and re-run:

```bash
rm data/llm_guard_bench.db
llm-guard-bench --scenario scenarios/ --target vulnerable --save-db
```
