# Import the Retriever.
from rag.retriever import Retriever

# Import the Prompt Builder.
from rag.prompt_builder import build_rag_prompt


# Define the user's question.
query = "How do outdated statistics affect SQL Server performance?"


# Initialize the Retriever.
retriever = Retriever()


# Retrieve the three most relevant chunks.
retrieved_chunks = retriever.retrieve(
    query=query,
    top_k=3
)


# Build the RAG prompt.
prompt = build_rag_prompt(
    query=query,
    retrieved_chunks=retrieved_chunks
)


# Display the generated prompt.
print("=" * 60)
print("GENERATED RAG PROMPT")
print("=" * 60)

print(prompt)