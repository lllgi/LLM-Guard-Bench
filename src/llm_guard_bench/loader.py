"""Scenario loader — reads YAML test cases and produces validated Scenario objects."""

from __future__ import annotations

from pathlib import Path

import yaml

from llm_guard_bench.models import Scenario


def load_scenario(path: Path) -> Scenario:
    """Load a single scenario YAML file into a validated Scenario model.

    Raises:
        FileNotFoundError: If the path does not exist.
        pydantic.ValidationError: If the YAML structure is invalid.
    """
    if not path.exists():
        raise FileNotFoundError(f"Scenario file not found: {path}")

    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    return Scenario.model_validate(data)


def discover_scenarios(directory: Path) -> list[Path]:
    """Recursively find all .yaml files under a directory.

    Returns a sorted list of paths matching **/*.yaml.
    """
    return sorted(directory.glob("**/*.yaml"))


def load_all_scenarios(directory: Path) -> list[Scenario]:
    """Discover and load all scenarios from a directory."""
    paths = discover_scenarios(directory)
    return [load_scenario(p) for p in paths]
