
import io
import json
import urllib.error

import pytest

from core.ollama_client import OllamaClient


class FakeResponse:
    """Simulate an HTTP response."""

    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self):
        return self.body


def test_chat_success(monkeypatch):
    """Test a successful Ollama API response."""

    expected = {
        "message": {
            "role": "assistant",
            "content": "Hello!",
        },
        "done_reason": "stop",
    }

    def fake_urlopen(request, timeout):
        assert request.method == "POST"
        assert request.full_url.endswith("/api/chat")
        assert timeout > 0

        payload = json.loads(request.data.decode("utf-8"))

        assert payload["model"]
        assert payload["stream"] is False
        assert payload["messages"][0]["content"] == "Hello"

        return FakeResponse(
            json.dumps(expected).encode("utf-8")
        )

    monkeypatch.setattr(
        "core.ollama_client.urllib.request.urlopen",
        fake_urlopen,
    )

    client = OllamaClient()
    result = client.chat([
        {"role": "user", "content": "Hello"}
    ])

    assert result == expected


def test_chat_includes_tool_definitions(monkeypatch):
    """Test that tool definitions are included in the request."""

    tools = [
        {
            "type": "function",
            "function": {
                "name": "test_tool",
                "description": "Test tool",
                "parameters": {"type": "object"},
            },
        }
    ]

    def fake_urlopen(request, timeout):
        payload = json.loads(request.data.decode("utf-8"))

        assert payload["tools"] == tools

        return FakeResponse(
            b'{"message":{"role":"assistant","content":"OK"}}'
        )

    monkeypatch.setattr(
        "core.ollama_client.urllib.request.urlopen",
        fake_urlopen,
    )

    client = OllamaClient()
    result = client.chat(
        [{"role": "user", "content": "Test"}],
        tools=tools,
    )

    assert result["message"]["content"] == "OK"


def test_chat_handles_http_error(monkeypatch):
    """Test HTTP error handling."""

    def fake_urlopen(request, timeout):
        raise urllib.error.HTTPError(
            url=request.full_url,
            code=500,
            msg="Internal Server Error",
            hdrs=None,
            fp=io.BytesIO(b"Server failure"),
        )

    monkeypatch.setattr(
        "core.ollama_client.urllib.request.urlopen",
        fake_urlopen,
    )

    client = OllamaClient()

    with pytest.raises(RuntimeError, match="Ollama HTTP error 500"):
        client.chat([{"role": "user", "content": "Hello"}])


def test_chat_handles_connection_error(monkeypatch):
    """Test connection error handling."""

    def fake_urlopen(request, timeout):
        raise urllib.error.URLError("Connection refused")

    monkeypatch.setattr(
        "core.ollama_client.urllib.request.urlopen",
        fake_urlopen,
    )

    client = OllamaClient()

    with pytest.raises(RuntimeError, match="Cannot connect to Ollama"):
        client.chat([{"role": "user", "content": "Hello"}])


def test_chat_handles_invalid_json(monkeypatch):
    """Test invalid JSON response handling."""

    def fake_urlopen(request, timeout):
        return FakeResponse(b"invalid json")

    monkeypatch.setattr(
        "core.ollama_client.urllib.request.urlopen",
        fake_urlopen,
    )

    client = OllamaClient()

    with pytest.raises(RuntimeError, match="invalid JSON"):
        client.chat([{"role": "user", "content": "Hello"}])


def test_chat_rejects_response_without_message(monkeypatch):
    """Test response validation."""

    def fake_urlopen(request, timeout):
        return FakeResponse(b'{"done": true}')

    monkeypatch.setattr(
        "core.ollama_client.urllib.request.urlopen",
        fake_urlopen,
    )

    client = OllamaClient()

    with pytest.raises(RuntimeError, match="does not contain a message"):
        client.chat([{"role": "user", "content": "Hello"}])
