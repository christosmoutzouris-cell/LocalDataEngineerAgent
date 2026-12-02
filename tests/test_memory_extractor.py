from core.memory_extractor import MemoryExtractor


class FakeOllamaClient:
    """Simulate an Ollama response without calling the real LLM."""

    def chat(self, messages, tools=None, think=None, num_predict=None,response_format=None):
    # Simulate the Ollama response.
    # Accept the same arguments as the real OllamaClient.
        return {
            "message": {
                "content": """
                {
                    "facts": {
                        "primary_database": "Oracle",
                        "programming_language": "Python"
                    }
                }
                """
            }
        }


def test_memory_extractor_returns_facts():
    # Create a simulated LLM client.
    client = FakeOllamaClient()

    # Create the memory extractor.
    extractor = MemoryExtractor(client)

    # Extract information from a user message.
    result = extractor.extract(
        "I mainly work with Oracle and Python."
    )

    # Verify that the expected facts were extracted.
    assert result["facts"]["primary_database"] == "Oracle"
    assert result["facts"]["programming_language"] == "Python"