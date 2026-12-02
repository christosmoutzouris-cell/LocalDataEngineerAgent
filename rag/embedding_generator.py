import requests

# Import the embedding model and API endpoint from project settings.
from config.settings import (
    EMBEDDING_MODEL,
    OLLAMA_EMBEDDING_ENDPOINT
)


def generate_embedding(text: str) -> list[float]:
    """
    Convert a text string into a numerical embedding vector.
    """

    # Validate that the input is a non-empty string.
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Text must be a non-empty string.")

    # Prepare the request payload for Ollama.
    payload = {
        "model": EMBEDDING_MODEL,
        "prompt": text
    }

    # Send the text to Ollama and request its embedding.
    response = requests.post(
        OLLAMA_EMBEDDING_ENDPOINT,
        json=payload,
        timeout=120
    )

    # Raise an exception if the HTTP request failed.
    response.raise_for_status()

    # Convert the JSON response into a Python dictionary.
    result = response.json()

    # Extract the numerical embedding vector.
    embedding = result.get("embedding")

    # Validate the returned embedding.
    if not isinstance(embedding, list) or not embedding:
        raise ValueError("Ollama returned an invalid embedding.")

    # Return the numerical vector.
    return embedding


def embed_chunks(chunks: list[dict]) -> list[dict]:
    """
    Generate an embedding for every text chunk.
    Preserve the original text and metadata.
    """

    # Initialize the collection of embedded chunks.
    embedded_chunks = []

    # Process each chunk individually.
    for chunk in chunks:

        # Generate the embedding from the chunk's text.
        embedding = generate_embedding(chunk["text"])

        # Create a new record containing the original data and vector.
        embedded_chunk = {
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "metadata": chunk["metadata"],
            "embedding": embedding
        }

        # Add the embedded chunk to the resulting collection.
        embedded_chunks.append(embedded_chunk)

    # Return all chunks together with their embeddings.
    return embedded_chunks