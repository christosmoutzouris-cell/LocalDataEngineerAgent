
import json

from config.settings import (
    INSTRUCTIONS_FILE,
    MAX_TOOL_ROUNDS,
)
from core.ollama_client import OllamaClient
from core.skills_loader import SkillsLoader
from core.tool_registry import ToolRegistry
# Import the conversation manager.
from core.conversation import Conversation
# Import the persistent memory manager.
from core.memory import Memory
# Import the component responsible for extracting facts from messages.
from core.memory_extractor import MemoryExtractor
import time
# Import UUID generation for unique conversation identifiers.
import uuid

# Import the conversation storage component.
from core.conversation_storage import ConversationStorage

# Import the configured conversation storage path.
from config.settings import CONVERSATION_FILE

class Agent:
    """Central orchestrator for the local AI agent."""

    def __init__(
        self,
        client: OllamaClient,
        registry: ToolRegistry,
        skills_loader: SkillsLoader | None = None,
        memory: Memory | None = None,
    ):
        # Store the LLM client and the registry of executable tools.
        self.client = client
        self.registry = registry

        # The SkillsLoader is optional to preserve compatibility with
        # agents or tests that do not use specialist skills.
        self.skills_loader = skills_loader
        self.memory = memory
        # Create the extractor using the existing Ollama client.
        self.memory_extractor = MemoryExtractor(client)
        # Keep the permanent conversation history separate from
        # temporary skill instructions used for individual requests.
        # Initialize the conversation manager with the main instructions.
        self.conversation = Conversation(
            system_prompt=self._load_instructions()
        )
        # Generate a unique identifier for this conversation.
        self.conversation_id = str(uuid.uuid4())
        
        # Initialize persistent conversation storage.
        self.conversation_storage = ConversationStorage(
            CONVERSATION_FILE
        )

    @staticmethod
    def _load_instructions() -> str:
        """Load the agent's main instructions from AGENTS.md."""

        # Fail early if the main instructions file is missing.
        if not INSTRUCTIONS_FILE.is_file():
            raise FileNotFoundError(
                f"Instructions file not found: {INSTRUCTIONS_FILE}"
            )

        # Read the instructions using UTF-8 encoding.
        return INSTRUCTIONS_FILE.read_text(encoding="utf-8")

    def load_conversation(self, conversation_id: str) -> bool:
        """
        Load an existing conversation from persistent storage.
        """
    
        # Retrieve the requested conversation messages.
        messages = self.conversation_storage.load(conversation_id)
    
        # Return False if the conversation does not exist.
        if messages is None:
            return False
    
        # Validate that the stored conversation has a system message.
        if not messages or messages[0].get("role") != "system":
            raise ValueError("Invalid conversation history.")
    
        # Restore the conversation history.
        self.conversation.messages = messages
    
        # Update the active conversation identifier.
        self.conversation_id = conversation_id
    
        return True
    
    def list_conversations(self) -> list[dict]:
        """
        Return all previously stored conversations.
        """
    
        # Retrieve conversation metadata from persistent storage.
        return self.conversation_storage.list_conversations()
    
    
    @staticmethod
    def _extract_tool_call(tool_call: dict) -> tuple[str, dict]:
        """Validate and extract a tool call."""

        # The tool call itself must be a dictionary.
        if not isinstance(tool_call, dict):
            raise ValueError("Invalid tool call format.")

        # Ollama places the requested function inside the "function" key.
        function = tool_call.get("function")

        # Reject malformed function definitions.
        if not isinstance(function, dict):
            raise ValueError("Tool call does not contain a valid function.")

        # Extract the function name and its arguments.
        tool_name = function.get("name")
        arguments = function.get("arguments", {})

        # A valid tool name must be a non-empty string.
        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ValueError("Invalid tool name.")

        # Some model responses may return arguments as a JSON string.
        # Convert that string into a Python dictionary.
        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON tool arguments: {error}"
                ) from error

        # Tool arguments must always be represented by a dictionary.
        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a JSON object.")

        return tool_name, arguments

    def run(self, user_input: str) -> str:
        """Execute a user request using the LLM, skills, and tools."""

        # Reject empty or invalid user input before contacting the LLM.
        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("User input cannot be empty.")

        # Normalize the user's input once and reuse it throughout this run.
        normalized_input = user_input.strip()

        # Start with a copy of the permanent conversation history.
        # This temporary list will be sent to Ollama during this request.
        request_messages = self.conversation.get_messages()
        
        # Retrieve all persistent memory entries.
        memory_data = (
            self.memory.get_all()
            if self.memory is not None
            else {}
        )
        
        # Add stored memory to the temporary LLM context when available.
        if memory_data:
        
            # Convert the memory dictionary into readable JSON.
            memory_context = json.dumps(
                memory_data,
                ensure_ascii=False,
                indent=2,
            )
        
            # Provide the retrieved information to the LLM.
            request_messages.append({
                "role": "system",
                "content": (
                    "The following information is stored in your long-term memory. "
                    "Use it when relevant to the user's request. "
                    "Do not assume information that is not present.\n\n"
                    f"{memory_context}"
                ),
            })

        # Keep track of messages that should become part of the permanent
        # conversation history after the request completes successfully.
        conversation_updates = []

        # Ask the SkillsLoader to identify relevant specialist instructions.
        # If no SkillsLoader was supplied, the agent works without skills.
        
        # Initialize an empty string for specialist instructions.
        skill_instructions = ""
        
        # Check whether a SkillsLoader was provided.
        if self.skills_loader is not None:
        
            # Retrieve detailed skill selection information.
            skill_results = self.skills_loader.select_skills_with_scores(
                normalized_input
            )
        
            # Display the skill selection report.
            if skill_results:
                print("\n[Skill Selection]")
                print("-" * 50)
        
                # Display every selected skill and its matching information.
                for skill in skill_results:
                    print(f"Selected: {skill['name']}")
                    print(f"Score: {skill['score']}")
        
                    # Display every matched trigger or synonym.
                    for match in skill["matched_keywords"]:
                        print(
                            f"Matched: {match['keyword']} "
                            f"({match['source']})"
                        )
        
                    # Display the source document.
                    print(f"Source: {skill['path']}")
                    print("-" * 50)
        
            # Load the instructions of the selected skills.
            # Extract the selected skill IDs from the detailed selection results.
            selected_skill_ids = [
                skill["id"]
                for skill in skill_results
            ]

            # Load instructions without repeating the matching process.
            skill_instructions = self.skills_loader.load_skills_by_ids(
                selected_skill_ids
            )
        
        
            # Add the selected skill instructions only to the temporary
            # request context. They are not added to self.messages.
            if skill_instructions:
                request_messages.append({
                    "role": "system",
                    "content": (
                        "The following specialist skill instructions apply "
                        "to the current user request:\n\n"
                        f"{skill_instructions}"
                    ),
                })

        # Add the user's message to the temporary request context.
        user_message = {
            "role": "user",
            "content": normalized_input,
        }
        # Add it to the temporary context sent to Ollama.
        request_messages.append(user_message)
        
        # Keep it in the transaction buffer for later storage.
        conversation_updates.append(user_message)
        
        # Extract potentially useful long-term facts from the user's message.
        # Extract potentially useful long-term facts from the user's message.
        # Extract potentially useful long-term facts from the user's message.
        if self.memory is not None:
        
            # Start measuring the memory extraction duration.
            extraction_start = time.perf_counter()
        
            print("\n[Memory] Extracting information...")
        
            try:
                # Ask the local LLM to identify durable information.
                extracted_data = self.memory_extractor.extract(normalized_input)
        
                # Retrieve the extracted facts.
                facts = extracted_data.get("facts", {})
        
                # Consolidate extracted facts with the existing long-term memory.
                changes = self.memory.consolidate(facts)
                
                # Display the memory changes for debugging.
                print(f"[Memory] Consolidation results: {changes}")
        
                # Display the extracted facts for debugging.
                print(f"[Memory] Extracted facts: {facts}")
        
            finally:
                # Calculate and display the extraction duration.
                elapsed = time.perf_counter() - extraction_start
                print(f"[Memory] Extraction time: {elapsed:.2f} seconds")

        # # Store the user's message in the conversation manager.
        # self.conversation.add_message(
        #     role="user",
        #     content=normalized_input,
        # )

        # Retrieve the available tool definitions from the registry.
        tool_definitions = self.registry.get_tool_definitions()

        # Allow the LLM to request tools over multiple execution rounds.
        for round_number in range(MAX_TOOL_ROUNDS + 1):

            # Send the complete temporary context to Ollama.
            # This includes the selected skills and any previous tool results.
            response = self.client.chat(
                messages=request_messages,
                tools=tool_definitions if tool_definitions else None,
            )

            # Extract the assistant's message from the response.
            message = response.get("message")

            # Validate the structure returned by Ollama.
            if not isinstance(message, dict):
                raise RuntimeError(
                    "Ollama returned an invalid message."
                )

            # Extract the normal text response and any requested tool calls.
            content = message.get("content", "")
            tool_calls = message.get("tool_calls") or []

            # The assistant's content must be a string.
            if not isinstance(content, str):
                raise RuntimeError(
                    "Ollama returned content in an invalid format."
                )

            # If no tools were requested, the assistant has completed
            # its response and the request can be finalized.
            if not tool_calls:

                # Detect responses that were cut off by the token limit.
                if response.get("done_reason") == "length":
                    raise RuntimeError(
                        "The model reached its token limit before "
                        "completing the response. Increase NUM_PREDICT."
                    )

                # Remove unnecessary whitespace from the final answer.
                answer = content.strip()

                # Reject empty final responses.
                if not answer:
                    thinking = message.get("thinking", "")

                    # Handle missing or non-string thinking values safely.
                    thinking_length = (
                        len(thinking)
                        if isinstance(thinking, str)
                        else 0
                    )

                    raise RuntimeError(
                        "The model returned an empty final response. "
                        f"Thinking length: {thinking_length}. "
                        "No tool call was provided."
                    )

                # Prepare the final assistant message.
                assistant_message = {
                    "role": "assistant",
                    "content": answer,
                }

  
                # Add the final response to the transaction buffer.
                conversation_updates.append(assistant_message)
                
                # Permanently store the complete interaction.
                # This includes user, assistant tool calls, tool results and final answer.
                self.conversation.add_messages(conversation_updates)
                # Persist the complete conversation history.
                self.conversation_storage.save(
                    self.conversation_id,
                    self.conversation.get_messages()
                )
                                # Return the answer to the caller.
                return answer

            # Stop the agent if the maximum number of tool rounds is reached.
            if round_number >= MAX_TOOL_ROUNDS:
                raise RuntimeError(
                    "Maximum tool execution rounds exceeded."
                )

            # Preserve the assistant message containing the tool calls
            # in the temporary context so Ollama can continue the exchange.
            request_messages.append(message)

            # Also record the assistant's tool-call message for permanent
            # conversation history after successful completion.
            conversation_updates.append(message)


            # Execute every tool requested in this assistant response.
            for tool_call in tool_calls:

                # Extract and validate the requested tool and its arguments.
                tool_name, arguments = self._extract_tool_call(tool_call)

                # Display the requested tool and arguments for debugging.
                print(f"\n[Tool requested] {tool_name}")
                print(f"[Arguments] {arguments}")

                # Execute the tool through the controlled registry.
                result = self.registry.execute(
                    name=tool_name,
                    arguments=arguments,
                )

                # Display the tool result for debugging.
                print(f"[Tool result] {result}")

                # Convert the tool result into JSON for the next LLM call.
                tool_message = {
                    "role": "tool",
                    "tool_name": tool_name,
                    "content": json.dumps(
                        result,
                        ensure_ascii=False,
                        default=str,
                    ),
                }

                # Add the result to the temporary context so the LLM
                # can use it when generating the final response.
                request_messages.append(tool_message)

                # Record the tool result for permanent history after success.
                conversation_updates.append(tool_message)


        # This should only be reached if the execution loop exits unexpectedly.
        raise RuntimeError(
            "Agent stopped unexpectedly."
        )
