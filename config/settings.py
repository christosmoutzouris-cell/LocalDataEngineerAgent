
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
