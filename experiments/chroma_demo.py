import chromadb
import json
import urllib.request


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

# Define the local Ollama embedding API.
OLLAMA_URL = "http://localhost:11434/api/embeddings"

# Select the embedding model.
EMBEDDING_MODEL = "nomic-embed-text"

# Define where ChromaDB will store its persistent data.
CHROMA_PATH = "./vector_db"


# --------------------------------------------------
# 2. EMBEDDING GENERATION
# --------------------------------------------------

def generate_embedding(text: str) -> list[float]:
    """
    Convert text into a numerical vector using Ollama.
    """

    # Prepare the request payload.
    payload = {
        "model": EMBEDDING_MODEL,
        "prompt": text
    }

    # Convert the payload into JSON bytes.
    data = json.dumps(payload).encode("utf-8")

    # Create the HTTP request.
    request = urllib.request.Request(
        OLLAMA_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    # Send the request to Ollama.
    with urllib.request.urlopen(request, timeout=120) as response:

        # Parse the response.
        response_data = json.loads(response.read().decode("utf-8"))

    # Return the generated vector.
    return response_data["embedding"]


# --------------------------------------------------
# 3. INITIALIZE CHROMADB
# --------------------------------------------------

# Create a persistent ChromaDB client.
client = chromadb.PersistentClient(path=CHROMA_PATH)

# Create a collection or retrieve it if it already exists.
collection = client.get_or_create_collection(
    name="data_engineering_documents",
    metadata={"description": "Data engineering learning collection"}
)


# --------------------------------------------------
# 4. DEFINE DOCUMENTS
# --------------------------------------------------

# These are the documents we want to store.
documents = [
    {
        "id": "doc_001",
        "text": "SQL Server indexes improve query performance by reducing the amount of data that must be scanned.",
        "category": "sql"
    },
    {
        "id": "doc_002",
        "text": "Oracle execution plans help database developers understand how SQL statements are executed.",
        "category": "sql"
    },
    {
        "id": "doc_003",
        "text": "Python pandas provides powerful functionality for data cleaning and transformation.",
        "category": "python"
    },
    {
        "id": "doc_004",
        "text": "ETL pipelines extract data from sources, transform it and load it into target systems.",
        "category": "data_engineering"
    },
    {
        "id": "doc_005",
        "text": "SQL Server query optimization involves indexing, execution plans and efficient joins.",
        "category": "sql"
    }
]


# --------------------------------------------------
# 5. GENERATE EMBEDDINGS AND STORE DOCUMENTS
# --------------------------------------------------

for document in documents:

    # Generate an embedding for the document text.
    embedding = generate_embedding(document["text"])

    # Store the document, embedding and metadata in ChromaDB.
    collection.upsert(
        ids=[document["id"]],
        documents=[document["text"]],
        embeddings=[embedding],
        metadatas=[{"category": document["category"]}]
    )

    print(f"Stored: {document['id']}")


# --------------------------------------------------
# 6. VERIFY STORED DATA
# --------------------------------------------------

# Retrieve documents, metadata and their numerical embeddings.
stored_data = collection.get(
    include=["documents", "metadatas", "embeddings"]
)

# Display the number of dimensions of the first embedding.
print("\nEMBEDDING DIMENSIONS:")
print(len(stored_data["embeddings"][0]))

# Display the first 10 numerical values.
print("\nFIRST 10 EMBEDDING VALUES:")
print(stored_data["embeddings"][0][:10])

print("\nTOTAL STORED DOCUMENTS:")
print(collection.count())

print("\nSTORED DOCUMENTS:")
print(stored_data)


# --------------------------------------------------
# 7. PERFORM SEMANTIC SEARCH
# --------------------------------------------------

# Define a natural-language search query.
query = "How can I improve SQL Server query performance?"

# Convert the query into an embedding.
query_embedding = generate_embedding(query)

# Search only documents belonging to the SQL category.
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=3,
    where={"category": "sql"}
)

# Display the retrieved documents.
print("\nSEARCH QUERY:")
print(query)

print("\nSEARCH RESULTS:")

for i, document in enumerate(results["documents"][0]):

    # Retrieve the corresponding metadata.
    metadata = results["metadatas"][0][i]

    # Retrieve the distance calculated by ChromaDB.
    distance = results["distances"][0][i]

    print(f"\nResult {i + 1}")
    print(f"Document: {document}")
    print(f"Category: {metadata['category']}")
    print(f"Distance: {distance:.4f}")