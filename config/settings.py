
from pathlib import Path


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"

INSTRUCTIONS_FILE = BASE_DIR / "AGENTS.md"

# Ollama configuration
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_CHAT_ENDPOINT = f"{OLLAMA_BASE_URL}/api/chat"

MODEL = "qwen3:4b"

# Model parameters
TEMPERATURE = 0.2
NUM_PREDICT = 1500
THINK = True

# Agent configuration
REQUEST_TIMEOUT = 180
MAX_TOOL_ROUNDS = 5


# Define the directory used for persistent agent memory.
MEMORY_DIR = BASE_DIR / "memory"

# Define the JSON file used to store long-term memory.
MEMORY_FILE = MEMORY_DIR / "memory.json"

# Directory used for persistent conversation storage.
CONVERSATION_DIR = BASE_DIR / "conversations"

# JSON file containing all stored conversations.
CONVERSATION_FILE = CONVERSATION_DIR / "conversations.json"

# Define the local model used to generate text embeddings.
EMBEDDING_MODEL = "nomic-embed-text"

# Define the Ollama embedding API endpoint.
OLLAMA_EMBEDDING_ENDPOINT = f"{OLLAMA_BASE_URL}/api/embeddings"

# Define where ChromaDB will persist its vector database.
VECTOR_DB_DIR = BASE_DIR / "vector_db"

# Define the name of our RAG collection.
VECTOR_COLLECTION_NAME = "data_engineering_knowledge"