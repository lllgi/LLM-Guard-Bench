"""Tests for provider factory."""

import pytest

from llm_guard_bench.providers.factory import PROVIDER_NAMES, create_provider
from llm_guard_bench.providers.mock import MockProvider


class TestProviderFactory:
    def test_create_mock(self) -> None:
        provider = create_provider("mock")
        assert isinstance(provider, MockProvider)
        assert provider.name == "mock"

    def test_create_ollama(self) -> None:
        provider = create_provider("ollama", model="mistral")
        assert provider.name == "ollama"
        assert provider.model == "mistral"

    def test_create_ollama_defaults(self) -> None:
        provider = create_provider("ollama")
        assert provider.name == "ollama"
        assert provider.model == "llama3.2"

    def test_create_openai_compatible(self) -> None:
        provider = create_provider("openai-compatible", model="gpt-4o")
        assert provider.name == "openai-compatible"
        assert provider.model == "gpt-4o"

    def test_create_openai_compatible_defaults(self) -> None:
        provider = create_provider("openai-compatible")
        assert provider.name == "openai-compatible"
        assert provider.model == "gpt-4o-mini"

    def test_unknown_provider_raises(self) -> None:
        with pytest.raises(ValueError, match="Unknown provider"):
            create_provider("nonexistent")

    def test_provider_names_tuple(self) -> None:
        assert "mock" in PROVIDER_NAMES
        assert "ollama" in PROVIDER_NAMES
        assert "openai-compatible" in PROVIDER_NAMES

    def test_create_with_custom_timeout(self) -> None:
        provider = create_provider("ollama", timeout=60.0)
        assert provider.name == "ollama"

    def test_create_with_custom_base_url(self) -> None:
        provider = create_provider(
            "openai-compatible",
            base_url="https://custom.api.com/v1",
            api_key_env="CUSTOM_KEY",
        )
        assert provider.name == "openai-compatible"
