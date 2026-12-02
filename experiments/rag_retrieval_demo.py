# Import the Retriever component.
from rag.retriever import Retriever


# Initialize the Retriever.
retriever = Retriever()


# Define a natural-language question.
query = "How do outdated statistics affect SQL Server performance?"


# Display the original question.
print("=" * 60)
print("USER QUESTION")
print("=" * 60)
print(query)


# Retrieve the three most relevant chunks.
results = retriever.retrieve(
    query=query,
    top_k=3
)


# Display the retrieved information.
print("\n" + "=" * 60)
print("RETRIEVED DOCUMENT CHUNKS")
print("=" * 60)


# Process each retrieved chunk.
for index, result in enumerate(results, start=1):

    # Display the ranking position.
    print(f"\nResult {index}")

    # Display the source document.
    print(f"Source: {result['metadata']['file_name']}")

    # Display the chunk identifier.
    print(f"Chunk ID: {result['chunk_id']}")

    # Display the similarity distance.
    print(f"Distance: {result['distance']:.4f}")

    # Display the retrieved text.
    print(f"Content:\n{result['text']}")