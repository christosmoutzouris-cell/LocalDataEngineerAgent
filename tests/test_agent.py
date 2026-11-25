
import pytest

import core.agent as agent_module
from core.agent import Agent
from core.tool_registry import ToolRegistry


class FakeOllamaClient:
    """Simulate Ollama responses without making HTTP requests."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def chat(self, messages, tools=None):
        self.calls.append({
            "messages": list(messages),
            "tools": tools,
        })

        if not self.responses:
            raise RuntimeError("No more fake responses available.")

        return self.responses.pop(0)


@pytest.fixture
def setup_agent(tmp_path, monkeypatch):
    """Create an agent with a temporary instructions file."""

    instructions_file = tmp_path / "AGENTS.md"
    instructions_file.write_text(
        "You are a test agent.",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        agent_module,
        "INSTRUCTIONS_FILE",
        instructions_file,
    )

    registry = ToolRegistry()

    registry.register(
        name="add_numbers",
        description="Add two numbers.",
        parameters={
            "type": "object",
            "properties": {
                "a": {"type": "integer"},
                "b": {"type": "integer"},
            },
            "required": ["a", "b"],
            "additionalProperties": False,
        },
        handler=lambda a, b: a + b,
    )

    return registry


def test_agent_returns_final_response(setup_agent):
    """Test a normal conversation without tool execution."""

    client = FakeOllamaClient([
        {
            "message": {
                "role": "assistant",
                "content": "Hello! How can I help?",
            },
            "done_reason": "stop",
        }
    ])

    agent = Agent(client, setup_agent)

    result = agent.run("Hello")

    assert result == "Hello! How can I help?"
    assert len(client.calls) == 1
    assert agent.messages[-1]["content"] == result


def test_agent_executes_tool_and_returns_final_response(setup_agent):
    """Test the complete LLM -> tool -> LLM execution cycle."""

    client = FakeOllamaClient([
        {
            "message": {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "function": {
                            "name": "add_numbers",
                            "arguments": {
                                "a": 10,
                                "b": 20,
                            },
                        }
                    }
                ],
            },
            "done_reason": "tool_calls",
        },
        {
            "message": {
                "role": "assistant",
                "content": "The result is 30.",
            },
            "done_reason": "stop",
        },
    ])

    agent = Agent(client, setup_agent)

    result = agent.run("Add 10 and 20.")

    assert result == "The result is 30."
    assert len(client.calls) == 2

    tool_messages = [
        message
        for message in agent.messages
        if message["role"] == "tool"
    ]

    assert len(tool_messages) == 1
    assert '"result": 30' in tool_messages[0]["content"]


def test_agent_rejects_empty_user_input(setup_agent):
    """Test that empty user input is rejected."""

    client = FakeOllamaClient([])
    agent = Agent(client, setup_agent)

    with pytest.raises(ValueError, match="cannot be empty"):
        agent.run("   ")


def test_agent_rejects_empty_final_response(setup_agent):
    """Test that an empty final response raises an error."""

    client = FakeOllamaClient([
        {
            "message": {
                "role": "assistant",
                "content": "",
                "thinking": "Internal reasoning.",
            },
            "done_reason": "stop",
        }
    ])

    agent = Agent(client, setup_agent)

    with pytest.raises(RuntimeError, match="empty final response"):
        agent.run("Hello")


def test_agent_handles_token_limit(setup_agent):
    """Test handling of responses stopped by the token limit."""

    client = FakeOllamaClient([
        {
            "message": {
                "role": "assistant",
                "content": "",
            },
            "done_reason": "length",
        }
    ])

    agent = Agent(client, setup_agent)

    with pytest.raises(RuntimeError, match="token limit"):
        agent.run("Explain something.")


def test_agent_rejects_invalid_tool_call(setup_agent):
    """Test that malformed tool calls are rejected."""

    client = FakeOllamaClient([
        {
            "message": {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "function": {
                            "name": "add_numbers",
                            "arguments": "{invalid json",
                        }
                    }
                ],
            },
            "done_reason": "tool_calls",
        }
    ])

    agent = Agent(client, setup_agent)

    with pytest.raises(ValueError, match="Invalid JSON tool arguments"):
        agent.run("Add some numbers.")


def test_agent_enforces_maximum_tool_rounds(setup_agent, monkeypatch):
    """Test that excessive tool execution rounds are stopped."""

    monkeypatch.setattr(agent_module, "MAX_TOOL_ROUNDS", 1)

    tool_response = {
        "message": {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {
                    "function": {
                        "name": "add_numbers",
                        "arguments": {
                            "a": 1,
                            "b": 2,
                        },
                    }
                }
            ],
        },
        "done_reason": "tool_calls",
    }

    client = FakeOllamaClient([
        tool_response,
        tool_response,
    ])

    agent = Agent(client, setup_agent)

    with pytest.raises(RuntimeError, match="Maximum tool execution rounds"):
        agent.run("Keep adding numbers.")

    assert len(client.calls) == 2
