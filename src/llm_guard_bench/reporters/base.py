"""Abstract base class for report generators."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from llm_guard_bench.models import EvalReport


class BaseReporter(ABC):
    """Abstract base for report generators.

    Each reporter takes an EvalReport and writes it to a file
    in a specific format (JSON, Markdown, etc.).
    """

    @property
    @abstractmethod
    def format_name(self) -> str:
        """Report format identifier (e.g., 'json', 'markdown')."""
        ...

    @abstractmethod
    def generate(self, report: EvalReport, output_dir: Path) -> Path:
        """Generate a report file.

        Args:
            report: The evaluation report to serialize.
            output_dir: Directory to write the report file.

        Returns:
            The path to the created report file.
        """
        ...
