import json

from pathlib import Path


class Memory:
    """
    Manage persistent long-term memory for the AI agent.

    Memory is stored locally in a JSON file.
    """

    def __init__(self, storage_path: Path):
        # Store the location of the persistent memory file.
        self.storage_path = Path(storage_path)

        # Create the parent directory if it does not exist.
        self.storage_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        # Create an empty memory file during initialization.
        if not self.storage_path.exists():
            self._save({})

        # Load the existing memory into the component.
        self.data = self._load()

    def _load(self) -> dict:
        """
        Load memory from the JSON file.
        """

        # Open the memory file using UTF-8 encoding.
        with self.storage_path.open("r", encoding="utf-8") as file:

            # Convert the JSON content into a Python dictionary.
            data = json.load(file)

        # Ensure that the stored data has the expected structure.
        if not isinstance(data, dict):
            raise ValueError("Memory file must contain a JSON object.")

        return data

    def consolidate(self, facts: dict) -> dict:
        """
        Consolidate extracted facts with existing memory.
    
        The method updates memory only when a valid new value
        is provided for an existing or new key.
        """
    
        # Validate that the input contains a dictionary.
        if not isinstance(facts, dict):
            raise ValueError("Facts must be provided as a dictionary.")
    
        # Track which facts were added, updated or ignored.
        changes = {
            "added": {},
            "updated": {},
            "unchanged": {},
            "ignored": {}
        }
    
        # Process each extracted fact individually.
        for key, value in facts.items():
    
            # Reject invalid keys.
            if not isinstance(key, str) or not key.strip():
                changes["ignored"][str(key)] = "Invalid key."
                continue
    
            # Reject unsupported value types.
            if not isinstance(value, (str, int, float, bool)):
                changes["ignored"][key] = "Invalid value type."
                continue
    
            # Normalize the key.
            key = key.strip()
    
            # Ignore empty string values.
            if isinstance(value, str) and not value.strip():
                changes["ignored"][key] = "Empty value."
                continue
    
            # Check whether the fact already exists.
            if key not in self.data:
    
                # Store a completely new fact.
                self.data[key] = value
                changes["added"][key] = value
    
            elif self.data[key] == value:
    
                # Avoid unnecessary writes for identical values.
                changes["unchanged"][key] = value
    
            else:
    
                # Update an existing fact with the new value.
                old_value = self.data[key]
                self.data[key] = value
    
                changes["updated"][key] = {
                    "old": old_value,
                    "new": value
                }
    
        # Persist changes only if memory was modified.
        if changes["added"] or changes["updated"]:
            self._save(self.data)
    
        # Return a report describing the consolidation.
        return changes

    def _save(self, data: dict) -> None:
        """
        Persist memory to the JSON file.
        """

        # Open the file in write mode.
        with self.storage_path.open("w", encoding="utf-8") as file:

            # Serialize the dictionary into readable JSON.
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4,
            )

    def remember(self, key: str, value) -> None:
        """
        Store or update a memory entry.
        """

        # Validate the memory key.
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Memory key cannot be empty.")

        # Update the in-memory dictionary.
        self.data[key.strip()] = value

        # Persist the updated memory.
        self._save(self.data)

    def recall(self, key: str):
        """
        Retrieve a memory entry by its key.
        """

        # Return the stored value or None if it does not exist.
        return self.data.get(key)

    def get_all(self) -> dict:
        """
        Return all stored memory entries.
        """

        # Return a copy to prevent external modifications.
        return dict(self.data)

    def forget(self, key: str) -> bool:
        """
        Delete a memory entry.
        """

        # Check whether the requested key exists.
        if key not in self.data:
            return False

        # Remove the entry from memory.
        del self.data[key]

        # Persist the updated dictionary.
        self._save(self.data)

        return True

    def clear(self) -> None:
        """
        Delete all stored memory entries.
        """

        # Reset the in-memory dictionary.
        self.data = {}

        # Persist the empty memory.
        self._save(self.data)