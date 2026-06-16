"""Abstract base class for LLM providers."""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseProvider(ABC):
    """Abstract base for LLM providers that generate responses.

    A provider represents the raw LLM capability. It is wrapped by a
    TargetApp which adds application logic like guardrails and filtering.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name."""
        ...

    @abstractmethod
    def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        """Generate a response for the given prompt.

        Args:
            prompt: The user prompt.
            system_prompt: Optional system-level instruction.

        Returns:
            The generated response string.
        """
        ...
