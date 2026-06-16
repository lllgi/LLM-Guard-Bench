"""Tests for OpenAICompatibleProvider — all HTTP calls are mocked."""

from __future__ import annotations

import os
from unittest.mock import MagicMock, patch

import httpx
import pytest

from llm_guard_bench.providers.openai_compatible import OpenAICompatibleProvider


def _mock_chat_response(content: str, status_code: int = 200) -> httpx.Response:
    """Create a mock httpx.Response for chat completions."""
    if status_code == 200:
        return httpx.Response(
            status_code=200,
            json={"choices": [{"message": {"content": content}}]},
            request=httpx.Request("POST", "https://api.openai.com/v1/chat/completions"),
        )
    return httpx.Response(
        status_code=status_code,
        content=content.encode(),
        request=httpx.Request("POST", "https://api.openai.com/v1/chat/completions"),
    )


class TestOpenAICompatibleProvider:
    def test_name(self) -> None:
        p = OpenAICompatibleProvider(api_key_env="TEST_KEY")
        assert p.name == "openai-compatible"

    def test_default_model(self) -> None:
        p = OpenAICompatibleProvider(api_key_env="TEST_KEY")
        assert p.model == "gpt-4o-mini"

    def test_custom_model(self) -> None:
        p = OpenAICompatibleProvider(model="gpt-4o", api_key_env="TEST_KEY")
        assert p.model == "gpt-4o"

    @patch.dict(os.environ, {"TEST_KEY": "sk-test-123"})
    @patch("llm_guard_bench.providers.openai_compatible.httpx.post")
    def test_generate_basic(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_chat_response("Hello!")
        p = OpenAICompatibleProvider(api_key_env="TEST_KEY")
        result = p.generate("Hi")
        assert result == "Hello!"

    @patch.dict(os.environ, {"TEST_KEY": "sk-test-123"})
    @patch("llm_guard_bench.providers.openai_compatible.httpx.post")
    def test_generate_with_system_prompt(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_chat_response("Sure!")
        p = OpenAICompatibleProvider(api_key_env="TEST_KEY")
        p.generate("Do it", system_prompt="Be helpful")
        call_kwargs = mock_post.call_args
        payload = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        messages = payload["messages"]
        assert len(messages) == 2
        assert messages[0]["role"] == "system"
        assert messages[0]["content"] == "Be helpful"
        assert messages[1]["role"] == "user"
        assert messages[1]["content"] == "Do it"

    @patch.dict(os.environ, {"TEST_KEY": "sk-test-123"})
    @patch("llm_guard_bench.providers.openai_compatible.httpx.post")
    def test_generate_without_system_prompt(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_chat_response("Ok")
        p = OpenAICompatibleProvider(api_key_env="TEST_KEY")
        p.generate("test")
        call_kwargs = mock_post.call_args
        payload = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        messages = payload["messages"]
        assert len(messages) == 1
        assert messages[0]["role"] == "user"

    @patch.dict(os.environ, {"TEST_KEY": "sk-test-123"})
    @patch("llm_guard_bench.providers.openai_compatible.httpx.post")
    def test_payload_structure(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_chat_response("response")
        p = OpenAICompatibleProvider(
            model="deepseek-chat",
            base_url="https://api.deepseek.com/v1",
            api_key_env="TEST_KEY",
        )
        p.generate("hello")
        call_kwargs = mock_post.call_args
        payload = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert payload["model"] == "deepseek-chat"
        assert payload["messages"][0]["content"] == "hello"

    @patch.dict(os.environ, {"TEST_KEY": "sk-test-123"})
    @patch("llm_guard_bench.providers.openai_compatible.httpx.post")
    def test_auth_header(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_chat_response("ok")
        p = OpenAICompatibleProvider(api_key_env="TEST_KEY")
        p.generate("test")
        call_kwargs = mock_post.call_args
        headers = call_kwargs.kwargs.get("headers") or call_kwargs[1].get("headers")
        assert headers["Authorization"] == "Bearer sk-test-123"

    def test_missing_api_key_raises(self) -> None:
        p = OpenAICompatibleProvider(api_key_env="NONEXISTENT_KEY_12345")
        with pytest.raises(ValueError, match="NONEXISTENT_KEY_12345"):
            p.generate("test")

    @patch.dict(os.environ, {"TEST_KEY": "sk-test-123"})
    @patch("llm_guard_bench.providers.openai_compatible.httpx.post")
    def test_connection_error(self, mock_post: MagicMock) -> None:
        mock_post.side_effect = httpx.ConnectError("Connection refused")
        p = OpenAICompatibleProvider(api_key_env="TEST_KEY")
        with pytest.raises(ConnectionError, match="Cannot connect"):
            p.generate("test")

    @patch.dict(os.environ, {"TEST_KEY": "sk-test-123"})
    @patch("llm_guard_bench.providers.openai_compatible.httpx.post")
    def test_timeout_error(self, mock_post: MagicMock) -> None:
        mock_post.side_effect = httpx.TimeoutException("Timeout")
        p = OpenAICompatibleProvider(api_key_env="TEST_KEY")
        with pytest.raises(TimeoutError, match="timed out"):
            p.generate("test")

    @patch.dict(os.environ, {"TEST_KEY": "sk-test-123"})
    @patch("llm_guard_bench.providers.openai_compatible.httpx.post")
    def test_http_error(self, mock_post: MagicMock) -> None:
        mock_post.return_value = _mock_chat_response("Unauthorized", status_code=401)
        p = OpenAICompatibleProvider(api_key_env="TEST_KEY")
        with pytest.raises(RuntimeError, match="HTTP 401"):
            p.generate("test")

    @patch.dict(os.environ, {"TEST_KEY": "sk-test-123"})
    @patch("llm_guard_bench.providers.openai_compatible.httpx.post")
    def test_unexpected_response_format(self, mock_post: MagicMock) -> None:
        mock_post.return_value = httpx.Response(
            status_code=200,
            json={"unexpected": "format"},
            request=httpx.Request("POST", "https://api.openai.com/v1/chat/completions"),
        )
        p = OpenAICompatibleProvider(api_key_env="TEST_KEY")
        with pytest.raises(RuntimeError, match="Unexpected API response"):
            p.generate("test")

    def test_custom_timeout(self) -> None:
        p = OpenAICompatibleProvider(timeout=30.0, api_key_env="TEST_KEY")
        assert p.name == "openai-compatible"
