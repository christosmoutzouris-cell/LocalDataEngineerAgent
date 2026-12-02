import pytest

from core.conversation import Conversation


def test_conversation_initializes_with_system_prompt():

    # Create a conversation.
    conversation = Conversation("You are a Data Engineer.")

    # Retrieve its messages.
    messages = conversation.get_messages()

    # Verify the system message.
    assert len(messages) == 1
    assert messages[0]["role"] == "system"


def test_conversation_adds_user_message():

    # Initialize a conversation.
    conversation = Conversation("System instructions.")

    # Add a user message.
    conversation.add_message("user", "Hello.")

    # Verify the stored message.
    messages = conversation.get_messages()

    assert messages[-1]["role"] == "user"
    assert messages[-1]["content"] == "Hello."


def test_conversation_adds_assistant_message():

    # Initialize a conversation.
    conversation = Conversation("System instructions.")

    # Add an assistant response.
    conversation.add_message("assistant", "Hello!")

    # Verify the assistant message.
    messages = conversation.get_messages()

    assert messages[-1]["role"] == "assistant"


def test_conversation_rejects_invalid_role():

    # Initialize a conversation.
    conversation = Conversation("System instructions.")

    # Unsupported roles must raise an exception.
    with pytest.raises(ValueError):
        conversation.add_message("invalid", "Test")


def test_conversation_clear_preserves_system_prompt():

    # Initialize a conversation.
    conversation = Conversation("System instructions.")

    # Add messages.
    conversation.add_message("user", "Hello.")
    conversation.add_message("assistant", "Hi!")

    # Clear the conversation.
    conversation.clear()

    # Verify that only the system message remains.
    messages = conversation.get_messages()

    assert len(messages) == 1
    assert messages[0]["role"] == "system"


def test_get_messages_returns_copy():

    # Initialize a conversation.
    conversation = Conversation("System instructions.")

    # Retrieve the messages.
    messages = conversation.get_messages()

    # Modify the returned list.
    messages.append({
        "role": "user",
        "content": "External modification."
    })

    # The internal history must remain unchanged.
    assert len(conversation.get_messages()) == 1