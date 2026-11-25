
import json

from config.settings import (
    INSTRUCTIONS_FILE,
    MAX_TOOL_ROUNDS,
)
from core.ollama_client import OllamaClient
from core.tool_registry import ToolRegistry


class Agent:
    """Central orchestrator for the local AI agent."""

    def __init__(
        self,
        client: OllamaClient,
        registry: ToolRegistry,
    ):
        self.client = client
        self.registry = registry
        self.messages = [
            {
                "role": "system",
                "content": self._load_instructions(),
            }
        ]

    @staticmethod
    def _load_instructions() -> str:
        if not INSTRUCTIONS_FILE.is_file():
            raise FileNotFoundError(
                f"Instructions file not found: {INSTRUCTIONS_FILE}"
            )

        return INSTRUCTIONS_FILE.read_text(encoding="utf-8")

    @staticmethod
    def _extract_tool_call(tool_call: dict) -> tuple[str, dict]:
        """Validate and extract a tool call."""

        if not isinstance(tool_call, dict):
            raise ValueError("Invalid tool call format.")

        function = tool_call.get("function")

        if not isinstance(function, dict):
            raise ValueError("Tool call does not contain a valid function.")

        tool_name = function.get("name")
        arguments = function.get("arguments", {})

        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ValueError("Invalid tool name.")

        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON tool arguments: {error}"
                ) from error

        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a JSON object.")

        return tool_name, arguments

    def run(self, user_input: str) -> str:
        """Execute a user request using the LLM and registered tools."""

        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        self.messages.append({
            "role": "user",
            "content": user_input.strip(),
        })

        tool_definitions = self.registry.get_tool_definitions()

        for round_number in range(MAX_TOOL_ROUNDS + 1):

            response = self.client.chat(
                messages=self.messages,
                tools=tool_definitions if tool_definitions else None,
            )

            message = response.get("message")

            if not isinstance(message, dict):
                raise RuntimeError(
                    "Ollama returned an invalid message."
                )

            content = message.get("content", "")
            tool_calls = message.get("tool_calls") or []

            if not isinstance(content, str):
                raise RuntimeError(
                    "Ollama returned content in an invalid format."
                )

            # Handle final response.
            if not tool_calls:

                if response.get("done_reason") == "length":
                    raise RuntimeError(
                        "The model reached its token limit before "
                        "completing the response. Increase NUM_PREDICT."
                    )

                answer = content.strip()

                if not answer:
                    thinking_length = len(
                        message.get("thinking", "")
                    )

                    raise RuntimeError(
                        "The model returned an empty final response. "
                        f"Thinking length: {thinking_length}. "
                        "No tool call was provided."
                    )

                self.messages.append({
                    "role": "assistant",
                    "content": answer,
                })

                return answer

            # Prevent excessive tool execution.
            if round_number >= MAX_TOOL_ROUNDS:
                raise RuntimeError(
                    "Maximum tool execution rounds exceeded."
                )

            # Preserve the assistant message containing tool calls.
            self.messages.append(message)

            # Execute requested tools.
            for tool_call in tool_calls:

                tool_name, arguments = self._extract_tool_call(
                    tool_call
                )

                print(f"\n[Tool requested] {tool_name}")
                print(f"[Arguments] {arguments}")

                result = self.registry.execute(
                    name=tool_name,
                    arguments=arguments,
                )

                print(f"[Tool result] {result}")

                self.messages.append({
                    "role": "tool",
                    "tool_name": tool_name,
                    "content": json.dumps(
                        result,
                        ensure_ascii=False,
                        default=str,
                    ),
                })

        raise RuntimeError(
            "Agent stopped unexpectedly."
        )
