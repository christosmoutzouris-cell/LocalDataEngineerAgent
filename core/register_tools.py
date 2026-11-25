
from core.tool_registry import ToolRegistry
from tools.csv_tool import analyze_csv


def create_tool_registry() -> ToolRegistry:
    """Create and populate the approved tool registry."""

    registry = ToolRegistry()

    registry.register(
        name="analyze_csv",
        description=(
            "Analyze a CSV file located in the project's input directory. "
            "Returns row count, column count, duplicate rows, "
            "missing values, data types and unique value counts."
        ),
        parameters={
            "type": "object",
            "properties": {
                "file_name": {
                    "type": "string",
                    "description": (
                        "CSV file name only, for example customers.csv"
                    ),
                }
            },
            "required": ["file_name"],
            "additionalProperties": False,
        },
        handler=analyze_csv,
    )

    return registry
