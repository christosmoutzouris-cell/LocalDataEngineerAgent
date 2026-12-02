import json
import urllib.request

# Define the Ollama embedding API endpoint.
OLLAMA_URL = "http://localhost:11434/api/embeddings"

# Select the embedding model.
MODEL = "nomic-embed-text"

# Define the text we want to convert into a vector.
TEXT = "I primarily work with SQL Server."


# Prepare the request payload.
payload = {
    "model": MODEL,
    "prompt": TEXT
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

    # Read the API response.
    response_data = json.loads(response.read().decode("utf-8"))

# Extract the generated embedding vector.
embedding = response_data["embedding"]

# Display the original text.
print("Original text:")
print(TEXT)

# Display the vector dimensions.
print("\nEmbedding dimensions:")
print(len(embedding))

# Display the first 10 numerical values.
print("\nFirst 10 embedding values:")
print(embedding[:10])