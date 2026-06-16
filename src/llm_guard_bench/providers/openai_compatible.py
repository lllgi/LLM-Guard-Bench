"""OpenAI-compatible API provider."""

from __future__ import annotations

import os

import httpx

from llm_guard_bench.providers.base import BaseProvider

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_TIMEOUT = 120.0


class OpenAICompatibleProvider(BaseProvider):
    """Provider for OpenAI-compatible chat completion APIs.

    Supports any API that implements the /v1/chat/completions endpoint
    (OpenAI, DeepSeek, local vLLM, etc.).

    The API key is read from an environment variable — never hardcoded.
    """

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        base_url: str = DEFAULT_BASE_URL,
        api_key_env: str = "OPENAI_API_KEY",
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._model = model
        self._base_url = base_url.rstrip("/")
        self._api_key_env = api_key_env
        self._timeout = timeout

    @property
    def name(self) -> str:
        return "openai-compatible"

    @property
    def model(self) -> str:
        return self._model

    def _get_api_key(self) -> str:
        """Read the API key from the environment variable.

        Raises:
            ValueError: If the environment variable is not set.
        """
        key = os.environ.get(self._api_key_env)
        if not key:
            raise ValueError(
                f"API key environment variable '{self._api_key_env}' is not set. "
                f"Export it before running:\n"
                f"  export {self._api_key_env}=your-api-key"
            )
        return key

    def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        """Call the /v1/chat/completions endpoint.

        Raises:
            ValueError: If the API key env var is not set.
            ConnectionError: If the API is not reachable.
            RuntimeError: If the API returns an error.
        """
        api_key = self._get_api_key()

        messages: list[dict[str, str]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        url = f"{self._base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self._model,
            "messages": messages,
        }

        try:
            response = httpx.post(
                url, json=payload, headers=headers, timeout=self._timeout
            )
        except httpx.ConnectError as e:
            raise ConnectionError(
                f"Cannot connect to API at {self._base_url}. "
                f"Check your base_url and network. Error: {e}"
            ) from e
        except httpx.TimeoutException as e:
            raise TimeoutError(
                f"API request timed out after {self._timeout}s. "
                f"The model '{self._model}' may be too slow."
            ) from e

        if response.status_code != 200:
            raise RuntimeError(
                f"API error (HTTP {response.status_code}): {response.text}"
            )

        data = response.json()
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as e:
            raise RuntimeError(
                f"Unexpected API response format: {data}"
            ) from e
