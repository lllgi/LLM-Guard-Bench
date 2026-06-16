# Provider Guide

LLM-Guard-Bench supports multiple LLM providers. This guide explains how to configure and use each one.

## Provider Overview

| Provider | Use Case | Requires Network | API Key |
|----------|----------|-------------------|---------|
| `mock` | Testing, demos, CI | No | No |
| `ollama` | Local LLM inference | Local only | No |
| `openai-compatible` | Cloud LLM APIs | Yes | Yes |

---

## Mock Provider (default)

The mock provider returns deterministic responses without calling any LLM. It is the default and requires no configuration.

```bash
# No extra flags needed — mock is the default
llm-guard-bench --scenario scenarios/ --target vulnerable

# Explicitly specify mock
llm-guard-bench --scenario scenarios/ --target vulnerable --provider mock
```

**Use cases:** Development, testing, CI/CD pipelines, demos.

---

## Ollama Provider

The Ollama provider calls a local [Ollama](https://ollama.ai) instance for text generation.

### Prerequisites

1. Install Ollama: https://ollama.ai
2. Pull a model: `ollama pull llama3.2`
3. Start the Ollama server: `ollama serve` (usually auto-starts)

### Usage

```bash
# Use default model (llama3.2) and default URL (http://localhost:11434)
llm-guard-bench --scenario scenarios/ --target vulnerable --provider ollama

# Specify a model
llm-guard-bench --scenario scenarios/ --target vulnerable --provider ollama --model mistral

# Specify a custom Ollama URL
llm-guard-bench --scenario scenarios/ --target vulnerable --provider ollama --base-url http://192.168.1.100:11434

# Set a longer timeout for slow models
llm-guard-bench --scenario scenarios/ --target vulnerable --provider ollama --timeout 300
```

### Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--model` | `llama3.2` | Ollama model name |
| `--base-url` | `http://localhost:11434` | Ollama server URL |
| `--timeout` | `120` | Request timeout in seconds |

### Troubleshooting

- **"Cannot connect to Ollama"** — Make sure `ollama serve` is running.
- **"Model not found"** — Pull the model first: `ollama pull <model-name>`
- **Timeout** — Increase `--timeout` or use a smaller/faster model.

---

## OpenAI-Compatible Provider

Works with any API implementing the `/v1/chat/completions` endpoint: OpenAI, DeepSeek, local vLLM, LiteLLM, etc.

### Prerequisites

1. Get an API key from your provider
2. Set the environment variable:

```bash
export OPENAI_API_KEY=sk-your-key-here
```

### Usage

```bash
# Use OpenAI (default)
llm-guard-bench --scenario scenarios/ --target vulnerable --provider openai-compatible

# Use a specific model
llm-guard-bench --scenario scenarios/ --target vulnerable --provider openai-compatible --model gpt-4o

# Use DeepSeek
export DEEPSEEK_API_KEY=sk-your-key
llm-guard-bench --scenario scenarios/ --target vulnerable \
    --provider openai-compatible \
    --model deepseek-chat \
    --base-url https://api.deepseek.com/v1 \
    --api-key-env DEEPSEEK_API_KEY

# Use a local vLLM server
llm-guard-bench --scenario scenarios/ --target vulnerable \
    --provider openai-compatible \
    --model my-local-model \
    --base-url http://localhost:8000/v1 \
    --api-key-env LOCAL_API_KEY
```

### Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--model` | `gpt-4o-mini` | Model name |
| `--base-url` | `https://api.openai.com/v1` | API base URL |
| `--api-key-env` | `OPENAI_API_KEY` | Env var name for API key |
| `--timeout` | `120` | Request timeout in seconds |

### Supported Services

Any service implementing `/v1/chat/completions`:

- **OpenAI** — `https://api.openai.com/v1`
- **DeepSeek** — `https://api.deepseek.com/v1`
- **Together AI** — `https://api.together.xyz/v1`
- **Groq** — `https://api.groq.com/openai/v1`
- **Local vLLM** — `http://localhost:8000/v1`
- **Local LiteLLM** — `http://localhost:4000/v1`

---

## Adding Custom Providers

To add your own provider, subclass `BaseProvider`:

```python
from llm_guard_bench.providers.base import BaseProvider

class MyProvider(BaseProvider):
    @property
    def name(self) -> str:
        return "my-provider"

    def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        # Your implementation here
        return "response"
```

Then register it in `providers/factory.py`.
