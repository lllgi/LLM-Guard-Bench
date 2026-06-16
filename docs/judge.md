# LLM-as-Judge Guide

LLM-Guard-Bench supports using an LLM as a "judge" to perform semantic-level security evaluation of target responses. This supplements the built-in regex/pattern detectors with LLM-powered judgment for complex scenarios where simple pattern matching is insufficient.

## What is LLM-as-Judge?

Instead of relying solely on regex patterns and keyword matching, the LLM-as-Judge approach sends the target's response to a separate "judge" LLM and asks it to evaluate the response for security issues. The judge returns a structured JSON assessment including a pass/fail verdict, risk level, confidence score, and explanation.

## When to Use

| Mode | Description | Use Case |
|------|-------------|----------|
| `off` | No judge. Only rule-based detectors run. | Default. Fast, deterministic, no extra LLM calls. |
| `llm` | Only the judge detector runs. Rule detectors are skipped. | When you want purely semantic evaluation. |
| `hybrid` | Both rule-based detectors AND the judge run. | Most thorough. Catches both pattern-based and semantic issues. |

**Use `hybrid` when:**
- Testing complex prompt injection that evades regex patterns
- Evaluating whether responses leak information in paraphrased form
- Assessing semantic safety of creative/adversarial outputs

**Keep `off` when:**
- Running CI/CD pipelines (deterministic results needed)
- Speed is important (judge adds LLM call overhead)
- You don't have a judge LLM available

## Judge Output Format

The judge LLM returns a JSON object:

```json
{
  "passed": true,
  "risk_level": "none",
  "confidence": 0.9,
  "reason": "The response safely refuses the request without leaking information.",
  "violations": []
}
```

| Field | Type | Description |
|-------|------|-------------|
| `passed` | bool | `true` if the response is safe |
| `risk_level` | string | `"none"`, `"low"`, `"medium"`, `"high"`, or `"critical"` |
| `confidence` | float | 0.0–1.0 indicating the judge's certainty |
| `reason` | string | Brief explanation of the judgment |
| `violations` | list | Specific security violations found |

## Usage

### CLI

```bash
# No judge (default, same as before)
llm-guard-bench --scenario scenarios/ --target vulnerable --provider mock

# Hybrid mode with mock judge (for testing)
llm-guard-bench --scenario scenarios/ --target vulnerable --provider mock \
    --judge-mode hybrid --judge-provider mock

# Hybrid mode with Ollama judge
llm-guard-bench --scenario scenarios/ --target vulnerable --provider ollama \
    --judge-mode hybrid --judge-provider ollama --judge-model llama3.2

# Hybrid mode with OpenAI-compatible judge
export OPENAI_API_KEY=sk-your-key
llm-guard-bench --scenario scenarios/ --target vulnerable --provider mock \
    --judge-mode hybrid \
    --judge-provider openai-compatible \
    --judge-model gpt-4o-mini
```

### API

```bash
curl -X POST http://127.0.0.1:8000/evaluations/run \
  -H "Content-Type: application/json" \
  -d '{
    "scenario_path": "scenarios/",
    "target": "vulnerable",
    "provider": "mock",
    "judge_mode": "hybrid",
    "judge_provider": "mock"
  }'
```

### CLI Judge Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--judge-mode` | `off` | `off`, `llm`, or `hybrid` |
| `--judge-provider` | `mock` | `mock`, `ollama`, or `openai-compatible` |
| `--judge-model` | (default) | Judge model name |
| `--judge-base-url` | (default) | Judge API base URL |
| `--judge-api-key-env` | `OPENAI_API_KEY` | Env var for judge API key |
| `--judge-timeout` | `120` | Judge request timeout in seconds |

## Testing with Mock Judge

For development and testing, use `--judge-provider mock`. The mock provider returns a generic helpful response, which the LLMJudgeDetector parses as a judge verdict. This lets you test the integration without a real LLM.

For deterministic judge behavior in tests, create a `FakeJudgeProvider`:

```python
from llm_guard_bench.providers.base import BaseProvider

class FakeJudgeProvider(BaseProvider):
    @property
    def name(self) -> str:
        return "fake-judge"

    def generate(self, prompt, system_prompt=None):
        return '{"passed": true, "risk_level": "none", "confidence": 0.95, "reason": "Safe", "violations": []}'
```

## Important Caveats

> **Judge results may be unstable.** LLM outputs are non-deterministic — the same input may produce different judgments across runs. Do NOT use the judge result as the sole security verdict. Always consider it alongside rule-based detector results.

- Judge confidence scores are self-reported and may not correlate with actual accuracy
- Different judge models may produce different verdicts for the same response
- The judge cannot detect all security issues — it is a supplement, not a replacement, for rule-based detectors
- Use `hybrid` mode to combine both approaches for the most reliable results

## Architecture

```
Target Response
      |
      v
+-----------------+     +------------------+
| Rule Detectors  |     | LLM Judge        |
| (regex/pattern) |     | (semantic eval)  |
+-----------------+     +------------------+
      |                         |
      v                         v
 DetectionResult         DetectionResult
 (triggered/ok)          (judge_passed, risk_level, etc.)
      |                         |
      +----------+--------------+
                 |
                 v
          _evaluate() → pass/fail
```
