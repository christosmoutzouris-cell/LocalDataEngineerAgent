import json

from core.conversation_storage import ConversationStorage


def test_storage_creates_file(tmp_path):

    # Initialize storage using a temporary directory.
    storage_path = tmp_path / "conversations.json"

    storage = ConversationStorage(storage_path)

    # Verify that the JSON file was created.
    assert storage_path.exists()

    # Verify that storage starts empty.
    assert storage.conversations == {}


def test_save_and_load_conversation(tmp_path):

    # Initialize conversation storage.
    storage = ConversationStorage(
        tmp_path / "conversations.json"
    )

    # Define a sample conversation.
    messages = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi"}
    ]

    # Save the conversation.
    storage.save("conversation_1", messages)

    # Load the saved conversation.
    result = storage.load("conversation_1")

    # Verify that the messages were preserved.
    assert result == messages


def test_persistence_between_instances(tmp_path):

    # Define the persistent storage location.
    storage_path = tmp_path / "conversations.json"

    # Create the first storage instance.
    storage1 = ConversationStorage(storage_path)

    # Save a conversation.
    storage1.save(
        "conversation_1",
        [{"role": "user", "content": "Hello"}]
    )

    # Create a completely new storage instance.
    storage2 = ConversationStorage(storage_path)

    # Verify that the second instance loads the previous data.
    assert storage2.load("conversation_1") == [
        {"role": "user", "content": "Hello"}
    ]


def test_delete_conversation(tmp_path):

    # Initialize storage.
    storage = ConversationStorage(
        tmp_path / "conversations.json"
    )

    # Save a conversation.
    storage.save("conversation_1", [])

    # Delete the conversation.
    result = storage.delete("conversation_1")

    # Verify successful deletion.
    assert result is True

    # Verify that the conversation no longer exists.
    assert storage.load("conversation_1") is None


def test_list_conversations(tmp_path):

    # Initialize storage.
    storage = ConversationStorage(
        tmp_path / "conversations.json"
    )

    # Save two conversations.
    storage.save("conversation_1", [])
    storage.save("conversation_2", [])

    # Retrieve the conversation metadata.
    result = storage.list_conversations()

    # Verify that both conversations are listed.
    assert len(result) == 2

    # Verify that the identifiers are correct.
    assert {
        item["conversation_id"]
        for item in result
    } == {
        "conversation_1",
        "conversation_2"
    }