from copy import deepcopy


class Conversation:
    """
    Manage the conversation history exchanged with the LLM.
    """

    def __init__(self, system_prompt: str):
        # Validate the initial system instructions.
        if not isinstance(system_prompt, str) or not system_prompt.strip():
            raise ValueError("A valid system prompt is required.")

        # Initialize the conversation with the permanent system message.
        self.messages = [
            {
                "role": "system",
                "content": system_prompt,
            }
        ]

    def add_message(self, role: str, content: str) -> None:
        """
        Add a simple user or assistant message.
        """

        # Allow only normal user and assistant messages here.
        if role not in {"user", "assistant"}:
            raise ValueError(f"Unsupported message role: {role}")

        # Validate the message content.
        if not isinstance(content, str):
            raise ValueError("Message content must be a string.")

        # Delegate storage to the common message validation method.
        self.add_messages([
            {
                "role": role,
                "content": content,
            }
        ])

    def add_messages(self, messages: list[dict]) -> None:
        """
        Add multiple messages, including tool calls and tool results.

        All messages are validated before anything is stored.
        """

        # Ensure that the input is a list.
        if not isinstance(messages, list):
            raise ValueError("Messages must be provided as a list.")

        # Store validated messages temporarily.
        validated_messages = []

        # Validate every message before modifying conversation history.
        for message in messages:

            # Every message must be a dictionary.
            if not isinstance(message, dict):
                raise ValueError("Each message must be a dictionary.")

            # Extract the message role.
            role = message.get("role")

            # System messages belong only to conversation initialization.
            if role not in {"user", "assistant", "tool"}:
                raise ValueError(f"Unsupported message role: {role}")

            # Every message must contain string content.
            if not isinstance(message.get("content"), str):
                raise ValueError("Message content must be a string.")

            # Tool messages must identify the tool that produced the result.
            if role == "tool":
                tool_name = message.get("tool_name")

                if not isinstance(tool_name, str) or not tool_name.strip():
                    raise ValueError("Tool messages require a valid tool_name.")

            # Assistant messages may contain tool_calls.
            if role == "assistant" and "tool_calls" in message:
                if not isinstance(message["tool_calls"], list):
                    raise ValueError("Assistant tool_calls must be a list.")

            # Deep-copy the message to prevent external modifications.
            validated_messages.append(deepcopy(message))

        # Commit all messages only after every message has passed validation.
        self.messages.extend(validated_messages)

    def get_messages(self) -> list[dict]:
        """
        Return an independent copy of the conversation history.
        """

        # Deep copy protects both the list and its nested dictionaries.
        return deepcopy(self.messages)

    def clear(self) -> None:
        """
        Clear conversation history while preserving system instructions.
        """

        # Preserve a copy of the original system message.
        system_message = deepcopy(self.messages[0])

        # Reset the conversation.
        self.messages = [system_message]