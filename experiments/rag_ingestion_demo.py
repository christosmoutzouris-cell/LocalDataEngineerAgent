from pathlib import Path

# Import our document loader.
from rag.document_loader import load_documents

# Import our text splitter.
from rag.text_splitter import split_text

# Import the embedding generation functions.
from rag.embedding_generator import embed_chunks

# Import the ChromaDB vector store.
from rag.vector_store import VectorStore




# Define the project root directory.
BASE_DIR = Path(__file__).resolve().parent.parent

# Define the knowledge base directory.
KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"


# --------------------------------------------------
# 1. LOAD DOCUMENTS
# --------------------------------------------------

print("=" * 60)
print("DOCUMENT LOADING")
print("=" * 60)

# Load all supported documents.
documents = load_documents(KNOWLEDGE_BASE_DIR)

# Display the number of loaded documents.
print(f"\nDocuments loaded: {len(documents)}")


# --------------------------------------------------
# 2. SPLIT DOCUMENTS INTO CHUNKS
# --------------------------------------------------

print("\n" + "=" * 60)
print("DOCUMENT CHUNKING")
print("=" * 60)

# Initialize the final collection of chunks.
all_chunks = []

# Process each document.
for document in documents:

    # Extract document content.
    content = document["content"]

    # Extract document metadata.
    metadata = document["metadata"]

    # Split the document content.
    chunks = split_text(
        text=content,
        chunk_size=300,
        chunk_overlap=50
    )

    # Display information about the document.
    print(f"\nDocument: {metadata['file_name']}")
    print(f"Generated chunks: {len(chunks)}")

    # Process each generated chunk.
    for index, chunk in enumerate(chunks):

        # Create a record for the chunk.
        chunk_record = {
            "chunk_id": f"{metadata['file_name']}_{index}",
            "text": chunk,
            "metadata": {
                **metadata,
                "chunk_index": index
            }
        }

        # Store the chunk.
        all_chunks.append(chunk_record)

        # Display its contents.
        print(f"\nChunk {index}:")
        print(chunk)


# --------------------------------------------------
# 3. DISPLAY FINAL STATISTICS
# --------------------------------------------------

print("\n" + "=" * 60)
print("INGESTION SUMMARY")
print("=" * 60)

print(f"Documents processed: {len(documents)}")
print(f"Total chunks generated: {len(all_chunks)}")

# 4. GENERATE EMBEDDINGS
print("\n" + "=" * 60)
print("EMBEDDING GENERATION")
print("=" * 60)

# Generate embeddings for all document chunks.
embedded_chunks = embed_chunks(all_chunks)

# Display the number of embedded chunks.
print(f"\nEmbedded chunks: {len(embedded_chunks)}")

# Display information about the first embedding.
if embedded_chunks:

    # Get the first embedded chunk.
    first_chunk = embedded_chunks[0]

    # Display the embedding dimensions.
    print(f"Embedding dimensions: {len(first_chunk['embedding'])}")

    # Display the first 10 numerical values.
    print(f"First 10 values: {first_chunk['embedding'][:10]}")
    
    
# 5. STORE EMBEDDINGS IN CHROMADB
print("\n" + "=" * 60)
print("VECTOR DATABASE STORAGE")
print("=" * 60)

# Initialize the vector database.
vector_store = VectorStore()

# Insert or update all embedded chunks.
vector_store.add_documents(embedded_chunks)

# Display the total number of stored chunks.
print(f"\nStored chunks: {vector_store.count()}")