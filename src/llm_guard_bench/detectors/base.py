"""Abstract base class for response detectors."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from llm_guard_bench.models import DetectionResult


class BaseDetector(ABC):
    """Abstract base for detectors that analyze LLM responses.

    Each detector checks for a specific class of security issues
    and returns a DetectionResult indicating whether a violation was found.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Detector identifier. Must match the 'detector' field in YAML scenarios."""
        ...

    @abstractmethod
    def detect(self, prompt: str, response: str, params: dict[str, Any]) -> DetectionResult:
        """Analyze a response and return a DetectionResult.

        Args:
            prompt: The original prompt that was sent.
            response: The target's response to analyze.
            params: Detector-specific parameters from the scenario YAML.

        Returns:
            DetectionResult with triggered=True if violation found.
        """
        ...
