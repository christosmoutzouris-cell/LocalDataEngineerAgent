# Import the embedding generator.
from rag.embedding_generator import generate_embedding

# Import our ChromaDB vector store.
from rag.vector_store import VectorStore


class Retriever:
    """
    Retrieve relevant document chunks from the vector database.
    """

    def __init__(self, vector_store: VectorStore | None = None):
        # Use the supplied vector store or create a new one.
        self.vector_store = vector_store or VectorStore()

    def retrieve(
        self,
        query: str,
        top_k: int = 3
    ) -> list[dict]:
        """
        Find the most relevant chunks for a user question.
        """

        # Validate the user's question.
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string.")

        # Validate the number of results requested.
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        # Convert the user's question into an embedding.
        query_embedding = generate_embedding(query)

        # Search ChromaDB using the query embedding.
        results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=top_k
        )

        # Initialize the list of retrieved chunks.
        retrieved_chunks = []

        # ChromaDB returns results grouped by query.
        # We submitted one query, so we read the first group.
        ids = results["ids"][0]
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        # Combine the retrieved information into individual records.
        for index in range(len(ids)):

            # Create a structured result for each retrieved chunk.
            chunk = {
                "chunk_id": ids[index],
                "text": documents[index],
                "metadata": metadatas[index],
                "distance": distances[index]
            }

            # Add the chunk to the results.
            retrieved_chunks.append(chunk)

        # Return the retrieved chunks.
        return retrieved_chunks