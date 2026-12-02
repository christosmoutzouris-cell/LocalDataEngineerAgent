import json

from pathlib import Path
from datetime import datetime, timezone
from copy import deepcopy


class ConversationStorage:
    """
    Manage persistent storage of conversations.

    Conversations are stored locally in a JSON file.
    """

    def __init__(self, storage_path: Path):

        # Store the path where conversations will be saved.
        self.storage_path = Path(storage_path)

        # Create the parent directory if it does not exist.
        self.storage_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Create an empty storage file on first initialization.
        if not self.storage_path.exists():
            self._save({})

        # Load existing conversations into memory.
        self.conversations = self._load()

    def _load(self) -> dict:
        """
        Load all conversations from the JSON file.
        """

        # Open the JSON file using UTF-8 encoding.
        with self.storage_path.open(
            "r",
            encoding="utf-8"
        ) as file:

            # Deserialize JSON into a Python dictionary.
            data = json.load(file)

        # Validate the structure of the stored data.
        if not isinstance(data, dict):
            raise ValueError(
                "Conversation storage must contain a JSON object."
            )

        return data

    def _save(self, data: dict) -> None:
        """
        Persist conversations to the JSON file.
        """

        # Open the storage file for writing.
        with self.storage_path.open(
            "w",
            encoding="utf-8"
        ) as file:

            # Serialize Python data into readable JSON.
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

    def save(
        self,
        conversation_id: str,
        messages: list[dict]
    ) -> None:
        """
        Save or update a conversation.
        """

        # Validate the conversation identifier.
        if not isinstance(conversation_id, str) or not conversation_id.strip():
            raise ValueError("Invalid conversation ID.")

        # Validate the messages collection.
        if not isinstance(messages, list):
            raise ValueError("Messages must be provided as a list.")

        # Create a conversation record.
        self.conversations[conversation_id] = {
            "updated_at": datetime.now(
                timezone.utc
            ).isoformat(),

            # Copy messages to prevent external modifications.
            "messages": deepcopy(messages)
        }

        # Persist the updated storage.
        self._save(self.conversations)

    def load(self, conversation_id: str) -> list[dict] | None:
        """
        Load a conversation by its identifier.
        """

        # Retrieve the requested conversation.
        conversation = self.conversations.get(conversation_id)

        # Return None if the conversation does not exist.
        if conversation is None:
            return None

        # Return a copy of the stored messages.
        return deepcopy(conversation["messages"])

    def list_conversations(self) -> list[dict]:
        """
        Return metadata for all stored conversations.
        """

        # Build a list containing conversation identifiers and timestamps.
        return [
            {
                "conversation_id": conversation_id,
                "updated_at": data["updated_at"]
            }
            for conversation_id, data in self.conversations.items()
        ]

    def delete(self, conversation_id: str) -> bool:
        """
        Delete a stored conversation.
        """

        # Check whether the conversation exists.
        if conversation_id not in self.conversations:
            return False

        # Remove the conversation from memory.
        del self.conversations[conversation_id]

        # Persist the deletion.
        self._save(self.conversations)

        return True