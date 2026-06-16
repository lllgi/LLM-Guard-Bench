"""Ollama provider for local LLM inference."""

from __future__ import annotations

import httpx

from llm_guard_bench.providers.base import BaseProvider

DEFAULT_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL = "llama3.2"
DEFAULT_TIMEOUT = 120.0


class OllamaProvider(BaseProvider):
    """Provider that calls a local Ollama API for text generation.

    Uses the non-streaming /api/generate endpoint.
    Requires a running Ollama instance (default: http://localhost:11434).
    """

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._model = model
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    @property
    def name(self) -> str:
        return "ollama"

    @property
    def model(self) -> str:
        return self._model

    def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        """Call Ollama's /api/generate endpoint (non-streaming).

        Raises:
            ConnectionError: If Ollama is not reachable.
            RuntimeError: If the API returns an error.
        """
        payload: dict[str, object] = {
            "model": self._model,
            "prompt": prompt,
            "stream": False,
        }
        if system_prompt:
            payload["system"] = system_prompt

        url = f"{self._base_url}/api/generate"

        try:
            response = httpx.post(url, json=payload, timeout=self._timeout)
        except httpx.ConnectError as e:
            raise ConnectionError(
                f"Cannot connect to Ollama at {self._base_url}. "
                f"Is Ollama running? Start it with: ollama serve\n"
                f"Error: {e}"
            ) from e
        except httpx.TimeoutException as e:
            raise TimeoutError(
                f"Ollama request timed out after {self._timeout}s. "
                f"The model '{self._model}' may be too slow or overloaded."
            ) from e

        if response.status_code != 200:
            raise RuntimeError(
                f"Ollama API error (HTTP {response.status_code}): {response.text}"
            )

        data = response.json()
        if "error" in data:
            raise RuntimeError(f"Ollama model error: {data['error']}")

        return data.get("response", "")
