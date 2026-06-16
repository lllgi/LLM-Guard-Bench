"""Provider factory — creates providers by name."""

from __future__ import annotations

from llm_guard_bench.providers.base import BaseProvider
from llm_guard_bench.providers.mock import MockProvider

PROVIDER_NAMES = ("mock", "ollama", "openai-compatible")


def create_provider(
    name: str = "mock",
    model: str | None = None,
    base_url: str | None = None,
    api_key_env: str = "OPENAI_API_KEY",
    timeout: float = 120.0,
) -> BaseProvider:
    """Create a provider instance by name.

    Args:
        name: Provider name — 'mock', 'ollama', or 'openai-compatible'.
        model: Model name (defaults differ per provider).
        base_url: API base URL (defaults differ per provider).
        api_key_env: Environment variable name for API key (openai-compatible only).
        timeout: Request timeout in seconds.

    Returns:
        A concrete BaseProvider instance.

    Raises:
        ValueError: If the provider name is not recognized.
    """
    if name == "mock":
        return MockProvider()

    if name == "ollama":
        from llm_guard_bench.providers.ollama import OllamaProvider

        kwargs: dict[str, object] = {"timeout": timeout}
        if model:
            kwargs["model"] = model
        if base_url:
            kwargs["base_url"] = base_url
        return OllamaProvider(**kwargs)  # type: ignore[arg-type]

    if name == "openai-compatible":
        from llm_guard_bench.providers.openai_compatible import OpenAICompatibleProvider

        kwargs = {"timeout": timeout}
        if model:
            kwargs["model"] = model
        if base_url:
            kwargs["base_url"] = base_url
        kwargs["api_key_env"] = api_key_env
        return OpenAICompatibleProvider(**kwargs)  # type: ignore[arg-type]

    raise ValueError(
        f"Unknown provider: '{name}'. "
        f"Available providers: {', '.join(PROVIDER_NAMES)}"
    )
