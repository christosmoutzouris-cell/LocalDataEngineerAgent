import json
import urllib.request
import math


# Ollama embedding API endpoint.
OLLAMA_URL = "http://localhost:11434/api/embeddings"

# Dedicated embedding model.
MODEL = "nomic-embed-text"


# Sentences we want to compare.
sentences = [
    "I primarily work with SQL Server.",
    "My main database is Microsoft SQL Server.",
    "I develop applications using Oracle Database.",
    "I enjoy cooking Italian food."
]


def generate_embedding(text: str) -> list[float]:
    """
    Convert text into a numerical embedding vector.
    """

    # Prepare the API request.
    payload = {
        "model": MODEL,
        "prompt": text
    }

    # Convert the request into JSON bytes.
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

        # Parse the JSON response.
        response_data = json.loads(response.read().decode("utf-8"))

    # Return the numerical vector.
    return response_data["embedding"]


def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float]
) -> float:
    """
    Calculate cosine similarity between two vectors.
    """

    # Calculate the dot product.
    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    # Calculate the magnitude of the first vector.
    magnitude_a = math.sqrt(
        sum(a * a for a in vector_a)
    )

    # Calculate the magnitude of the second vector.
    magnitude_b = math.sqrt(
        sum(b * b for b in vector_b)
    )

    # Prevent division by zero.
    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    # Calculate and return cosine similarity.
    return dot_product / (magnitude_a * magnitude_b)


# Generate an embedding for each sentence.
embeddings = {}

for sentence in sentences:

    # Convert the sentence into a vector.
    embeddings[sentence] = generate_embedding(sentence)


# Compare every sentence against every other sentence.
print("\nCOSINE SIMILARITY RESULTS\n")

for i in range(len(sentences)):

    for j in range(i + 1, len(sentences)):

        # Retrieve the two embeddings.
        vector_a = embeddings[sentences[i]]
        vector_b = embeddings[sentences[j]]

        # Calculate similarity.
        similarity = cosine_similarity(vector_a, vector_b)

        # Display the result.
        print(f"Sentence A: {sentences[i]}")
        print(f"Sentence B: {sentences[j]}")
        print(f"Similarity: {similarity:.4f}")
        print("-" * 70)