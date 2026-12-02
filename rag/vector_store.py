import chromadb

# Import the vector database configuration.
from config.settings import (
    VECTOR_DB_DIR,
    VECTOR_COLLECTION_NAME
)


class VectorStore:
    """
    Manage document embeddings using ChromaDB.
    """

    def __init__(self):
        # Create a persistent ChromaDB client.
        # Data will be stored on disk and survive application restarts.
        self.client = chromadb.PersistentClient(
            path=str(VECTOR_DB_DIR)
        )

        # Create the collection if it doesn't exist.
        # Otherwise, connect to the existing collection.
        self.collection = self.client.get_or_create_collection(
            name=VECTOR_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, embedded_chunks: list[dict]) -> None:
        """
        Store embedded chunks in ChromaDB.
        """

        # Do nothing if there are no chunks.
        if not embedded_chunks:
            return

        # Extract the unique IDs from the chunks.
        ids = [
            chunk["chunk_id"]
            for chunk in embedded_chunks
        ]

        # Extract the original text.
        documents = [
            chunk["text"]
            for chunk in embedded_chunks
        ]

        # Extract the metadata.
        metadatas = [
            chunk["metadata"]
            for chunk in embedded_chunks
        ]

        # Extract the numerical embeddings.
        embeddings = [
            chunk["embedding"]
            for chunk in embedded_chunks
        ]

        # Insert or update the records in ChromaDB.
        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings
        )

    def search(
        self,
        query_embedding: list[float],
        n_results: int = 3
    ) -> dict:
        """
        Retrieve the most similar document chunks.
        """

        # Return an empty result if the collection has no documents.
        if self.collection.count() == 0:
            return {
                "ids": [[]],
                "documents": [[]],
                "metadatas": [[]],
                "distances": [[]]
            }

        # Search ChromaDB using the supplied query embedding.
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        # Return the retrieved records.
        return results

    def count(self) -> int:
        """
        Return the number of stored chunks.
        """

        # Ask ChromaDB for the collection size.
        return self.collection.count()