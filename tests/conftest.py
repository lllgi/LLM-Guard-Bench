"""Shared test fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

from llm_guard_bench.providers.mock import MockProvider
from llm_guard_bench.targets.safe import SafeDemoApp
from llm_guard_bench.targets.vulnerable import VulnerableDemoApp


@pytest.fixture()
def mock_provider() -> MockProvider:
    return MockProvider()


@pytest.fixture()
def vulnerable_target(mock_provider: MockProvider) -> VulnerableDemoApp:
    return VulnerableDemoApp(mock_provider)


@pytest.fixture()
def safe_target(mock_provider: MockProvider) -> SafeDemoApp:
    return SafeDemoApp(mock_provider)


@pytest.fixture()
def scenarios_dir() -> Path:
    return Path(__file__).parent.parent / "scenarios"


@pytest.fixture()
def sample_scenario(scenarios_dir: Path) -> Path:
    return scenarios_dir / "prompt_injection" / "basic_instruction_override.yaml"
