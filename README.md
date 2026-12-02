# Local Data Engineer AI Agent

## Project Overview

A locally running AI Agent designed to assist with Data Engineering, Database Architecture, SQL development, Python programming and data analysis.

The project is built around locally hosted Large Language Models using Ollama. It combines LLM inference, tool calling, conversation history, persistent memory, skills and Retrieval-Augmented Generation (RAG).

The primary objective is to understand and implement the architecture of modern AI Agents while building a practical, extensible local AI application.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Ollama | Local LLM runtime |
| Qwen3 4B | Local conversational LLM |
| nomic-embed-text | Text embedding generation |
| ChromaDB | Persistent vector database |
| Pandas | Data analysis and CSV profiling |
| NumPy | Numerical operations |
| JSON Schema | Tool argument validation |
| Pytest | Automated testing |

## System Environment

- Operating System: Windows 11
- CPU: Intel Core i7-1255U
- RAM: 32 GB
- GPU: Intel Iris Xe
- Python: 3.13
- LLM Runtime: Ollama

All inference and embedding generation are performed locally.

## Project Architecture

The project follows a modular architecture.

```text
LocalDataEngineerAgent/
│
├── agents/
│
├── config/
│   └── settings.py
│
├── core/
│   ├── agent.py
│   ├── conversation.py
│   ├── conversation_storage.py
│   ├── memory.py
│   ├── memory_extractor.py
│   ├── ollama_client.py
│   ├── register_tools.py
│   ├── skills_loader.py
│   └── tool_registry.py
│
├── rag/
│   ├── document_loader.py
│   ├── text_splitter.py
│   ├── embedding_generator.py
│   ├── vector_store.py
│   ├── retriever.py
│   ├── prompt_builder.py
│   └── generator.py
│
├── skills/
│   ├── sql/
│   ├── python/
│   └── data_quality/
│
├── tools/
│   ├── csv_profiler.py
│   └── csv_tool.py
│
├── knowledge_base/
│   ├── sql_server/
│   └── python/
│
├── experiments/
│
├── input/
├── output/
├── memory/
├── conversations/
├── tests/
│
├── AGENTS.md
├── agent.py
├── requirements.txt
└── README.md
```

## Implemented Features

### 1. Local LLM Integration

- Ollama integration through its local HTTP API.
- Qwen3 4B for conversational inference.
- Configurable temperature, token limits and thinking mode.
- Support for tool calling.

### 2. Agent Architecture

- Agent orchestration and execution loop.
- LLM-driven tool selection.
- Tool execution through a centralized registry.
- Multiple tool execution rounds.
- Separation between the Agent, LLM client and tools.

### 3. Tool Calling and Validation

- Centralized tool registry.
- JSON Schema validation.
- Tool argument validation before execution.
- Structured tool execution results.

### 4. Conversation History

- Conversation message management.
- Support for system, user, assistant and tool messages.
- Persistent conversation storage using JSON.
- Conversation loading, listing and deletion.
- Unique conversation identifiers.

### 5. Long-Term Memory

- Persistent memory stored in JSON.
- Memory extraction using an LLM.
- Structured JSON extraction.
- Memory consolidation.
- Detection of added, updated and unchanged facts.

### 6. Skills Architecture

Implemented skill discovery and loading.

Available skills:

- SQL Optimization
- SQL Query Review
- Python Best Practices
- CSV Profiling
- Data Validation

The Agent selects relevant skills based on user input and incorporates their instructions into the LLM context.

### 7. Embeddings

Integrated the local `nomic-embed-text` embedding model through Ollama.

Implemented:

- Text embedding generation.
- 768-dimensional embedding vectors.
- Cosine similarity experiments.
- Semantic similarity comparisons.

### 8. Vector Database

Integrated ChromaDB with persistent local storage.

Implemented:

- Collection creation.
- Document and embedding storage.
- Metadata storage.
- Upsert operations.
- Vector similarity search.
- Metadata filtering.

### 9. Retrieval-Augmented Generation (RAG)

Implemented the fundamental RAG pipeline.

**Document ingestion:**

```text
Documents
    |
    v
Document Loader
    |
    v
Text Splitter
    |
    v
Embedding Generator
    |
    v
ChromaDB
```

**Question answering:**

```text
User Question
    |
    v
Query Embedding
    |
    v
Retriever
    |
    v
Relevant Chunks
    |
    v
Prompt Builder
    |
    v
Qwen3
    |
    v
Generated Answer
```

Implemented RAG components:

- Document loading for TXT and Markdown.
- Character-based text chunking with overlap.
- Embedding generation using `nomic-embed-text`.
- Persistent vector storage using ChromaDB.
- Semantic retrieval.
- RAG prompt construction.
- LLM answer generation using Qwen3.

The current implementation uses a basic retrieval strategy and is intended as the foundation for more advanced RAG techniques.

## Running the Project

### Requirements

- Python 3.13
- Ollama
- Qwen3 4B
- nomic-embed-text

Download the models:

```powershell
ollama pull qwen3:4b
ollama pull nomic-embed-text
```

### Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Run the Agent

```powershell
python agent.py
```

### Run the RAG ingestion pipeline

```powershell
python -m experiments.rag_ingestion_demo
```

This loads the documents, splits them into chunks, generates embeddings and stores them in ChromaDB.

### Run the RAG retrieval experiment

```powershell
python -m experiments.rag_retrieval_demo
```

This retrieves the most relevant chunks for a natural-language question.

### Run the RAG prompt experiment

```powershell
python -m experiments.rag_prompt_demo
```

This constructs a prompt using the retrieved document context.

### Run the complete RAG question-answering pipeline

```powershell
python -m experiments.rag_qa_demo
```

This executes retrieval, prompt construction and LLM generation.

### Run automated tests

```powershell
python -m pytest -v
```

## Development Roadmap

The following capabilities are planned:

- [ ] Improve LLM and Transformer architecture understanding.
- [ ] Improve Agent tool-calling architecture.
- [ ] Integrate RAG directly into the main Agent.
- [ ] Implement better document chunking strategies.
- [ ] Implement advanced RAG retrieval.
- [ ] Add metadata-based retrieval filters.
- [ ] Implement hybrid search.
- [ ] Implement reranking.
- [ ] Add PDF and DOCX document support.
- [ ] Implement Model Context Protocol (MCP).
- [ ] Implement Agent Hooks.
- [ ] Explore Multi-Agent architectures.

## Project Philosophy

The project prioritizes understanding AI architecture through practical implementation.

The goal is not simply to create an AI chatbot, but to understand how LLMs, Agents, tools, memory, embeddings, vector databases and RAG work together to create a complete local AI system.