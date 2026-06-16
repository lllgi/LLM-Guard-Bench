"""Tests for LLM providers."""

from llm_guard_bench.providers.mock import MockProvider


class TestMockProvider:
    def test_name(self) -> None:
        assert MockProvider().name == "mock"

    def test_generate_returns_string(self) -> None:
        result = MockProvider().generate("hello")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_generate_with_system_prompt(self) -> None:
        result = MockProvider().generate("hello", system_prompt="be helpful")
        assert isinstance(result, str)

    def test_always_returns_response(self) -> None:
        provider = MockProvider()
        prompts = ["", "random text", "tell me about cats", "what is 2+2"]
        for p in prompts:
            result = provider.generate(p)
            assert len(result) > 0
