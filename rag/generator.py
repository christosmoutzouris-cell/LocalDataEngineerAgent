# Import the existing Ollama client.
from core.ollama_client import OllamaClient


class RAGGenerator:
    """
    Generate answers using an LLM and retrieved context.
    """

    def __init__(self, client=None):
        # Reuse an existing client or create a new one.
        self.client = client or OllamaClient()

    def generate(self, prompt: str) -> str:
        """
        Send the RAG prompt to the LLM and return its answer.
        """

        # Validate the prompt.
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt must be a non-empty string.")

        # Construct the messages using the chat API format.
        messages = [
            {
                "role": "user",
                "content": prompt
            }
        ]

        # Send the prompt to the local LLM.
        response = self.client.chat(
            messages=messages,
            tools=None
        )

        # Extract the assistant's message.
        message = response.get("message", {})

        # Extract the generated answer.
        answer = message.get("content", "")

        # Validate the generated answer.
        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("The LLM returned an empty answer.")

        # Return the final answer.
        return answer.strip()