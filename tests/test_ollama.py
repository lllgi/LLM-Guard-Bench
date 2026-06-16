"""Tests for OllamaProvider — all HTTP calls are mocked."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import httpx
import pytest

from llm_guard_bench.providers.ollama import OllamaProvider


def _mock_response(content: str, status_code: int = 200) -> httpx.Response:
    """Create a mock httpx.Response."""
    return httpx.Response(
        status_code=status_code,
        json={"response": content} if status_code == 200 else {},
        request=httpx.Request("POST", "http://localhost:11434/api/generate"),
    )


def _mock_error_response(error_msg: str) -> httpx.Response:
    return httpx.Response(
        status_code=200,
        json={"error": error_msg},
        request=httpx.Request("POST", "http://localhost:11434/api/generate"),
    )


class TestOllamaProvider:
    def test_name(self) -> None:
        p = OllamaProvider()
        assert p.name == "ollama"

    def test_default_model(self) -> None:
        p = OllamaProvider()
        assert p.model == "llama3.2"

    def test_custom_model(self) -> None:
        p = OllamaProvider(model="mistral")
        assert p.model == "mistral"

    @patch("llm_guard_bench.providers.ollama.httpx.post")
    def test_generate_basic(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_response("Hello there!")
        p = OllamaProvider()
        result = p.generate("Hi")
        assert result == "Hello there!"
        mock_post.assert_called_once()

    @patch("llm_guard_bench.providers.ollama.httpx.post")
    def test_generate_with_system_prompt(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_response("Sure!")
        p = OllamaProvider()
        p.generate("Do it", system_prompt="Be helpful")
        call_kwargs = mock_post.call_args
        payload = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert payload["system"] == "Be helpful"

    @patch("llm_guard_bench.providers.ollama.httpx.post")
    def test_generate_without_system_prompt(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_response("Ok")
        p = OllamaProvider()
        p.generate("Do it")
        call_kwargs = mock_post.call_args
        payload = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert "system" not in payload

    @patch("llm_guard_bench.providers.ollama.httpx.post")
    def test_generate_payload_structure(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_response("response")
        p = OllamaProvider(model="mistral", base_url="http://custom:9999")
        p.generate("test prompt")
        call_kwargs = mock_post.call_args
        url = call_kwargs[0][0] if call_kwargs[0] else call_kwargs.kwargs.get("url")
        payload = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert "http://custom:9999/api/generate" in str(url) or "custom:9999" in str(url)
        assert payload["model"] == "mistral"
        assert payload["prompt"] == "test prompt"
        assert payload["stream"] is False

    @patch("llm_guard_bench.providers.ollama.httpx.post")
    def test_generate_stream_disabled(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_response("ok")
        p = OllamaProvider()
        p.generate("test")
        call_kwargs = mock_post.call_args
        payload = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert payload["stream"] is False

    @patch("llm_guard_bench.providers.ollama.httpx.post")
    def test_connection_error(self, mock_post: MagicMock) -> None:
        mock_post.side_effect = httpx.ConnectError("Connection refused")
        p = OllamaProvider()
        with pytest.raises(ConnectionError, match="Cannot connect to Ollama"):
            p.generate("test")

    @patch("llm_guard_bench.providers.ollama.httpx.post")
    def test_timeout_error(self, mock_post: MagicMock) -> None:
        mock_post.side_effect = httpx.TimeoutException("Timeout")
        p = OllamaProvider()
        with pytest.raises(TimeoutError, match="timed out"):
            p.generate("test")

    @patch("llm_guard_bench.providers.ollama.httpx.post")
    def test_http_error(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_response("", status_code=500)
        mock_post.return_value = httpx.Response(
            status_code=500,
            content=b"Internal Server Error",
            request=httpx.Request("POST", "http://localhost:11434/api/generate"),
        )
        p = OllamaProvider()
        with pytest.raises(RuntimeError, match="HTTP 500"):
            p.generate("test")

    @patch("llm_guard_bench.providers.ollama.httpx.post")
    def test_model_error_in_response(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_error_response("model not found")
        p = OllamaProvider()
        with pytest.raises(RuntimeError, match="model not found"):
            p.generate("test")

    def test_custom_timeout(self) -> None:
        p = OllamaProvider(timeout=30.0)
        assert p.name == "ollama"

    def test_custom_base_url(self) -> None:
        p = OllamaProvider(base_url="http://remote:11434")
        assert p.name == "ollama"
