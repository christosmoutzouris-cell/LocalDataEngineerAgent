import json

import pytest

from core.memory import Memory


def test_memory_creates_storage_file(tmp_path):
    # Define a temporary location for memory storage.
    storage_path = tmp_path / "memory" / "memory.json"

    # Initialize the Memory component.
    memory = Memory(storage_path)

    # Verify that the storage file was created.
    assert storage_path.exists()

    # Verify that memory starts empty.
    assert memory.get_all() == {}


def test_memory_remember_and_recall(tmp_path):
    # Initialize memory using a temporary JSON file.
    memory = Memory(tmp_path / "memory.json")

    # Store a database preference.
    memory.remember("database", "SQL Server")

    # Retrieve the stored preference.
    assert memory.recall("database") == "SQL Server"


def test_memory_persists_between_instances(tmp_path):
    # Define the persistent storage location.
    storage_path = tmp_path / "memory.json"

    # Create the first memory instance.
    memory1 = Memory(storage_path)

    # Store information.
    memory1.remember("language", "Python")

    # Create another instance using the same file.
    memory2 = Memory(storage_path)

    # Verify that the second instance loads existing information.
    assert memory2.recall("language") == "Python"


def test_memory_forget(tmp_path):
    # Initialize memory.
    memory = Memory(tmp_path / "memory.json")

    # Store information.
    memory.remember("database", "Oracle")

    # Delete the stored information.
    result = memory.forget("database")

    # Verify that deletion succeeded.
    assert result is True

    # Verify that the information no longer exists.
    assert memory.recall("database") is None


def test_memory_clear(tmp_path):
    # Initialize memory.
    memory = Memory(tmp_path / "memory.json")

    # Store multiple entries.
    memory.remember("database", "Oracle")
    memory.remember("language", "Python")

    # Delete all stored information.
    memory.clear()

    # Verify that memory is empty.
    assert memory.get_all() == {}


def test_memory_rejects_empty_key(tmp_path):
    # Initialize memory.
    memory = Memory(tmp_path / "memory.json")

    # Verify that empty keys are rejected.
    with pytest.raises(ValueError):
        memory.remember("", "SQL Server")