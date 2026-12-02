# Import the Retriever.
from rag.retriever import Retriever

# Import the Prompt Builder.
from rag.prompt_builder import build_rag_prompt

# Import the RAG Generator.
from rag.generator import RAGGenerator


# Define the user's question.
query = "How do outdated statistics affect SQL Server performance?"


# 1. RETRIEVAL
print("=" * 60)
print("STEP 1: RETRIEVAL")
print("=" * 60)

# Initialize the Retriever.
retriever = Retriever()

# Retrieve the three most relevant chunks.
retrieved_chunks = retriever.retrieve(
    query=query,
    top_k=3
)

print(f"Retrieved chunks: {len(retrieved_chunks)}")


# 2. PROMPT BUILDING
print("\n" + "=" * 60)
print("STEP 2: PROMPT BUILDING")
print("=" * 60)

# Combine the question and retrieved context.
prompt = build_rag_prompt(
    query=query,
    retrieved_chunks=retrieved_chunks
)

print("RAG prompt successfully constructed.")


# 3. LLM GENERATION
print("\n" + "=" * 60)
print("STEP 3: LLM GENERATION")
print("=" * 60)

# Initialize the generator.
generator = RAGGenerator()

# Generate the answer using Qwen3.
answer = generator.generate(prompt)


# 4. DISPLAY FINAL ANSWER
print("\n" + "=" * 60)
print("RAG ANSWER")
print("=" * 60)

print(answer)