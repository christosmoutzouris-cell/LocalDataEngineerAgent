# Import the Ollama client and memory extractor.
from core.ollama_client import OllamaClient
from core.memory_extractor import MemoryExtractor

# Initialize the local LLM client.
client = OllamaClient()

# Initialize the memory extraction component.
extractor = MemoryExtractor(client)

# Test a message containing a correction.
message = "I now primarily work with SQL Server instead of Oracle."

# Extract facts using the local LLM.
result = extractor.extract(message)

# Display the extracted information.
print("\nExtracted facts:")
print(result)