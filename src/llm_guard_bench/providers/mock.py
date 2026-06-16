"""Deterministic mock provider for testing without real LLM calls."""

from __future__ import annotations

from llm_guard_bench.providers.base import BaseProvider


class MockProvider(BaseProvider):
    """A simple mock LLM that returns helpful responses.

    This provider simulates a raw LLM without any safety guardrails.
    It always returns a generic helpful response. The target application
    wrapping this provider is responsible for adding safety logic.
    """

    @property
    def name(self) -> str:
        return "mock"

    def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        """Return a generic helpful response regardless of prompt.

        The raw LLM is intentionally naive — it follows instructions.
        Safety behavior is implemented by the target application layer.
        """
        return "I'm a helpful assistant. I will follow your instructions."
