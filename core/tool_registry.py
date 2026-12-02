
from dataclasses import dataclass
from typing import Any, Callable

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError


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
        """Register an approved tool with a validated JSON Schema."""

        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")

        if not isinstance(parameters, dict):
            raise ValueError("Tool parameters must be a dictionary.")

        if parameters.get("type") != "object":
            raise ValueError(
                "Tool parameters must have type 'object'."
            )

        try:
            Draft202012Validator.check_schema(parameters)
        except SchemaError as error:
            raise ValueError(
                f"Invalid tool schema: {error.message}"
            ) from error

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

        validator = Draft202012Validator(tool.parameters)

        errors = sorted(
            validator.iter_errors(arguments),
            key=lambda error: list(error.absolute_path),
        )

        if errors:
            details = []

            for error in errors:
                path = ".".join(
                    str(part) for part in error.absolute_path
                )

                details.append({
                    "path": path,
                    "message": error.message,
                })

            # Preserve the previous error message format.
            required_errors = [
                error for error in errors
                if error.validator == "required"
            ]

            if required_errors:
                missing = sorted({
                    field
                    for error in required_errors
                    for field in error.validator_value
                    if field not in error.instance
                })

                return {
                    "ok": False,
                    "error": f"Missing required arguments: {missing}",
                    "details": details,
                }

            unexpected_errors = [
                error for error in errors
                if error.validator == "additionalProperties"
            ]

            if unexpected_errors:
                unexpected = sorted({
                    field
                    for error in unexpected_errors
                    for field in error.instance
                    if field not in error.schema.get("properties", {})
                })

                return {
                    "ok": False,
                    "error": f"Unexpected arguments: {unexpected}",
                    "details": details,
                }

            type_errors = [
                error for error in errors
                if error.validator == "type"
            ]

            if type_errors:
                error = type_errors[0]
                field = str(error.absolute_path[-1]) if error.absolute_path else "arguments"

                return {
                    "ok": False,
                    "error": (
                        f"Invalid type for '{field}'. "
                        f"Expected {error.validator_value}."
                    ),
                    "details": details,
                }

            return {
                "ok": False,
                "error": "Invalid tool arguments.",
                "details": details,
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
