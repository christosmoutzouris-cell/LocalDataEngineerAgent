
import pytest

from core.tool_registry import ToolRegistry


@pytest.fixture
def registry():
    """Create a registry with one registered test tool."""

    tool_registry = ToolRegistry()

    tool_registry.register(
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

    return tool_registry


def test_register_tool(registry):
    """Test that a tool is registered successfully."""

    assert registry.list_tools() == ["add_numbers"]


def test_register_duplicate_tool(registry):
    """Test that duplicate tool names are rejected."""

    with pytest.raises(ValueError):
        registry.register(
            name="add_numbers",
            description="Duplicate tool.",
            parameters={"type": "object"},
            handler=lambda: None,
        )


def test_register_requires_object_parameters():
    """Test that tool parameters must be JSON objects."""

    registry = ToolRegistry()

    with pytest.raises(ValueError):
        registry.register(
            name="invalid_tool",
            description="Invalid tool.",
            parameters={"type": "string"},
            handler=lambda: None,
        )


def test_get_tool_definitions(registry):
    """Test the format of tool definitions provided to the LLM."""

    definitions = registry.get_tool_definitions()

    assert len(definitions) == 1
    assert definitions[0]["type"] == "function"
    assert definitions[0]["function"]["name"] == "add_numbers"
    assert definitions[0]["function"]["parameters"]["required"] == ["a", "b"]


def test_execute_tool_success(registry):
    """Test successful tool execution."""

    result = registry.execute(
        name="add_numbers",
        arguments={"a": 10, "b": 20},
    )

    assert result == {"ok": True, "result": 30}


def test_execute_unknown_tool(registry):
    """Test that unknown tools cannot be executed."""

    result = registry.execute(
        name="unknown_tool",
        arguments={},
    )

    assert result["ok"] is False
    assert "Unknown tool" in result["error"]


def test_execute_requires_all_arguments(registry):
    """Test validation of required arguments."""

    result = registry.execute(
        name="add_numbers",
        arguments={"a": 10},
    )

    assert result["ok"] is False
    assert "Missing required arguments" in result["error"]


def test_execute_rejects_unexpected_arguments(registry):
    """Test rejection of arguments not defined in the schema."""

    result = registry.execute(
        name="add_numbers",
        arguments={
            "a": 10,
            "b": 20,
            "c": 30,
        },
    )

    assert result["ok"] is False
    assert "Unexpected arguments" in result["error"]


def test_execute_rejects_invalid_argument_types(registry):
    """Test validation of argument data types."""

    result = registry.execute(
        name="add_numbers",
        arguments={
            "a": "10",
            "b": 20,
        },
    )

    assert result["ok"] is False
    assert "Invalid type" in result["error"]


def test_execute_rejects_boolean_as_integer(registry):
    """Test that booleans are not accepted as integers."""

    result = registry.execute(
        name="add_numbers",
        arguments={
            "a": True,
            "b": 20,
        },
    )

    assert result["ok"] is False
    assert "Invalid type" in result["error"]


def test_execute_rejects_non_dictionary_arguments(registry):
    """Test that arguments must be a dictionary."""

    result = registry.execute(
        name="add_numbers",
        arguments=["10", "20"],
    )

    assert result["ok"] is False
    assert "JSON object" in result["error"]


def test_execute_handles_handler_exception():
    """Test that exceptions from tool handlers are handled."""

    registry = ToolRegistry()

    def failing_handler():
        raise RuntimeError("Simulated tool failure")

    registry.register(
        name="failing_tool",
        description="A tool that raises an exception.",
        parameters={
            "type": "object",
            "properties": {},
        },
        handler=failing_handler,
    )

    result = registry.execute(
        name="failing_tool",
        arguments={},
    )

    assert result["ok"] is False
    assert result["error"] == "Simulated tool failure"
