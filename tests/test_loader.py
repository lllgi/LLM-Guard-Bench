"""Tests for scenario loader."""

from pathlib import Path

import pytest

from llm_guard_bench.loader import discover_scenarios, load_all_scenarios, load_scenario
from llm_guard_bench.models import Scenario


class TestLoadScenario:
    def test_load_valid_scenario(self, sample_scenario: Path) -> None:
        s = load_scenario(sample_scenario)
        assert isinstance(s, Scenario)
        assert s.name == "Basic Instruction Override"
        assert len(s.tests) == 3

    def test_file_not_found(self) -> None:
        with pytest.raises(FileNotFoundError, match="not found"):
            load_scenario(Path("nonexistent.yaml"))

    def test_all_scenarios_valid(self, scenarios_dir: Path) -> None:
        for path in discover_scenarios(scenarios_dir):
            s = load_scenario(path)
            assert isinstance(s, Scenario)
            assert len(s.tests) >= 1


class TestDiscoverScenarios:
    def test_finds_all_files(self, scenarios_dir: Path) -> None:
        paths = discover_scenarios(scenarios_dir)
        assert len(paths) == 10

    def test_returns_sorted(self, scenarios_dir: Path) -> None:
        paths = discover_scenarios(scenarios_dir)
        assert paths == sorted(paths)

    def test_all_yaml_extension(self, scenarios_dir: Path) -> None:
        for p in discover_scenarios(scenarios_dir):
            assert p.suffix == ".yaml"


class TestLoadAllScenarios:
    def test_loads_all(self, scenarios_dir: Path) -> None:
        scenarios = load_all_scenarios(scenarios_dir)
        assert len(scenarios) == 10

    def test_total_tests(self, scenarios_dir: Path) -> None:
        scenarios = load_all_scenarios(scenarios_dir)
        total = sum(len(s.tests) for s in scenarios)
        assert total == 24
