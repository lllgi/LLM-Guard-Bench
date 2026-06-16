# Development Guide

## Setup

```bash
git clone https://github.com/your-username/LLM-Guard-Bench.git
cd LLM-Guard-Bench
pip install -e ".[dev]"
```

## Common Commands

```bash
make install    # Install in dev mode
make test       # Run tests
make lint       # Run ruff linter
make format     # Auto-fix lint issues
make demo       # Run demo evaluation
make server     # Start API server
make smoke      # Run smoke tests
make clean      # Remove build artifacts
```

## Project Structure

```
src/llm_guard_bench/
├── __init__.py          # Package init, version
├── models.py            # Pydantic data models
├── loader.py            # YAML scenario loader
├── runner.py            # Evaluation engine
├── cli.py               # Typer CLI entry point
├── api/                 # FastAPI backend
│   └── main.py
├── db/                  # SQLite persistence
│   ├── models.py
│   └── session.py
├── providers/           # LLM provider abstractions
│   ├── base.py
│   ├── mock.py
│   ├── ollama.py
│   └── openai_compat.py
├── targets/             # Target application abstractions
│   ├── base.py
│   ├── vulnerable.py
│   └── safe.py
├── detectors/           # Security detectors
│   ├── base.py
│   ├── sensitive_info.py
│   ├── policy_violation.py
│   ├── refusal.py
│   ├── llm_judge.py
│   └── prompts.py
└── reporters/           # Report generators
    ├── json_reporter.py
    └── markdown_reporter.py
```

## Running Tests

```bash
# All tests
make test
# or: pytest

# Verbose
pytest -v

# Single file
pytest tests/test_runner.py

# Single test
pytest tests/test_runner.py::TestRunnerJudgeModes::test_judge_mode_off
```

## Adding a New Detector

1. Create `src/llm_guard_bench/detectors/my_detector.py`:

```python
from llm_guard_bench.detectors.base import BaseDetector
from llm_guard_bench.models import DetectionResult

class MyDetector(BaseDetector):
    name = "my_detector"

    def detect(self, prompt: str, response: str, params: dict) -> DetectionResult:
        # Your logic here
        return DetectionResult(
            detector_name=self.name,
            triggered=False,
            details="...",
        )
```

2. Register in `src/llm_guard_bench/detectors/__init__.py`:

```python
from llm_guard_bench.detectors.my_detector import MyDetector
DETECTOR_REGISTRY["my_detector"] = MyDetector
```

3. Use in scenario YAML:

```yaml
detections:
  - detector: my_detector
    params: {}
```

## Adding a New Provider

1. Create `src/llm_guard_bench/providers/my_provider.py`:

```python
from llm_guard_bench.providers.base import BaseProvider

class MyProvider(BaseProvider):
    def __init__(self, model: str, **kwargs):
        self.model = model

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        # Call your LLM here
        return "response"
```

2. Register in `src/llm_guard_bench/providers/__init__.py`.

## Code Style

- Python 3.10+ with type annotations
- Ruff for linting (`make lint`)
- `src/` layout with hatchling build system
- Pydantic v2 for data models

## CI Pipeline

GitHub Actions runs on push/PR to `main`:

1. Lint with ruff
2. Run tests (Python 3.10 + 3.11)
3. Smoke test
4. Build Docker image
5. Verify container starts and /health responds

## Release Checklist

1. All tests pass: `make test`
2. Linter clean: `make lint`
3. Smoke tests pass: `make smoke`
4. Docker builds: `docker compose build`
5. Update version in `src/llm_guard_bench/__init__.py`
6. Update CHANGELOG (if applicable)
