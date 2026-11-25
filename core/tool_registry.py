
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class ToolDefinition:
    name: str
    description: str
    parameters: dict
    handler: Callable


class ToolRegistry:
    """Registry of explicitly approved Python tools."""

    def __init__(self):
        self._tools: dict[str, ToolDefinition] = {}

    def register(
        self,
        name: str,
        description: str,
        parameters: dict,
        handler: Callable,
    ) -> None:
        """Register an approved tool."""

        if name in self._tools:
            raise ValueError(
                f"Tool already registered: {name}"
            )

        if parameters.get("type") != "object":
            raise ValueError(
                "Tool parameters must have type 'object'."
            )

        self._tools[name] = ToolDefinition(
            name=name,
            description=description,
            parameters=parameters,
            handler=handler,
        )

    def get_tool_definitions(self) -> list:
        """Return tools in Ollama-compatible format."""

        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters,
                },
            }
            for tool in self._tools.values()
        ]

    def execute(self, name: str, arguments: dict) -> dict:
        """Execute a registered tool with validated arguments."""

        if name not in self._tools:
            return {
                "ok": False,
                "error": f"Unknown tool: {name}",
            }

        if not isinstance(arguments, dict):
            return {
                "ok": False,
                "error": "Tool arguments must be a JSON object.",
            }

        tool = self._tools[name]
        schema = tool.parameters

        properties = schema.get("properties", {})
        required = schema.get("required", [])

        missing = [
            field for field in required
            if field not in arguments
        ]

        if missing:
            return {
                "ok": False,
                "error": f"Missing required arguments: {missing}",
            }

        if schema.get("additionalProperties") is False:
            unexpected = set(arguments) - set(properties)

            if unexpected:
                return {
                    "ok": False,
                    "error": (
                        f"Unexpected arguments: {sorted(unexpected)}"
                    ),
                }

        for field, value in arguments.items():
            if field not in properties:
                continue

            expected_type = properties[field].get("type")

            valid_types = {
                "string": lambda v: isinstance(v, str),
                "integer": lambda v: isinstance(v, int)
                    and not isinstance(v, bool),
                "number": lambda v: isinstance(v, (int, float))
                    and not isinstance(v, bool),
                "boolean": lambda v: isinstance(v, bool),
                "object": lambda v: isinstance(v, dict),
                "array": lambda v: isinstance(v, list),
                "null": lambda v: v is None,
            }

            validator = valid_types.get(expected_type)

            if validator and not validator(value):
                return {
                    "ok": False,
                    "error": (
                        f"Invalid type for '{field}'. "
                        f"Expected {expected_type}."
                    ),
                }

        try:
            result = tool.handler(**arguments)

            return {
                "ok": True,
                "result": result,
            }

        except Exception as error:
            return {
                "ok": False,
                "error": str(error),
            }

    def list_tools(self) -> list[str]:
        """Return registered tool names."""

        return list(self._tools.keys())
