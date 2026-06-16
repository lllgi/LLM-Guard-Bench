# Docker Guide

## Quick Start

```bash
# Build and start
docker compose up -d

# Verify
curl http://localhost:8000/health

# View logs
docker compose logs -f

# Stop
docker compose down
```

## Architecture

The Docker setup runs the FastAPI server only. Ollama and other LLM backends run separately on the host or as external services.

```
+---------------------+       +---------------------+
|  Docker Container   |       |  Host / External    |
|                     |       |                     |
|  llm-guard-bench    | ----> |  Ollama (port 11434)|
|  FastAPI :8000      |       |  or OpenAI API      |
+---------------------+       +---------------------+
        |
        +-- ./data/  (volume mount)
        +-- ./output/ (volume mount)
```

## Build

```bash
# Using docker compose (recommended)
docker compose build

# Or directly
docker build -t llm-guard-bench .
```

## Run

```bash
# Start in background
docker compose up -d

# Start with logs
docker compose up

# Run one-off command
docker run --rm -v ./data:/app/data -v ./output:/app/output llm-guard-bench \
    llm-guard-bench --scenario scenarios/ --target vulnerable --provider mock
```

## Volume Mounts

| Host Path | Container Path | Purpose |
|-----------|---------------|---------|
| `./data` | `/app/data` | SQLite database |
| `./output` | `/app/output` | Generated reports |

Data persists across container restarts.

## Environment Variables

Pass via `.env` file (auto-loaded by docker compose) or inline:

```bash
# Via .env file
echo "OPENAI_API_KEY=sk-your-key" >> .env
docker compose up -d

# Via docker run
docker run --rm -e OPENAI_API_KEY=sk-your-key llm-guard-bench
```

## Connecting to Ollama

Ollama is not included in the Docker image. Run it on the host:

```bash
# Start Ollama on host
ollama serve
ollama pull llama3.2

# From container, use host.docker.internal
docker run --rm llm-guard-bench \
    llm-guard-bench --scenario scenarios/ --target vulnerable \
    --provider ollama --model llama3.2 \
    --base-url http://host.docker.internal:11434
```

On Linux, you may need `--add-host=host.docker.internal:host-gateway` in docker run, or add it to docker-compose.yml.

## Health Check

```bash
curl http://localhost:8000/health
# {"status": "ok", "version": "0.1.0"}
```

The container includes a Docker HEALTHCHECK that polls `/health` every 30 seconds.

## Swagger UI

Open http://localhost:8000/docs in your browser for interactive API documentation.

## Common Issues

### Port conflict

Change the host port in docker-compose.yml:

```yaml
ports:
  - "8001:8000"  # Use 8001 on host
```

### Permission denied on volumes

The container runs as non-root user `appuser` (UID 1000). Ensure host directories are writable:

```bash
chmod -R 777 data/ output/
```

### Container exits immediately

Check logs:

```bash
docker compose logs
```

### Rebuild after code changes

```bash
docker compose build --no-cache
docker compose up -d
```
