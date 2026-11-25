
import sys

from core.agent import Agent
from core.ollama_client import OllamaClient
from core.register_tools import create_tool_registry


def main():
    registry = create_tool_registry()
    client = OllamaClient()

    agent = Agent(
        client=client,
        registry=registry,
    )

    print("=" * 60)
    print("LOCAL DATA ENGINEER AGENT")
    print("Model: qwen3:4b")
    print("Available tools:", registry.list_tools())
    print("=" * 60)

    if len(sys.argv) > 1:
        user_request = " ".join(sys.argv[1:])
    else:
        user_request = input("\nWhat would you like me to do? ")

    try:
        response = agent.run(user_request)

        print("\n" + "=" * 60)
        print("AGENT RESPONSE")
        print("=" * 60)
        print(response)

    except Exception as error:
        print(f"\nAgent error: {error}")


if __name__ == "__main__":
    main()
