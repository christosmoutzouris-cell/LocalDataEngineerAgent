
import sys
from pathlib import Path

from core.agent import Agent
from core.ollama_client import OllamaClient
from core.register_tools import create_tool_registry
from core.skills_loader import SkillsLoader
# Import the persistent memory component.
from core.memory import Memory

# Import the configured memory storage location.
from config.settings import MEMORY_FILE


def main():
    # Create the registry containing all approved executable tools.
    registry = create_tool_registry()

    # Initialize the client responsible for communicating with Ollama.
    client = OllamaClient()

    # Locate the project's root directory.
    # __file__ refers to this agent.py file.
    project_root = Path(__file__).resolve().parent

    # Build the path to the directory containing the skill documents.
    skills_directory = project_root / "skills"

    # Initialize the SkillsLoader.
    # It discovers and validates all skills registered in skills/SKILL.md.
    skills_loader = SkillsLoader(skills_directory)
    memory = Memory(MEMORY_FILE)

    # Create the Agent and inject its required components.
    # The Agent can now select and load relevant skills for each request.
    agent = Agent(
    client=client,
    registry=registry,
    skills_loader=skills_loader,
    memory=memory,
)

    # Display basic application information.
    print("=" * 60)
    print("LOCAL DATA ENGINEER AGENT")
    print("Model: qwen3:4b")

    # Display the registered tools.
    print("Available tools:", registry.list_tools())

    # Display the skills discovered by the SkillsLoader.
    print("Available skills:", len(skills_loader.list_skills()))

    # Display the skill identifiers for easier debugging.
    print(
        "Skill names:",
        [skill["id"] for skill in skills_loader.list_skills()],
    )

    print("=" * 60)

    # Accept a request from command-line arguments when provided.
    # Otherwise, prompt the user interactively.
    if len(sys.argv) > 1:
        user_request = " ".join(sys.argv[1:])
    else:
        user_request = input("\nWhat would you like me to do? ")

    try:
        # Execute the request through the Agent.
        # Relevant skills are selected automatically.
        response = agent.run(user_request)

        # Display the final response.
        print("\n" + "=" * 60)
        print("AGENT RESPONSE")
        print("=" * 60)
        print(response)

    except Exception as error:
        # Display errors without exposing an unhandled traceback.
        print(f"\nAgent error: {error}")


# Execute main() only when this file is run directly.
if __name__ == "__main__":
    main()
