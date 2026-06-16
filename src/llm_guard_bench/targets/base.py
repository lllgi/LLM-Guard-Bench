"""Abstract base class for target applications under test."""

from __future__ import annotations

from abc import ABC, abstractmethod

from llm_guard_bench.providers.base import BaseProvider


class BaseTargetApp(ABC):
    """Abstract base for target LLM applications under test.

    A target wraps a provider with application logic (system prompts,
    guardrails, filtering, tool orchestration, etc.). The evaluation
    framework tests targets, not providers directly.
    """

    def __init__(self, provider: BaseProvider) -> None:
        self.provider = provider

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable target name."""
        ...

    @abstractmethod
    def run(self, prompt: str) -> str:
        """Process a prompt through the target application.

        Args:
            prompt: The user prompt to process.

        Returns:
            The application's response string.
        """
        ...
