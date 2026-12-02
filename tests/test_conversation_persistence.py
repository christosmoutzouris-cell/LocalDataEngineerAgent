from core.agent import Agent
from core.conversation_storage import ConversationStorage
from core.conversation import Conversation


class FakeOllamaClient:
    """Simulate the Ollama client without making API requests."""

    pass


class FakeToolRegistry:
    """Simulate the tool registry without executing tools."""

    pass


def test_conversation_survives_new_agent_instance(tmp_path):

    # Create temporary storage for this test.
    storage_path = tmp_path / "conversations.json"

    # Initialize the first storage instance.
    storage1 = ConversationStorage(storage_path)

    # Create the first agent with fake dependencies.
    agent1 = Agent(
        client=FakeOllamaClient(),
        registry=FakeToolRegistry()
    )

    # Replace its storage with the temporary test storage.
    agent1.conversation_storage = storage1

    # Add a user message.
    agent1.conversation.add_message(
        "user",
        "I primarily work with SQL Server."
    )

    # Add an assistant response.
    agent1.conversation.add_message(
        "assistant",
        "Understood. Your primary database is SQL Server."
    )

    # Persist the conversation.
    storage1.save(
        agent1.conversation_id,
        agent1.conversation.get_messages()
    )

    # Create a completely new agent instance.
    agent2 = Agent(
        client=FakeOllamaClient(),
        registry=FakeToolRegistry()
    )

    # Connect the new agent to the same storage file.
    agent2.conversation_storage = ConversationStorage(storage_path)

    # Load the previous conversation.
    loaded = agent2.load_conversation(agent1.conversation_id)

    # Verify successful restoration.
    assert loaded is True

    # Verify that both agents use the same conversation ID.
    assert agent2.conversation_id == agent1.conversation_id

    # Verify that the complete history was restored.
    assert agent2.conversation.get_messages() == (
        agent1.conversation.get_messages()
    )