
import pytest

import core.agent as agent_module
from core.agent import Agent
from core.tool_registry import ToolRegistry

# Path is used to locate the project's skills directory.
from pathlib import Path

# Import the SkillsLoader that discovers and loads specialist instructions.
from core.skills_loader import SkillsLoader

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

@pytest.fixture
def setup_skills_loader():
    """Create a SkillsLoader using the project's actual skill documents."""

    # Locate the project root using the current test file's location.
    project_root = Path(__file__).resolve().parent.parent

    # Build the path to the skills directory.
    skills_directory = project_root / "skills"

    # Initialize the loader and return the discovered skills.
    return SkillsLoader(skills_directory)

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
    assert agent.conversation.get_messages()[-1]["content"] == result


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
        for message in agent.conversation.get_messages()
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



def test_agent_loads_relevant_skill(setup_agent, setup_skills_loader):
    """Verify that the Agent includes relevant skill instructions."""

    # Prepare a fake LLM response without tool execution.
    client = FakeOllamaClient([
        {
            "message": {
                "role": "assistant",
                "content": "SQL optimization analysis completed.",
            },
            "done_reason": "stop",
        }
    ])

    # Initialize the Agent with the SkillsLoader.
    agent = Agent(
        client,
        setup_agent,
        skills_loader=setup_skills_loader,
    )

    # Submit a request that matches the SQL Optimization skill.
    agent.run("Optimize this SQL query and examine its execution plan")

    # Retrieve the messages sent to Ollama during this request.
    sent_messages = client.calls[0]["messages"]

    # Find the temporary system message containing the skill instructions.
    skill_messages = [
        message
        for message in sent_messages
        if message["role"] == "system"
        and "SQL Optimization Skill" in message["content"]
    ]

    # Verify that exactly one relevant skill message was included.
    assert len(skill_messages) == 1

    # Verify that skill instructions were not saved in permanent history.
    assert not any(
        message["role"] == "system"
        and "SQL Optimization Skill" in message["content"]
        for message in agent.conversation.get_messages()
    )


def test_agent_does_not_load_skills_for_general_questions(
    setup_agent,
    setup_skills_loader,
):
    """Verify that general questions do not load specialist instructions."""

    # Prepare a normal response from the fake LLM.
    client = FakeOllamaClient([
        {
            "message": {
                "role": "assistant",
                "content": "Here is a joke.",
            },
            "done_reason": "stop",
        }
    ])

    # Initialize the Agent with the SkillsLoader.
    agent = Agent(
        client,
        setup_agent,
        skills_loader=setup_skills_loader,
    )

    # Submit a general question that does not match any skill trigger.
    agent.run("Tell me a joke")

    # Retrieve the messages sent to Ollama.
    sent_messages = client.calls[0]["messages"]

    # Only the main system instructions should be present.
    system_messages = [
        message
        for message in sent_messages
        if message["role"] == "system"
    ]

    # Verify that no additional skill instructions were loaded.
    assert len(system_messages) == 1


def test_agent_keeps_skills_during_tool_execution(
    setup_agent,
    setup_skills_loader,
):
    """Verify that skill instructions remain available during tool calls."""

    # Prepare two LLM responses:
    # First, request a tool; then, return the final answer.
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

    # Initialize the Agent with the SkillsLoader.
    agent = Agent(
        client,
        setup_agent,
        skills_loader=setup_skills_loader,
    )

    # This request matches both SQL specialist skills.
    result = agent.run(
        "Perform a SQL review and investigate query performance"
    )

    # Verify that the final response was returned.
    assert result == "The result is 30."

    # Inspect the messages sent during the first and second LLM calls.
    first_call_messages = client.calls[0]["messages"]
    second_call_messages = client.calls[1]["messages"]

    # The SQL skill instructions must exist in the first LLM request.
    assert any(
        message["role"] == "system"
        and "SQL Optimization Skill" in message["content"]
        for message in first_call_messages
    )

    # The same skill instructions must remain in the second LLM request.
    assert any(
        message["role"] == "system"
        and "SQL Optimization Skill" in message["content"]
        for message in second_call_messages
    )

    # Verify that the tool result was included in the second LLM request.
    assert any(
        message["role"] == "tool"
        for message in second_call_messages
    )


def test_agent_does_not_reuse_previous_request_skills(
    setup_agent,
    setup_skills_loader,
):
    """Verify that skills from one request do not leak into the next."""

    # Prepare two final responses for two separate user requests.
    client = FakeOllamaClient([
        {
            "message": {
                "role": "assistant",
                "content": "SQL optimization completed.",
            },
            "done_reason": "stop",
        },
        {
            "message": {
                "role": "assistant",
                "content": "Here is a joke.",
            },
            "done_reason": "stop",
        },
    ])

    # Initialize one Agent that will handle both requests.
    agent = Agent(
        client,
        setup_agent,
        skills_loader=setup_skills_loader,
    )

    # First request: this should load the SQL Optimization skill.
    agent.run("Optimize this SQL query and examine its execution plan")

    # Second request: this should not load any specialist skill.
    agent.run("Tell me a joke")

    # Retrieve the messages sent during each request.
    first_call_messages = client.calls[0]["messages"]
    second_call_messages = client.calls[1]["messages"]

    # Verify that the first request included SQL specialist instructions.
    assert any(
        message["role"] == "system"
        and "SQL Optimization Skill" in message["content"]
        for message in first_call_messages
    )

    # Verify that the second request does not contain those instructions.
    assert not any(
        message["role"] == "system"
        and "SQL Optimization Skill" in message["content"]
        for message in second_call_messages
    )

    # Verify that specialist instructions never entered permanent history.
    assert not any(
        message["role"] == "system"
        and "SQL Optimization Skill" in message["content"]
        for message in agent.conversation.get_messages()
    )
